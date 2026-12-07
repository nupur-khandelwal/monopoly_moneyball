# Monopoly Moneyball
[![Live Demo](https://img.shields.io/badge/Live%20Demo-GitHub%20Pages-228B22)](https://nupur-khandelwal.github.io/monopoly_moneyball/)
![Python](https://img.shields.io/badge/Python-3776AB)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E)

**[Launch the Interactive Dashboard](https://nupur-khandelwal.github.io/monopoly_moneyball/)**


**A Monopoly strategy and decision-support tool powered by Monte Carlo simulation, constrained optimization, and statistical analysis.**


## Overview

Which Monopoly properties offer the best returns? How should a player allocate limited capital, houses, and hotels? Monopoly Moneyball uses simulation, statistical analysis, and mathematical optimization to answer these questions under an explicit investment model.

The dashboard offers two complementary tools: a theoretical portfolio optimizer for comparing investments across the board, and a Live Game Advisor for deciding what to build given actual property ownership, existing buildings, cash reserves, and bank inventory.

The live website is hosted on GitHub Pages. Python generates the simulation and statistical data, which are exported as JSON; JavaScript runs the interactive optimization algorithms directly in the browser. No running Python server or app wake-up is required.

## Key findings

- Orange ranked first in maximum investment efficiency in all 30 independent simulation runs; Light Blue ranked second in all 30.
- Under a $3,000 budget and full building inventory, the original Python reference optimizer invested $2,980 in Orange hotels and Light Blue properties with four houses each, generating $114.68 in expected rent per recorded landing.
- With ample capital, building supply can become a stronger constraint than money. The original Python reference model reaches $525.34 in expected rent with $16,990 invested, 32 houses and 12 hotels.

These are model-based results, not guaranteed returns in multiplayer games.

## Features

- **Live Game Advisor:** Select owned, unmortgaged properties, enter existing buildings and available cash, and receive an ordered sequence of legal construction moves that maximizes modeled incremental expected rent. Compare before-and-after rent, cash, and building inventory.
- **Portfolio optimizer:** Interactive budget and building constraints, recommended investments, allocation charts and CSV export.
- **Board analytics:** Landing probability heatmap and simulation statistics.
- **Investment analysis:** Property rankings, six development levels, expected rent and marginal investment efficiency.
- **Statistical validation:** Convergence analysis, 95% confidence intervals and ranking stability over 30 independent runs.
- **Methodology:** Algorithms, assumptions and model limitations.

## Technical methodology

### 1. Monte Carlo simulation

The simulator estimates landing probabilities across 40 board spaces using dice rolls, doubles, jail mechanics, and simplified Chance and Community Chest cards. The reference dashboard uses 100,000 simulated turns with a fixed seed for reproducibility.

For space i, the estimated landing probability is:

$$\hat p_i = \frac{L_i}{\sum_j L_j}$$

where $L_i$ is its recorded landing count.

### 2. Investment analysis

For a color group G at development level d:

$$E_G(d)=\sum_{i\in G}\hat p_i r_i(d)$$

Here, rent depends on development level, with doubled base rent for undeveloped complete monopolies. Investment efficiency is expected rent divided by acquisition and development cost. Marginal efficiency measures additional expected rent per additional dollar invested.

### 3. Portfolio optimization

The optimizer solves a multidimensional multiple-choice knapsack problem. Each of the eight color groups has seven choices: skip it, acquire it undeveloped, build one through four houses on each property, or upgrade to hotels.

The objective is to maximize total expected rent subject to three constraints:

- Total investment cannot exceed the budget.
- Houses used cannot exceed available houses.
- Hotels used cannot exceed available hotels.

A dynamic programming state is indexed by `(cost, houses, hotels)`. For each group, the algorithm combines feasible prior states with each development option, retaining the highest expected rent for every identical resource state. Selected strategies are stored for portfolio reconstruction.

This avoids explicitly enumerating all 7⁸ = 5,764,801 possible portfolios.

### 4. Live Game Advisor: memoized state-space search

The advisor identifies complete, unmortgaged color groups and represents their current development as a tuple of property levels (0 = undeveloped, 1–4 = houses, 5 = hotel). Each transition adds one development level to a least-developed property in its group, subject to available cash and bank inventory. Hotel conversions consume one hotel and return four houses to the bank.

The objective is to maximize incremental expected rent:

$$\Delta E=\sum_i \hat p_i [r_i(d_i^{final})-r_i(d_i^{initial})]$$

Only additional construction costs count toward the budget; acquisition costs are sunk. The spending budget is `max(0, cash - cash_reserve)`. Memoization avoids recomputing states reached through different construction orders. The solver reconstructs an ordered sequence of feasible moves, rather than checking only final inventory.

**Example:** A player owns Light Blue, Orange, and Boardwalk, with one house on each Orange property, $1,200 cash, a $300 reserve, and 20 houses and 12 hotels available at the bank. The original Python reference run evaluates 486 states and recommends nine additional Orange houses for $900, raising expected rent per recorded landing from $8.78 to $70.58. Boardwalk remains undeveloped because Park Place is not owned.

### 5. Statistical validation

The project compares landing estimates from 100 to 1,000,000 simulated turns and evaluates 30 independent simulations of 100,000 turns each (3 million turns total). Across the independent runs, pointwise 95% t confidence intervals quantify uncertainty in estimated mean landing probabilities. Rank stability measures how sensitive investment rankings are to sampling variation.

![Convergence of Monopoly landing probabilities](convergence_analysis.png)

## Running locally

To serve the static website locally (using the committed JSON data):

```bash
git clone https://github.com/nupur-khandelwal/monopoly_moneyball.git
cd monopoly_moneyball
python -m http.server 8000 --directory docs
```

Open http://localhost:8000 in your browser. No Python packages are required for this step.

To regenerate the statistical data after changing the Python model:

```bash
python -m pip install -r requirements.txt
python export_data.py
```

The original Streamlit implementation is retained and can be run locally with:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Project structure

```text
monopoly_moneyball/
├── docs/                  # GitHub Pages website
│   ├── index.html         # Website entry point
│   ├── styles.css         # Interface styling
│   ├── js/
│   │   ├── app.js         # Pages, charts and interactive controls
│   │   └── engine.js      # Browser-based optimization
│   ├── data/              # Exported JSON results
│   └── assets/            # Website images
├── export_data.py         # Generate JSON data for the website
├── app.py                 # Original Streamlit dashboard
├── main.py                # Command-line analysis
├── board_simulator.py     # Monte Carlo simulation
├── board_data.py          # Board space definitions
├── card_data.py           # Card definitions
├── property_data.py       # Prices and rent schedules
├── analysis.py            # Investment and development analysis
├── optimization.py        # Dynamic programming optimizer
├── game_advisor.py        # Ownership-aware construction optimizer
├── validation.py          # Statistical validation
├── visualizations.py      # Analysis plots
├── convergence_analysis.png
├── property_analysis.csv
├── strategy_stability.csv
└── requirements.txt
```

## Assumptions and limitations

- The theoretical portfolio optimizer assumes complete color groups can be bought at listed prices and developed equally.
- Expected rent is measured per recorded board landing, not per turn or as realized profit.
- The theoretical optimizer constrains final inventory only; the Live Game Advisor checks intermediate construction steps.
- The browser-based advisor assumes selected colored properties are unmortgaged; it does not model trading, mortgage repayment, building sales, auctions, competing bids for scarce buildings, bankruptcy or multiplayer cash flows. Railroads and utilities are excluded from investment recommendations.
- The advisor uses fixed simulated landing probabilities rather than opponents’ current positions and assumes no changes to the game state during the recommended construction sequence.
- Large development searches can be computationally expensive; large game states may be slow or exceed practical browser limits.
- The card model is simplified relative to physical deck play.
- Confidence intervals quantify simulation uncertainty, not uncertainty due to model assumptions.

## Future work

Explore trade valuation, multiplayer risk, more scalable development optimization, and sensitivity analysis across different jail strategies.

## Technology stack

Python · pandas · NumPy · Matplotlib · JavaScript · HTML · CSS · Plotly.js · Git · GitHub Pages

Original dashboard: Streamlit and Plotly for Python.

An independent educational project, not affiliated with the publishers of Monopoly.
