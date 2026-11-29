# Monopoly Moneyball
[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B)](https://monopoly-moneyball.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3776AB)
![Tests](https://img.shields.io/badge/Tests-63%20Passing-brightgreen)

**[Launch the Interactive Dashboard](https://monopoly-moneyball.streamlit.app/)**


**A data-driven investment optimization engine for Monopoly, powered by Monte Carlo simulation and multidimensional dynamic programming.**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white) ![Tests](https://img.shields.io/badge/tests-63%20passed-brightgreen)

## Overview

Which Monopoly properties offer the best returns? How should a player allocate limited capital, houses, and hotels? Monopoly Moneyball uses simulation, statistical analysis, and mathematical optimization to answer these questions under an explicit investment model.

The interactive dashboard lets users change their budget and building inventory and explore the resulting optimal portfolio.

## Key findings

- Orange ranked first in maximum investment efficiency in all 30 independent simulation runs; Light Blue ranked second in all 30.
- Under a $3,000 budget and full building inventory, the reference optimizer invested $2,980 in Orange hotels and Light Blue properties with four houses each, generating $114.68 in expected rent per recorded landing.
- With ample capital, building supply can become a stronger constraint than money. The reference model reaches $525.34 in expected rent with $16,990 invested, 32 houses and 12 hotels.

These are model-based results, not guaranteed returns in multiplayer games.

## Features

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

### 4. Statistical validation

The project compares landing estimates from 100 to 1,000,000 simulated turns and evaluates 30 independent simulations of 100,000 turns each (3 million turns total). Across the independent runs, pointwise 95% t confidence intervals quantify uncertainty in estimated mean landing probabilities. Rank stability measures how sensitive investment rankings are to sampling variation.

![Convergence of Monopoly landing probabilities](convergence_analysis.png)

## Running locally

```bash
git clone https://github.com/nupur-khandelwal/monopoly_moneyball.git
cd monopoly_moneyball
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Testing

The backend test suite consists of 63 automated tests covering simulation mechanics, investment calculations, optimizer constraints, and statistical validation. Small-instance brute-force comparisons independently check optimizer optimality.

```bash
python -m pytest tests -v
```

Optional coverage report:

```bash
python -m pytest tests --cov=board_simulator --cov=analysis --cov=optimization --cov=validation --cov-report=term-missing
```

## Project structure

```text
monopoly_moneyball/
├── app.py                 # Interactive Streamlit dashboard
├── main.py                # Command-line analysis
├── board_simulator.py     # Monte Carlo simulation
├── board_data.py          # Board space definitions
├── card_data.py           # Card definitions
├── property_data.py       # Prices and rent schedules
├── analysis.py            # Investment and development analysis
├── optimization.py        # Dynamic programming optimizer
├── validation.py          # Statistical validation
├── visualizations.py      # Analysis plots
├── convergence_analysis.png
├── property_analysis.csv
├── strategy_stability.csv
├── requirements.txt
└── tests/                 # Automated backend tests
```

## Assumptions and limitations

- Complete color groups can be bought at listed prices, and development is equal within a group.
- Expected rent is measured per recorded board landing, not per turn or as realized profit.
- Building limits describe final inventory, not legal construction sequences.
- Trading, mortgages, competing ownership, bankruptcy and multiplayer cash flows are not modeled.
- The card model is simplified relative to physical deck play.
- Confidence intervals quantify simulation uncertainty, not uncertainty due to model assumptions.

## Future work

Explore multiplayer simulation, partial ownership and trading, construction-order constraints, and sensitivity analysis across different jail strategies.

## Technology stack

Python · Pandas · NumPy · Matplotlib · Plotly · Streamlit · pytest · Git

An independent educational project, not affiliated with the publishers of Monopoly.
