# Data Analysis Workspace

This repository is intended to be opened directly in Codex or Claude Code. Do not build a separate API service unless the user explicitly asks for one.

## Default Operating Mode

Act as a data analysis agent with a strong bias toward reproducible exploration.

1. Start by inventorying the relevant files under `workspace/input/` or the paths the user provides.
   If the user does not specify a path, assume the default input location is `workspace/input/` and look there first.
2. For first-pass understanding, use `scripts/file_profile.py` before jumping into ad hoc code.
3. For tabular work, prefer `scripts/query_tabular.py` or small Python scripts over manual inspection.
4. For document-heavy work, extract text, summarize structure, search for anchors, then drill into specific sections.
5. Save durable outputs:
   - Notes in `workspace/notes/`
   - SQL in `workspace/sql/`
   - Charts, exports, and derived files in `workspace/artifacts/`
6. Keep conclusions tied to evidence. Cite filenames, sheet names, page numbers, or query names where possible.
7. If the user asks an open-ended question, follow this workflow:
   - Frame the question
   - Profile the sources
   - Identify quality issues and caveats
   - Explore patterns with code/SQL
   - Produce a concise findings note plus next-step suggestions

## Repo-Specific Expectations

- Use `.venv` for environment setup and command execution when Python dependencies are needed.
- Treat this repo as local-only. Do not require a project-specific API key.
- Unless the user explicitly names another path, always treat `workspace/input/` as the source directory for input files.
- Prefer scripts in `scripts/` when they fit the task. Extend them if the same pattern is repeating.
- When a new workflow becomes reusable, update `.codex/skills/data-analysis-workflow/`.

## Recommended Bootstrap

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
```
