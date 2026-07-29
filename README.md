# Predictive View Materialization for Proactive Query Acceleration

A system that predicts a user's *next* analytical query in real time and proactively
materializes the corresponding database view in the background — so that by the time
the user actually runs that query, the answer is already sitting there.

Benchmarked on TPC-H (SF-1), this cut latency on a repeat aggregation query from
**2.30s to 0.04s — a 58x speedup** — by anticipating the query during the user's
"thinking time" between requests.

![Latency comparison: baseline vs. predictive materialization](latency_comparison.png)

## How It Works

Most caching systems are *reactive* — they only speed up a query the second time it's
run. This system tries to be *proactive*: it watches the sequence of queries a user
runs, predicts what they're likely to run next, and starts building that result before
they ask for it.

1. **Observe.** Every time a query finishes, the system logs which query just completed.
2. **Predict.** A Markov chain model, trained on historical query sequences, estimates
   the probability distribution over what query is likely to come next.
3. **Decide.** If the predicted next query has high enough confidence (> 0.5), the
   system proactively triggers materialization for it.
4. **Materialize (async).** A background thread builds a `MATERIALIZED VIEW` for the
   predicted query while the user is still reading their current results — not blocking
   their session.
5. **Serve instantly.** If the user's next query matches the prediction, it's served
   directly from the pre-built view instead of re-running the full join/aggregation.

## Architecture

| File | Responsibility |
|---|---|
| `model.py` | `MarkovPredictor` — builds a first-order Markov transition table from historical query sequences and predicts the most likely next query given the current one. |
| `controller.py` | `AdaptiveController` — the orchestration layer. On each completed query, consults the Markov model and, if confident enough, spins up a background thread to materialize the predicted view. |
| `db_config.py` | PostgreSQL connection handling (`psycopg2`). Loads credentials from a local `.env` file via `python-dotenv` — no credentials are hardcoded in source. |
| `demo.py` | End-to-end simulation comparing a **baseline** run (no materialization) against a **predictive system-on** run, timing query latency on TPC-H queries. |
| `data_analysis.py` | Generates the latency comparison chart and computes the measured speedup. |

## Results

Benchmarked against TPC-H SF-1 with two representative analytical queries:

| Query | Baseline (System OFF) | Predictive (System ON) | Speedup |
|---|---|---|---|
| Q1: Sales by Category | 1.3944s | 1.2085s | ~1.15x |
| Q2: Sales by Region | 2.3035s | 0.0399s | **~58x** |

Q2 shows the dramatic speedup because the Markov model correctly predicted, after Q1
completed, that Q2 was the likely next query — and materialized it during the simulated
15-second "user thinking" window, so by the time Q2 ran, it hit a fully pre-built view
instead of a live 5-table join.

## Tech Stack

- **Database:** PostgreSQL, materialized views, TPC-H SF-1 benchmark schema
- **Prediction:** First-order Markov chain (pure Python, no ML framework dependency)
- **Concurrency:** Python `threading` for non-blocking background materialization
- **Configuration:** `python-dotenv` for local credential management
- **Visualization:** Matplotlib

## Setup

### 1. Database

Load the TPC-H SF-1 dataset into a local PostgreSQL database. The queries in
`controller.py` and `demo.py` expect the standard TPC-H tables (`region`, `nation`,
`customer`, `orders`, `lineitem`, `part`, etc.) to already exist.

### 2. Install dependencies

```bash
pip install psycopg2-binary python-dotenv matplotlib numpy
```

### 3. Configure credentials

Create a file named `.env` in the same folder as `db_config.py` (this file is
git-ignored and should never be committed):

```
DB_HOST=localhost
DB_NAME=tpch_data
DB_USER=postgres
DB_PASSWORD=your_password_here
DB_PORT=5432
```

`db_config.py` loads these automatically via `python-dotenv` — no code changes needed,
and no credentials live in source control.

### 4. Run the demo

```bash
python demo.py
```

This resets any existing materialized views, runs a **baseline** simulation (system
OFF), then runs the **predictive** simulation (system ON), printing the Markov
prediction, the background materialization trigger, and per-query timing.

### 5. Regenerate the latency chart (optional)

```bash
python data_analysis.py
```

Note: this currently plots hardcoded timing values from a prior benchmark run rather
than reading `demo.py`'s live output — if your local run produces different numbers,
update the `baseline_times` / `view_times` lists in this file to match.

## Known Limitations / Future Work

Being upfront about the current state of the prototype:

- **Decision rule is simplified.** The controller currently triggers materialization
  purely on `probability > 0.5`; the cost/benefit comparison between materialization
  cost and predicted arrival time is computed but not yet used in the decision logic.
- **`check_view_exists` is a stub** — it always returns `False`, so the system doesn't
  yet check whether a relevant view already exists before deciding to rebuild.
- **`get_optimized_sql` is unimplemented** — planned for automatically rewriting
  incoming queries to use an existing materialized view when one is available.
- **Training data is small/synthetic.** The Markov model is trained on a handful of
  illustrative query sequences rather than real historical query logs.
- **Third query type (`Q_SALES_WEEK`)** is defined in `controller.py` but not
  exercised in the current `demo.py` simulation.

## Motivation

Built as an exploration of proactive, prediction-driven query acceleration — an
alternative to purely reactive caching — using nothing more exotic than a first-order
Markov model to show that even simple sequence prediction can meaningfully cut latency
when there's real structure in how users navigate through analytical queries.