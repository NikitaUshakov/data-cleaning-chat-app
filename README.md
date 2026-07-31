# Data Cleaning Chat

Upload a CSV, Excel, or JSON file, then talk to it in plain English to fix missing values,
get summary stats, and plot columns - no code required.

## Why it's built this way

The chat box does **not** hand your data to an LLM to write arbitrary code against. Instead,
`core/intent.py` maps your sentence to one of a fixed set of safe functions (impute, describe,
plot, forecast) with a target column and strategy. That keeps the pipeline deterministic and
auditable - you can always see exactly what ran, and it can't be prompt-injected into doing
something unexpected to your data.

## Quickstart

```bash
pip install -r requirements.txt
streamlit run app.py
```

Or with Docker:

```bash
docker compose up --build
```

Then open http://localhost:8501.

## Example commands

- `fill missing age with median`
- `clean up the income column` (auto-picks a sensible strategy: median for numeric, mode otherwise)
- `describe` / `summary`
- `plot sales`
- `forecast revenue`

## Project layout

- `core/profiling.py` - null profiling and the five cleaning strategies (mean, median, mode,
  forward fill, drop)
- `core/intent.py` - rule-based command parser (swap in an LLM call here later if you want
  fuzzier language understanding - the function signature stays the same)
- `core/stats.py` - summary stats, plot data, and a placeholder forecast function
- `app.py` - Streamlit UI wiring it together
- `tests/` - pytest coverage for all of the above, no Streamlit runtime required

## Running tests

```bash
pytest
```

## Roadmap (not in this MVP)

- Real forecasting model (the `naive_forecast` seam in `core/stats.py` is where it plugs in)
- Optional LLM-backed intent parsing for free-form phrasing beyond the current keyword rules
- Multi-file / multi-sheet support
