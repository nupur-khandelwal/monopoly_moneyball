
import random

from board_simulator import simulate_monopoly
from game_advisor import optimize_development

random.seed(422)

simulation = simulate_monopoly(100000)
landing_counts = simulation["landing_counts"]

# Player owns Light Blue, Orange, and Boardwalk.
owned_properties = [6, 8, 9, 16, 18, 19, 39]

# Orange already has one house on each property.
current_development = {
    16: 1,
    18: 1,
    19: 1
}

result = optimize_development(
    owned_properties=owned_properties,
    current_development=current_development,
    landing_counts=landing_counts,
    cash=1200,
    cash_reserve=300,
    available_houses=20,
    available_hotels=12
)

print("\n===== LIVE GAME ADVISOR =====")

print("Monopolies:", result["monopolies"])
print("Eligible groups:", result["eligible_groups"])
print("Available budget:", result["available_budget"])
print("Total spent:", result["total_spent"])
print("Remaining cash:", result["remaining_cash"])

print(
    "Current expected rent:",
    round(result["current_expected_rent"], 2)
)

print(
    "Final expected rent:",
    round(result["final_expected_rent"], 2)
)

print(
    "Expected rent increase:",
    round(result["expected_rent_gain"], 2)
)

print("States evaluated:", result["states_evaluated"])

print("\n===== RECOMMENDED MOVES =====")

for step, move in enumerate(result["recommendations"], 1):
    print(
        f"{step}. {move['property']}: "
        f"Level {move['from_level']} -> "
        f"Level {move['to_level']} "
        f"(${move['cost']})"
    )

print("\nFinal development:", result["final_development"])
