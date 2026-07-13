/analyze command contract for this repository.

Interpret `/analyze [path-or-filename] [--question "..."]` as:

1. Default to `workspace/input/` when no path is provided.
2. Resolve bare filenames inside `workspace/input/`.
3. Use the explicit path directly when one is provided.
4. Start with `scripts/file_profile.py`.
5. Continue with tabular querying, document extraction, charting, and written findings as needed.
6. Save durable outputs in `workspace/notes/`, `workspace/sql/`, and `workspace/artifacts/`.

If no explicit question is provided, run an open-ended exploratory analysis and summarize the most important findings plus caveats.
