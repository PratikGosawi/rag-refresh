#!/bin/sh
# Runs the refresh methods side by side, then prints the summary. Every question is asked once at temperature 0.
set -e
cd "$(dirname "$0")"
pids=""
for m in append append_prompt upsert upsert_prompt replace replace_and_sync rebuild; do
  uv run python src/evaluate.py --methods "$m" --out "main_$m" &
  pids="$pids $!"
done
for p in $pids; do wait "$p"; done
for e in 1 2 4 8; do uv run python src/history.py --edits "$e" --out "history_$e"; done
uv run python src/summarize.py main
