
import random
import pandas as pd
import plotly.express as px

from board_simulator import simulate_monopoly
from analysis import analyze_properties

from analysis import analyze_properties, analyze_color_groups

from visualizations import (
    plot_landing_probabilities,
    plot_property_efficiency
)

random.seed(422)

# Run simulation
results = simulate_monopoly(100000)

# # Analyze properties
# df = analyze_properties(results["landing_counts"])

# # Display results
# pd.set_option("display.float_format", "{:.4f}".format)

# print("\nMONOPOLY MONEYBALL - PROPERTY RANKINGS")
# print(df.to_string(index=False))

# # Export results
# df.to_csv("property_analysis.csv", index=False)

# print("\nSIMULATION STATISTICS")
# print("Total turns:", results["num_turns"])
# print("Total rolls:", results["total_rolls"])
# print("Jail visits:", results["jail_visits"])
# print("Recorded landings:", sum(results["landing_counts"]))

# plot_landing_probabilities(results["landing_counts"])
# plot_property_efficiency(df)

# group_summary = analyze_color_groups(df)

# print("\nCOLOR GROUP RANKINGS")
# print(group_summary.to_string())

from property_data import properties
from analysis import calculate_group_investment, compare_development_levels, calculate_marginal_efficiency
from analysis import compare_color_group_strategies

# group_comparison = compare_color_group_strategies(
#     properties,
#     results["landing_counts"]
# )

# print("\nMONOPOLY COLOR GROUP STRATEGY RANKINGS")
# print(group_comparison.to_string(index=False))

from analysis import generate_all_strategies

all_strategies = generate_all_strategies(
    properties,
    results["landing_counts"]
)

# print("\nALL INVESTMENT STRATEGIES")
# print(all_strategies.to_string(index=False))
# print("Total strategies:", len(all_strategies))

from analysis import optimize_budget

budget = 1500

optimized = optimize_budget(all_strategies, budget)

# print(calculate_group_investment(
#     properties,
#     "Orange",
#     5,
#     results["landing_counts"]
# ))

from optimization import prepare_strategies

grouped = prepare_strategies(all_strategies, properties)

from optimization import optimize_portfolio
scenarios = [
    (3000, 32, 12),
    (3000, 0, 12),
    (3000, 32, 0),
    (3000, 0, 0),
    (3000, 6, 3),
    (0, 32, 12),
    (10000, 32, 12),
    (100000, 32, 12)
]


from validation import analyze_convergence

from validation import run_independent_simulations

independent_df = run_independent_simulations()

from validation import calculate_confidence_intervals

confidence_df = calculate_confidence_intervals(independent_df)

from validation import analyze_strategy_stability
from validation import summarize_strategy_stability

stability_df = analyze_strategy_stability(independent_df)

summary_df = summarize_strategy_stability(stability_df)

assert len(stability_df) == 240
assert len(summary_df) == 8

assert summary_df["First Place Finishes"].sum() == 30
assert abs(summary_df["Win Percentage"].sum() - 100) < 1e-9

assert (
    stability_df.groupby("Color Group").size() == 30
).all()

print(summary_df.round(4).to_string(index=False))

summary_df.to_csv("strategy_stability.csv", index=False)

print("\nAll strategy stability checks passed!")