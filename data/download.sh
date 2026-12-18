#!/usr/bin/env bash
# This project has no external dataset: its input is arbitrary files.
# This script generates reproducible test files (fixed seed) into data/generated/.
# Usage: bash data/download.sh [size_in_MB]   (default 64)
set -euo pipefail
cd "$(dirname "$0")/.."
SIZE_MB="${1:-64}"
mkdir -p data/generated
python3 - "$SIZE_MB" <<'PY'
import random, sys
mb = int(sys.argv[1])
rng = random.Random(42)
with open(f"data/generated/seed42_{mb}MB.bin", "wb") as f:
    for _ in range(mb): f.write(rng.randbytes(2**20))
print(f"wrote data/generated/seed42_{mb}MB.bin")
PY
