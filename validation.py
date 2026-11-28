import random
import pandas as pd
from board_simulator import simulate_monopoly
from board_data import board_names
import matplotlib.pyplot as plt
import math
from analysis import compare_color_group_strategies
from property_data import properties


def analyze_convergence(sample_sizes):
    results = []
    board_spaces = [10,18,19,24,39]
    for sample_size in sample_sizes:
        random.seed(422)

        simulation = simulate_monopoly(sample_size)

        landing_counts = simulation["landing_counts"]
        total_landings = sum(landing_counts)
        for space in board_spaces:
            probability = landing_counts[space]/total_landings
            results.append ({
                "Sample Size": sample_size,
                "Space": board_names[space],
                "Landing Probability": probability
            })

    return pd.DataFrame(results)
        

def run_independent_simulations(num_runs=30, num_turns=100000):
    results = []

    for run in range(num_runs):
        random.seed(422 + run)

        simulation = simulate_monopoly(num_turns)

        landing_counts = simulation["landing_counts"]
        total_landings = sum(landing_counts)
        for space in range(40):
            
            probability = landing_counts[space]/total_landings
            
            results.append ({
                "Run": run + 1,
                "Seed": 422 + run,
                "Board Index": space,
                "Space": board_names[space],
                "Landing Probability": probability
            })
        
    return pd.DataFrame(results)

def calculate_confidence_intervals(independent_df):
    results = []

    for board_index, group in independent_df.groupby("Board Index"):
        space = board_names[board_index]    
        probabilities = group["Landing Probability"]

        n = len(probabilities)
        mean = probabilities.mean()
        std = probabilities.std()
        standard_error = std/(math.sqrt(n))
        margin_of_error = 2.045 * standard_error #2.045 is the critical t-value for a 95% confidence interval with 29 degrees of freedom
        lower_bound = mean - margin_of_error
        upper_bound = mean + margin_of_error

        results.append({
            "Space": space,
            "Mean Probability": mean,
            "Standard Deviation": std,
            "Standard Error": standard_error,
            "Margin of Error": margin_of_error,
            "Lower CI": lower_bound,
            "Upper CI": upper_bound
        })

    df = pd.DataFrame(results)

    return df.sort_values(
        by="Mean Probability",
        ascending=False
    )

def analyze_strategy_stability(independent_df):
    results = []

    for run, group in independent_df.groupby("Run"):

        group = group.sort_values("Board Index")

        probabilities = group["Landing Probability"].tolist()

        strategies = compare_color_group_strategies(
            properties,
            probabilities
        )

        strategies = strategies.reset_index(drop=True)

        strategies["Rank"] = strategies.index + 1
        strategies["Run"] = run

        results.append(strategies)

    return pd.concat(results, ignore_index=True)


def summarize_strategy_stability(stability_df):
    results = []

    for color_group, group in stability_df.groupby("Color Group"):

        average_rank = group["Rank"].mean()
        best_rank = group["Rank"].min()
        worst_rank = group["Rank"].max()
        rank_std = group["Rank"].std()

        first_place_finishes = (group["Rank"] == 1).sum()

        win_percentage = first_place_finishes / len(group) * 100

        average_efficiency = group["Investment Efficiency"].mean()

        results.append({
            "Color Group": color_group,
            "Average Rank": average_rank,
            "Best Rank": best_rank,
            "Worst Rank": worst_rank,
            "Rank Standard Deviation": rank_std,
            "First Place Finishes": first_place_finishes,
            "Win Percentage": win_percentage,
            "Average Investment Efficiency": average_efficiency
        })

    df = pd.DataFrame(results)

    return df.sort_values(
        by="Average Rank",
        ascending=True
    ).reset_index(drop=True)