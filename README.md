# Monte Carlo Stock Path Simulation

A quantitative finance script that estimates the probability Apple (AAPL) finishes the next trading year above or below today’s price by simulating thousands of possible future price paths from historical returns.

---

## Purpose

Markets are uncertain. Instead of guessing a single future price, this project asks:

> Given how AAPL has moved historically, what does the **distribution** of one-year outcomes look like?

The model:

1. Pulls live historical daily closing prices for AAPL from [Financial Modeling Prep](https://site.financialmodelingprep.com/)
2. Estimates the stock’s typical daily drift (`μ`) and volatility (`σ`) from log returns
3. Runs a Monte Carlo simulation of **10,000** possible one-year futures (**252** trading days each)
4. Counts how many simulated paths end higher vs lower than the latest close
5. Saves charts of sample paths and the distribution of terminal prices

This is an educational / portfolio project that demonstrates data ingestion, statistical estimation, stochastic simulation, and visualization — not investment advice.

---

## What is Monte Carlo simulation?

Monte Carlo methods approximate answers to questions that involve randomness by **sampling many possible outcomes** and summarizing them.

Analogy: one coin flip tells you almost nothing; 10,000 flips tell you roughly how often you get heads.

Here, each “flip sequence” is a full year of daily stock moves. Daily returns are drawn from a normal distribution fitted to history. Repeating that process thousands of times produces a cloud of plausible price paths. Probabilities come from counting outcomes across that cloud.

---

## How the model works

### 1. Fetch and prepare market data

- Request full end-of-day history for `AAPL`
- Sort records oldest → newest
- Extract closing prices into a NumPy array `close`

### 2. Estimate return statistics

Daily **log returns** are computed as:

```text
r_t = ln(S_t) − ln(S_{t−1})
```

Then:

| Symbol | Meaning |
|--------|---------|
| `μ` (`mu`) | Mean of historical daily log returns (drift) |
| `σ` (`sigma`) | Sample standard deviation of those returns (volatility) |

Log returns are used because multiplicative price changes become additive in log space, which fits the simulation math cleanly.

### 3. Simulate future paths

Parameters:

| Variable | Value | Meaning |
|----------|-------|---------|
| `N` | 10,000 | Number of simulated scenarios |
| `T` | 252 | Trading days ≈ 1 year |
| `S0` | latest close | Starting price for every path |
| `rng` | seeded with `42` | Reproducible random draws |

Each day of each scenario draws a return from:

```text
Z ~ Normal(μ, σ)
```

Prices are rebuilt from cumulative log returns:

```text
S_t = S0 · exp(Z_1 + Z_2 + … + Z_t)
```

In code, that is a vectorized `cumsum` + `exp` over an `N × T` matrix, so all paths are generated at once.

### 4. Summarize outcomes

| Output | Definition |
|--------|------------|
| `P(up)` | Share of paths where year-end price `> S0` |
| `P(loss)` | Share of paths where year-end price `< S0` |

These are empirical probabilities under the model’s assumptions, not guarantees about the real market.

---

## Outputs

Running the script prints probabilities and writes three PNG charts:

| File | What it shows |
|------|----------------|
| `stock_price_paths.png` | First 100 simulated price paths over time, with a dashed line at `S0` |
| `histogram_of_final_prices.png` | Density of year-end prices across all 10,000 simulations |
| `plot_of_final_prices.png` | Year-end prices across simulation index |

Example console output:

```text
P(up) = 54.2%    P(loss) = 45.8%
```

*(Exact numbers change when history updates or parameters change.)*

---

## Project structure

```text
.
├── MC_model.py           # End-to-end data → simulation → charts → probabilities
├── .env.example          # Template for your FMP API key
├── .env                  # Your real key (local only; gitignored)
├── .gitignore            # Keeps secrets and junk out of git
├── README.md
├── stock_price_paths.png
├── histogram_of_final_prices.png
└── plot_of_final_prices.png
```

---

## Setup

### Prerequisites

- Python 3.10+ recommended
- A free API key from [Financial Modeling Prep](https://site.financialmodelingprep.com/)

### Install dependencies

```bash
python -m pip install requests numpy matplotlib python-dotenv
```

### Configure your API key

```bash
# Windows PowerShell
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Edit `.env` and replace the placeholder:

```text
FMP_API_KEY=your_fmp_api_key_here
```

The real key stays in `.env`, which is listed in `.gitignore`, so it is not uploaded to GitHub.

### Run

```bash
python MC_model.py
```

---

## Libraries used

| Library | Role |
|---------|------|
| `requests` | HTTP client for the FMP historical price API |
| `numpy` | Arrays, log returns, random sampling, vectorized path math |
| `matplotlib` | Path plots, histogram, and saved PNG figures |
| `python-dotenv` | Loads `FMP_API_KEY` from a local `.env` file |
| `os` | Reads environment variables safely in code |

---

## Model assumptions and limitations

This is a **geometric Brownian motion–style** Monte Carlo built from historical daily log returns. Important caveats:

- Past drift and volatility are assumed to remain relevant for the next year
- Daily returns are modeled as independent normal draws (no fat tails, jumps, or regime changes)
- No dividends, transaction costs, interest rates, or portfolio constraints
- No news, earnings, or macro events are modeled explicitly
- Results are sensitive to the lookback window of historical data and to `N` / `T`

Use it to explore uncertainty and demonstrate methodology — not as a trading signal.

---

## Possible extensions

Ideas that would strengthen this as a portfolio piece:

- Parameterize ticker, `N`, and `T` via CLI arguments
- Compare multiple symbols side by side
- Add Value-at-Risk (VaR) / Expected Shortfall from the terminal distribution
- Replace constant `σ` with GARCH or historical bootstrap of actual returns
- Add unit tests for return estimation and path construction
- Package dependencies in a `requirements.txt`

---

## Disclaimer

This project is for educational and demonstration purposes only. It is **not** financial advice. Simulated probabilities are model-based estimates and can differ substantially from real market outcomes.
