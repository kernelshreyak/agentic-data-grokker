Analyze files in this repository using the local data-analysis workflow.

Arguments:

- `$ARGUMENTS`

Resolution rules:

1. If no arguments are provided, analyze `workspace/input/`.
2. If the first argument is a bare filename such as `sales.csv`, resolve it as `workspace/input/sales.csv`.
3. If the first argument is an existing relative or absolute path, use that path directly.
4. If the arguments include `--question "..."`, treat the quoted text as the analysis objective.
5. If no explicit question is provided, do an open-ended first-pass analysis.

Required workflow:

1. Inventory the target path.
2. Use `scripts/file_profile.py` first on the selected file or folder.
3. For tabular files, use `scripts/query_tabular.py` or focused Python analysis.
4. For document files, extract structure and summarize evidence with anchors where possible.
5. Save durable outputs when the analysis is substantial:
   - notes in `workspace/notes/`
   - SQL in `workspace/sql/`
   - charts and exports in `workspace/artifacts/`
6. Keep conclusions tied to filenames, sheet names, page numbers, or query names.

Default prompt to follow:

If the task is open-ended, identify the most relevant sources in the target path, profile them, analyze the important patterns, note data quality caveats, and save concise findings back into the workspace.
