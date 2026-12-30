# OpenRouter Model Rankings

The data behind <https://www.jakedat.com/projects/openrouter-model-rankings>, which answers the question: *“Which OpenRouter model should I use for this task?”*

It ranks models by task-specific quality, cost, and speed using data from OpenRouter, Artificial Analysis, and Design Arena.

This repo fetches and scores the data every day and publishes it as JSON. The page itself lives in the [jakedat.com repo](https://github.com/ye0man/jakedat.com), and the old GitHub Pages address redirects there.

## What it shows

- **Task overview** — one row per task, with two picks:
  - **Best Overall** — the highest raw benchmark score in that task (cost-agnostic).
  - **Best Value** — the best cost/performance tradeoff (see scoring below).
  - Tasks: Code / Software Dev, General Intelligence / Reasoning, Agentic Workflows, UI Components, Web / Games, 3D Graphics, Data Visualization, Image Design.
- **Arena selector** — switch between `models`, `builders`, and `agents` for Design Arena tasks. Only arenas that currently publish data for the configured categories are selectable; the others are disabled and marked "(no data)".
- **Filters** — max input/output cost, minimum context length, required features (tools, vision, reasoning).
- **Detail view** — sortable table with quality score, quality percentile, cost, speed, value score, context length, and feature badges.
- **Quick picks** — best overall, best value, and fastest model for each task.

## How scoring works

- **Best Overall** is the model with the highest raw benchmark score in the task. It ignores cost and speed:
  - Artificial Analysis tasks use `coding_agent_index` (each model paired with a coding agent) or `intelligence_index`. Agentic Workflows uses `agentic_index`, which Artificial Analysis has retired, so that task has no data at the moment.
  - Design Arena tasks use the category Elo.
- **Quality percentile** is rank-based within each task category (rank 1 = 100th percentile).
- **Value score (0–100)** is a bounded cost/performance tradeoff, normalized within each task so the best tradeoff is 100:
  - `penalty = max(0, (quality_percentile / 100)² − 0.25)` — cheap but low-quality models score zero.
  - `cost_factor = min(2, 1 + ln(1 + cost) / ln(1 + cost_ref))`, where `cost_ref` is the 90th-percentile cost within the task.
  - `value_raw = quality_percentile × penalty / cost_factor`, then min–max normalized across the task to `0–100`.
  - Bounding `cost_factor` (instead of dividing by `ln(1 + cost)`) keeps free and per-image models from producing astronomically large scores.
- **Cost basis** — text models use a 70% input / 30% output blend per 1M tokens; image-output models use their price per output image token (`image_output`, falling back to `image_token`; the field is named `image_cost_per_image` in the JSON for historical reasons). If no price is available, the model has no value score and only appears under Best Overall.
- **Benchmark matching** — benchmark rows are joined to the OpenRouter catalog by exact slug first, then by a date/variant-normalized alias (e.g. `anthropic/claude-fable-5.1-20260831` → `anthropic/claude-fable-5.1`). Rows that still cannot be matched are retained using the pricing supplied in the benchmark row and flagged `catalog_matched: false`. Match counts are recorded in `meta.coverage`.
- **Speed** uses Design Arena's `avg_generation_time_ms` (lower is better).

## Repository structure

```
openrouter-model-rankings/
├── .github/workflows/daily-update.yml  # GitHub Actions: fetch, build, deploy
├── scripts/
│   ├── fetch_data.py                   # fetch + normalize + score data
│   └── build_dashboard.py              # write the JSON feed and the redirect page
├── public/
│   ├── index.html                      # generated redirect to jakedat.com
│   └── rankings.json                   # generated public feed
├── data/
│   ├── models.json                     # generated model metadata
│   └── rankings.json                   # generated rankings
├── requirements.txt
└── README.md
```

## Local development

1. Clone the repo:

   ```bash
   git clone https://github.com/YOUR_USERNAME/openrouter-model-rankings.git
   cd openrouter-model-rankings
   ```

2. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

3. Set your OpenRouter API key. Either create a `.env` file:

   ```bash
   cp .env.example .env
   # then edit .env and add your key
   ```

   or export it directly:

   ```bash
   export OPENROUTER_API_KEY="sk-or-v1-..."
   ```

4. Fetch data and build the feed:

   ```bash
   python scripts/fetch_data.py
   python scripts/build_dashboard.py
   ```

To see new data on the page before it is published, run the jakedat.com site against your local `public/rankings.json`, as `src/lib/feeds.js` in that repo explains.

## Deploy on GitHub Pages

1. Push this repo to GitHub.
2. Go to **Settings → Secrets and variables → Actions** and add a repository secret named `OPENROUTER_API_KEY`.
3. Go to **Settings → Pages** and set **Source** to **GitHub Actions**.
4. The `daily-update.yml` workflow will run every day at 06:00 UTC and on demand via workflow dispatch.
5. The feed will be published at `https://YOUR_USERNAME.github.io/openrouter-model-rankings/rankings.json`.

## JSON feed

Every build also publishes the rankings as compact JSON, readable from any site:

<https://ye0man.github.io/openrouter-model-rankings/rankings.json>

It holds `meta` (`as_of`, coverage), `tasks` (labels), `indices` (Artificial Analysis tasks) and `design_arena` (arena, then category). It is `data/rankings.json` without the full model catalog.

## Data sources & attribution

- [OpenRouter](https://openrouter.ai)
- [Artificial Analysis](https://artificialanalysis.ai)
- [Design Arena](https://designarena.org)

## License

MIT
