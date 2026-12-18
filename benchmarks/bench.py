"""E3 - benchmark: serial baseline vs the Ray version with 1, 2, 4, 6 workers x 3 runs.

Workload: FILES files of FILE_MB each (fixed seeds), each stored (2 replicas) and read back.
Output: raw timings in benchmarks/results.csv

Usage: python benchmarks/bench.py [workers ...]      (default: 1 2 4 6)
Env:   RUNS=3  FILES=8  FILE_MB=16
"""
import csv, os, random, shutil, sys, tempfile, time
import ray

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src", "serial")); sys.path.insert(0, os.path.join(HERE, "..", "src", "distributed"))
import storage as serial        # noqa: E402
import ray_store                # noqa: E402

RUNS, FILES, FILE_MB = (int(os.getenv(k, d)) for k, d in (("RUNS", 3), ("FILES", 8), ("FILE_MB", 16)))
OUT = os.path.join(HERE, "results.csv")


def make_inputs(tmp):
    paths = []
    for i in range(FILES):
        p = os.path.join(tmp, f"in{i}.bin"); open(p, "wb").write(random.Random(i).randbytes(FILE_MB * 2**20)); paths.append(p)
    return paths


def serial_run(paths, tmp):
    t = time.perf_counter()
    for p in paths: serial.roundtrip(p, os.path.join(tmp, "out.bin"))
    return time.perf_counter() - t


def ray_run(paths, tmp, n):
    ray.init(num_cpus=max(n, 2), include_dashboard=False, logging_level="ERROR")
    try:
        workers = ray_store.make_workers(n, os.path.join(tmp, f"ray-{n}"))
        ray.get([w.__ray_ready__.remote() for w in workers])      # actors started: not timed
        t = time.perf_counter()
        for p in paths: ray_store.roundtrip(p, os.path.join(tmp, "out.bin"), workers)
        return time.perf_counter() - t
    finally:
        ray.shutdown(); shutil.rmtree(os.path.join(tmp, f"ray-{n}"), ignore_errors=True)


if __name__ == "__main__":
    workers = [int(a) for a in sys.argv[1:]] or [1, 2, 4, 6]
    tmp = tempfile.mkdtemp(); paths = make_inputs(tmp); rows = []
    for r in range(1, RUNS + 1):
        s = serial_run(paths, tmp); rows.append(("serial", 0, r, round(s, 3))); print(f"serial run {r}: {s:.2f}s", flush=True)
    for w in workers:
        for r in range(1, RUNS + 1):
            s = ray_run(paths, tmp, w); rows.append(("distributed", w, r, round(s, 3))); print(f"{w} workers run {r}: {s:.2f}s", flush=True)
    with open(OUT, "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["version", "workers", "run", "seconds"]); wr.writerows(rows)
    shutil.rmtree(tmp, ignore_errors=True); print("wrote", OUT)
