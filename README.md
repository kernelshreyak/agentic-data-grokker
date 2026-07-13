# Agentic Data Grokker

This repo is a local Codex/Claude Code data-analysis workspace, not a standalone API app.

Open the repository in Codex or Claude Code, place source files in `workspace/input/`, and use natural-language requests plus the bundled scripts to inspect, query, chart, and summarize data locally. The model access comes from the harness you already use, so this repo does not need its own API service or separate project API key.

Unless you explicitly point the agent at another location, it should always treat `workspace/input/` as the default source directory.

## Purpose

This workspace is meant for open-ended analysis of local files such as:

- CSV and TSV
- XLSX and XLS
- PDF
- DOCX
- PPTX
- JSON
- text-like files such as TXT, MD, HTML, XML, and YAML

The default workflow is defined in:

- `AGENTS.md` for Codex
- `CLAUDE.md` for Claude Code
- `.codex/skills/data-analysis-workflow/` for the reusable repo-local skill

## Environment

Always use `.venv` in this repo.

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
```

For a first-run walkthrough, see `docs/quickstart.md`.

## Workspace Layout

```text
workspace/
  input/       raw input files
  notes/       written findings, summaries, and analysis notes
  sql/         reusable SQL queries
  artifacts/   generated charts, cleaned extracts, and exports
scripts/       local helper scripts
```

## Primary Usage

The intended usage is interactive through Codex or Claude Code.

1. Put input files into `workspace/input/`.
2. Open the repo in Codex or Claude Code.
3. Ask for the analysis you want in plain English.
4. Let the agent inspect files, run the helper scripts, write notes, and save artifacts back into the repo.

## Slash Command

This repo includes a repo-local `/analyze` command for Claude Code in `.claude/commands/analyze.md`.

Use it like this:

- `/analyze`
- `/analyze sales.csv`
- `/analyze workspace/input/2017-2026-education-in-danger-incident-data.xlsx`
- `/analyze workspace/input/ --question "find the strongest trends and save a short findings note"`

Command behavior:

- if no path is given, it defaults to `workspace/input/`
- if a bare filename is given, resolve it inside `workspace/input/`
- if a full path is given, analyze that path directly
- outputs should still be written to `workspace/notes/`, `workspace/sql/`, and `workspace/artifacts/`

Example prompts:

- `Profile everything in workspace/input and tell me which files matter for revenue analysis.`
- `/analyze`
- `Analyze this Excel workbook and chart monthly sales by region.`
- `Read the PDF and DOCX files, extract the main findings, and note any contradictions.`
- `Join the CSV and XLSX sources, find churn drivers, and save the SQL plus a short findings note.`
- `Summarize all uploaded documents and tell me what follow-up questions I should ask.`

## Recommended Workflow

For most investigations, the agent should follow this sequence:

1. Inventory the files.
2. Profile relevant sources with `scripts/file_profile.py`.
3. Query tabular data with `scripts/query_tabular.py`.
4. Generate charts or exports when useful.
5. Save durable outputs:
   - notes in `workspace/notes/`
   - SQL in `workspace/sql/`
   - charts and extracts in `workspace/artifacts/`

## Helper Scripts

### `scripts/file_profile.py`

Use this first for quick structure discovery across supported file types.

Examples:

```bash
.venv/bin/python scripts/file_profile.py workspace/input/report.xlsx
.venv/bin/python scripts/file_profile.py workspace/input/contract.pdf
.venv/bin/python scripts/file_profile.py workspace/input/
```

What it does:

- profiles tabular files with row counts, columns, dtypes, and samples
- extracts text previews from PDFs, DOCX, PPTX, and text-like files
- shows directory contents for folder-level triage

### `scripts/query_tabular.py`

Use this for SQL across CSV, TSV, XLSX/XLS, and JSON files via DuckDB.

List registered tables:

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

Return JSON instead of markdown:

```bash
.venv/bin/python scripts/query_tabular.py \
  workspace/input/sales.csv \
  --sql "select * from sales limit 20" \
  --output json
```

Table naming rules:

- `sales.csv` becomes `sales`
- `targets.xlsx` sheet `Q1 Plan` becomes `targets__q1_plan`

### `scripts/chart_from_query.py`

Use this when a chart should come from a repeatable SQL query instead of one-off plotting code.

Example:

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

### `scripts/reset_workspace.py`

Use this when you want to archive the current `workspace/` contents and start fresh.

Examples:

```bash
.venv/bin/python scripts/reset_workspace.py --dry-run
.venv/bin/python scripts/reset_workspace.py
.venv/bin/python scripts/reset_workspace.py --archive-name education-analysis-backup.zip
```

What it does:

- creates a zip archive inside `workspace/`
- includes the current contents of `workspace/` except the new zip being written
- removes the archived files and folders
- recreates `workspace/input/`, `workspace/notes/`, `workspace/sql/`, and `workspace/artifacts/` with `.gitkeep`

## Expected Outputs

During analysis, the agent should leave durable artifacts behind in the repo:

- `workspace/notes/*.md` for findings and summaries
- `workspace/sql/*.sql` for reusable queries
- `workspace/artifacts/*` for charts, exports, and derived datasets

## Operating Notes

- No standalone backend is required for normal use.
- No repo-specific API key is required. The active Codex or Claude Code harness supplies the model access.
- If a workflow becomes repetitive, extend the skill or scripts instead of relying on one-off prompts.
- For interactive analysis, prefer asking the agent to do the work rather than running every helper manually.
