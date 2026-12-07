import json
import random
from pathlib import Path

from board_data import board_names
from board_simulator import simulate_monopoly
from property_data import properties

from analysis import (
    analyze_properties,
    generate_all_strategies,
    compare_development_levels,
    calculate_marginal_efficiency
)

from optimization import prepare_strategies

from validation import (
    analyze_convergence,
    run_independent_simulations,
    calculate_confidence_intervals,
    analyze_strategy_stability,
    summarize_strategy_stability
)


OUTPUT_DIR = Path(__file__).resolve().parent / "docs" / "data"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def save_json(filename, data):
    path = OUTPUT_DIR / filename

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, allow_nan=False)

    print(f"Exported {filename}")


def export_data():

    # 1. Run the reference simulation
    print("Running reference simulation...")

    random.seed(422)
    simulation = simulate_monopoly(100000)

    landing_counts = simulation["landing_counts"]
    total_landings = sum(landing_counts)

    probabilities = [
        count / total_landings
        for count in landing_counts
    ]

    simulation["total_landings"] = total_landings
    simulation["landing_probabilities"] = probabilities
    simulation["board_names"] = board_names
    simulation["seed"] = 422

    save_json("simulation.json", simulation)

    # 2. Export property definitions
    save_json("properties.json", properties)

    # 3. Export property rankings
    property_analysis = analyze_properties(landing_counts)

    save_json(
        "property_analysis.json",
        json.loads(property_analysis.to_json(orient="records"))
    )

    # 4. Export investment strategies
    all_strategies = generate_all_strategies(
        properties,
        landing_counts
    )

    grouped_strategies = prepare_strategies(
        all_strategies,
        properties
    )

    save_json("strategies.json", grouped_strategies)

    # 5. Export development and marginal efficiency
    color_groups = sorted({
        prop["color_group"]
        for prop in properties.values()
    })

    development_data = {}

    for group in color_groups:

        development = compare_development_levels(
            properties,
            group,
            landing_counts
        )

        development = calculate_marginal_efficiency(
            development
        )

        development_data[group] = json.loads(
            development.to_json(orient="records")
        )

    save_json("development.json", development_data)

    # 6. Run statistical validation
    print("Running convergence analysis...")

    convergence = analyze_convergence([
        100,
        1000,
        10000,
        100000,
        1000000
    ])

    print("Running 30 independent simulations...")

    independent = run_independent_simulations(
        num_runs=30,
        num_turns=100000
    )

    confidence = calculate_confidence_intervals(
        independent
    )

    stability = summarize_strategy_stability(
        analyze_strategy_stability(independent)
    )

    validation_data = {
        "num_runs": 30,
        "turns_per_run": 100000,
        "convergence": json.loads(
            convergence.to_json(orient="records")
        ),
        "confidence_intervals": json.loads(
            confidence.to_json(orient="records")
        ),
        "strategy_stability": json.loads(
            stability.to_json(orient="records")
        )
    }

    save_json("validation.json", validation_data)

    print("\nAll data exported successfully!")


if __name__ == "__main__":
    export_data()