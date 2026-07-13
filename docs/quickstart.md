# Quickstart

This is the fastest way to use this repo as a local data-analysis workspace in Codex or Claude Code.

## 1. Set Up `.venv`

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
```

## 2. Add Input Files

Put the files you want to analyze into `workspace/input/`.

Example:

```text
workspace/input/
  sales.csv
  targets.xlsx
  q2-review.pdf
```

## 3. Open the Repo in Codex or Claude Code

Open this repository directly in your coding harness. The repo is already structured so the agent defaults to a data-analysis workflow.
If you do not specify another path, the default input location is always `workspace/input/`.

Relevant repo guides:

- `AGENTS.md`
- `CLAUDE.md`
- `.codex/skills/data-analysis-workflow/`

## 4. Start With a Natural-Language Request

Example prompts:

- `Profile the files in workspace/input and tell me what is usable for a sales analysis.`
- `/analyze`
- `/analyze sales.csv`
- `Analyze sales.csv and targets.xlsx, compare actuals vs targets, and create a chart.`
- `Read q2-review.pdf and summarize the main findings and risks.`

## 5. What the Agent Should Do

For a typical first pass, the agent should:

1. inventory files in `workspace/input/`
2. run `scripts/file_profile.py` on the likely inputs
3. inspect tabular files with `scripts/query_tabular.py`
4. generate charts or exports if useful
5. save notes, SQL, and artifacts back into the repo

## 6. Run the Helpers Yourself If Needed

Profile a file:

```bash
.venv/bin/python scripts/file_profile.py workspace/input/sales.csv
```

List queryable tables:

```bash
.venv/bin/python scripts/query_tabular.py \
  workspace/input/sales.csv \
  workspace/input/targets.xlsx \
  --sql "select 1" \
  --list-tables
```

Run a query:

```bash
.venv/bin/python scripts/query_tabular.py \
  workspace/input/sales.csv \
  --sql "select region, sum(revenue) as revenue from sales group by 1 order by 2 desc"
```

Generate a chart:

```bash
.venv/bin/python scripts/chart_from_query.py \
  workspace/input/sales.csv \
  --sql "select region, sum(revenue) as revenue from sales group by 1 order by 2 desc" \
  --x region \
  --y revenue \
  --kind bar \
  --title "Revenue by Region" \
  --output workspace/artifacts/revenue-by-region.png
```

## 7. Where Results Go

- `workspace/notes/` for findings and summaries
- `workspace/sql/` for saved queries
- `workspace/artifacts/` for charts, cleaned data, and exports

Example output set:

```text
workspace/notes/2026-07-13-sales-summary.md
workspace/sql/revenue-by-region.sql
workspace/artifacts/revenue-by-region.png
```

## 8. First 5 Minutes Checklist

1. create `.venv`
2. install the repo with `pip install -e .`
3. drop files into `workspace/input/`
4. ask the agent to profile the files
5. ask the agent to analyze and save outputs

## 9. Good Default Prompt

If you want a single starting prompt, use:

`Profile everything in workspace/input, identify the most relevant sources, analyze them using the repo workflow, and save the findings, SQL, and any useful charts back into the workspace.`
