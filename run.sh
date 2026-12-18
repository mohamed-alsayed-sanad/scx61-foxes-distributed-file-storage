#!/usr/bin/env bash
# Single entry point.  Inside the container:  bash run.sh run | test | bench | web
set -euo pipefail
cd "$(dirname "$0")"
export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
MPIRUN="mpirun --allow-run-as-root --oversubscribe"
S=data/sample/sample_text.bin
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT

case "${1:-run}" in
  run)   # serial vs MPI on the same input; show that the answers match
    W="${WORKERS:-4}"
    echo "== 1. SERIAL baseline ($W simulated nodes) =="
    python src/serial/storage.py upload "$S" "$T/serial" --nodes "$W"
    echo "== 2. MPI version ($W storage nodes + 1 coordinator) =="
    $MPIRUN -n $((W+1)) python src/distributed/mpi_storage.py upload "$S" "$T/mpi"
    echo "== 3. compare =="
    cmp "$T/serial/manifest.json" "$T/mpi/manifest.json" && echo "manifests identical (same chunk hashes, same placement)"
    diff -r "$T/serial" "$T/mpi" >/dev/null && echo "all stored chunk files identical"
    echo "== 4. crash storage node 1, download anyway =="
    $MPIRUN -n $((W+1)) python src/distributed/mpi_storage.py download "$T/mpi" "$T/out.bin" --dead 1
    cmp "$S" "$T/out.bin" && echo "PASS: recovered file == original despite a dead node"
    ;;
  test)  python tests/test_correctness.py && python tests/test_system.py | tail -1 ;;
  bench) bash benchmarks/run_benchmarks.sh ;;
  web)   python run.py ;;
  *) echo "usage: bash run.sh run|test|bench|web"; exit 1 ;;
esac
