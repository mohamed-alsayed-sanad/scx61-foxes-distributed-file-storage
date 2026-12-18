#!/usr/bin/env bash
# 1, 2, 4, 6 workers x 3 runs (+ serial baseline + fault-tolerance scenarios).
# Outputs: benchmarks/results.csv, benchmarks/summary.csv, benchmarks/fault_results.csv, docs/speedup.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f data/bench_input.bin ] || bash data/download.sh
python benchmarks/bench.py
echo; echo "== summary =="; column -s, -t benchmarks/summary.csv 2>/dev/null || cat benchmarks/summary.csv
