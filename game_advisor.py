
from functools import lru_cache
from property_data import properties


def identify_monopolies(owned_properties):
    owned = set(owned_properties)
    groups = {}

    for index, prop in properties.items():
        group = prop["color_group"]
        groups.setdefault(group, set()).add(index)

    return [
        group for group, members in groups.items()
        if members.issubset(owned)
    ]


def calculate_rent(index, level, monopoly=False):
    prop = properties[index]

    if level == 0 and monopoly:
        return prop["rent"] * 2

    return prop["rent_schedule"][level]


def optimize_development(
    owned_properties,
    current_development,
    landing_counts,
    cash,
    cash_reserve=0,
    available_houses=32,
    available_hotels=12,
    mortgaged_properties=None
):
    owned = set(owned_properties)
    mortgaged = set(mortgaged_properties or [])

    if cash < 0 or cash_reserve < 0:
        raise ValueError("Cash cannot be negative")

    if not 0 <= available_houses <= 32:
        raise ValueError("Invalid house supply")

    if not 0 <= available_hotels <= 12:
        raise ValueError("Invalid hotel supply")

    if not owned.issubset(properties):
        raise ValueError("Invalid property index")

    if not mortgaged.issubset(owned):
        raise ValueError("Mortgaged properties must be owned")

    for index, level in current_development.items():
        if index not in owned:
            raise ValueError("Cannot develop unowned property")

        if not isinstance(level, int) or not 0 <= level <= 5:
            raise ValueError("Invalid development level")

    total_landings = sum(landing_counts)

    if len(landing_counts) != 40:
        raise ValueError("Expected 40 board positions")

    if total_landings <= 0 or any(x < 0 for x in landing_counts):
        raise ValueError("Invalid landing counts")

    budget = max(0, cash - cash_reserve)

    probabilities = {
        i: landing_counts[i] / total_landings
        for i in properties
    }

    monopolies = identify_monopolies(owned)

    eligible_groups = {}

    for group in monopolies:
        members = [
            i for i, prop in properties.items()
            if prop["color_group"] == group
        ]

        if not any(i in mortgaged for i in members):
            eligible_groups[group] = members

    # Validate the current development state.
    for index in owned:
        level = current_development.get(index, 0)
        group = properties[index]["color_group"]

        if level > 0 and group not in eligible_groups:
            raise ValueError(
                "Buildings require a complete, unmortgaged monopoly"
            )

    for members in eligible_groups.values():
        levels = [
            current_development.get(i, 0)
            for i in members
        ]

        if max(levels) - min(levels) > 1:
            raise ValueError("Current buildings violate even-building rule")

    initial_houses = sum(
        level for level in current_development.values()
        if level < 5
    )

    initial_hotels = sum(
        level == 5 for level in current_development.values()
    )

    if initial_houses + available_houses > 32:
        raise ValueError("Total house supply exceeds 32")

    if initial_hotels + available_hotels > 12:
        raise ValueError("Total hotel supply exceeds 12")

    indices = tuple(
        i for members in eligible_groups.values()
        for i in members
    )

    start = tuple(
        current_development.get(i, 0)
        for i in indices
    )

    positions = {
        index: position
        for position, index in enumerate(indices)
    }

    group_positions = {}

    for group, members in eligible_groups.items():
        group_positions[group] = [
            positions[i] for i in members
        ]

    costs = tuple(
        properties[i]["house_cost"]
        for i in indices
    )

    # Precompute expected rent at every development level.
    rent_table = tuple(
        tuple(
            probabilities[i] * calculate_rent(i, level, True)
            for level in range(6)
        )
        for i in indices
    )

    def houses_used(state):
        return sum(level for level in state if level < 5)

    def hotels_used(state):
        return sum(level == 5 for level in state)

    starting_houses = houses_used(start)
    starting_hotels = hotels_used(start)

    def state_cost(state):
        return sum(
            (level - original) * cost
            for level, original, cost in zip(state, start, costs)
        )

    @lru_cache(maxsize=None)
    def search(state):
        best_gain = 0.0
        best_moves = ()

        spent = state_cost(state)

        houses_left = (
            available_houses
            + starting_houses
            - houses_used(state)
        )

        hotels_left = (
            available_hotels
            + starting_hotels
            - hotels_used(state)
        )

        for position, index in enumerate(indices):
            level = state[position]

            if level == 5:
                continue

            group = properties[index]["color_group"]
            members = group_positions[group]

            # Build only on a least-developed property.
            if level != min(state[p] for p in members):
                continue

            if spent + costs[position] > budget:
                continue

            if level < 4 and houses_left < 1:
                continue

            if level == 4 and hotels_left < 1:
                continue

            next_state = list(state)
            next_state[position] += 1
            next_state = tuple(next_state)

            immediate_gain = (
                rent_table[position][level + 1]
                - rent_table[position][level]
            )

            future_gain, future_moves = search(next_state)

            total_gain = immediate_gain + future_gain

            if total_gain > best_gain:
                best_gain = total_gain
                best_moves = (position,) + future_moves

        return best_gain, best_moves

    expected_gain, moves = search(start)

    states_evaluated = search.cache_info().currsize

    final_state = list(start)
    recommendations = []

    remaining_cash = cash
    houses_left = available_houses
    hotels_left = available_hotels

    for position in moves:
        index = indices[position]
        old_level = final_state[position]
        new_level = old_level + 1

        final_state[position] = new_level
        remaining_cash -= costs[position]

        if new_level == 5:
            hotels_left -= 1
            houses_left += 4
        else:
            houses_left -= 1

        recommendations.append({
            "property_index": index,
            "property": properties[index]["name"],
            "color_group": properties[index]["color_group"],
            "from_level": old_level,
            "to_level": new_level,
            "cost": costs[position],
            "expected_rent_gain": (
                rent_table[position][new_level]
                - rent_table[position][old_level]
            ),
            "cash_remaining": remaining_cash,
            "houses_remaining": houses_left,
            "hotels_remaining": hotels_left
        })

    final_development = {
        i: current_development.get(i, 0)
        for i in owned
    }

    final_development.update(
        dict(zip(indices, final_state))
    )

    current_rent = 0.0
    final_rent = 0.0

    for index in owned:
        if index in mortgaged:
            continue

        monopoly = (
            properties[index]["color_group"] in monopolies
        )

        current_rent += probabilities[index] * calculate_rent(
            index,
            current_development.get(index, 0),
            monopoly
        )

        final_rent += probabilities[index] * calculate_rent(
            index,
            final_development[index],
            monopoly
        )

    search.cache_clear()

    return {
        "monopolies": monopolies,
        "eligible_groups": list(eligible_groups),
        "available_budget": budget,
        "total_spent": cash - remaining_cash,
        "remaining_cash": remaining_cash,
        "current_expected_rent": current_rent,
        "final_expected_rent": final_rent,
        "expected_rent_gain": expected_gain,
        "final_development": final_development,
        "remaining_houses": houses_left,
        "remaining_hotels": hotels_left,
        "recommendations": recommendations,
        "states_evaluated": states_evaluated
    }
