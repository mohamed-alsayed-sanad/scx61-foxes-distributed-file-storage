#!/usr/bin/env bash
# Creates the benchmark input. There is no external dataset: the system stores ANY file,
# so we use a seeded generator (reproducible, nothing to download, no licence issue).
#   bash data/download.sh          -> data/bench_input.bin  (64 MB, text-like)
#   BENCH_MB=256 bash data/download.sh
set -euo pipefail
cd "$(dirname "$0")/.."
MB="${BENCH_MB:-64}"
python data/generate.py data/bench_input.bin "$MB" --kind text --seed 42
