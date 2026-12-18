#!/usr/bin/env bash
# Runs 1, 2, 4 and 6 workers x 3 repetitions, writes benchmarks/results.csv,
# the summary table and docs/speedup.png.
set -euo pipefail
cd "$(dirname "$0")/.."
python benchmarks/bench.py 1 2 4 6
python benchmarks/summarize.py
