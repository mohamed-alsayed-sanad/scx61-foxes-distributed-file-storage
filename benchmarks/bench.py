"""E3/E4 benchmark: serial baseline + MPI with 1, 2, 4, 6 storage nodes x 3 runs (median reported).
Writes benchmarks/results.csv (raw), benchmarks/summary.csv, docs/speedup.png, benchmarks/fault_results.csv.
    python benchmarks/bench.py          (input: data/bench_input.bin, created if missing)
"""
import csv, os, re, shutil, statistics, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PY, MPIRUN = sys.executable, os.getenv("MPIRUN") or "mpirun"
SRC = os.path.join(ROOT, "data", "bench_input.bin")
TMP = os.path.join(ROOT, ".bench_tmp")
WORKERS, RUNS = [1, 2, 4, 6], 3


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def secs(out):
    return float(re.search(r"([\d.]+)s\s*$", out.strip()).group(1))


def mpi(w, *a):
    return run([MPIRUN, "--allow-run-as-root", "--oversubscribe", "-n", str(w + 1), PY,
                os.path.join(ROOT, "src", "distributed", "mpi_storage.py"), *a])


def main():
    if not os.path.exists(SRC):
        subprocess.check_call(["bash", os.path.join(ROOT, "data", "download.sh")])
    shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
    mb = os.path.getsize(SRC) / 2**20
    print(f"input {mb:.0f} MB, cores available: {os.cpu_count()}")
    rows = []
    for i in range(1, RUNS + 1):
        d = os.path.join(TMP, "s")
        rc, out = run([PY, os.path.join(ROOT, "src", "serial", "storage.py"), "upload", SRC, d, "--nodes", "4"])
        rows.append(("serial", 0, i, secs(out))); print("serial", i, rows[-1][3]); shutil.rmtree(d)
    for w in WORKERS:
        for i in range(1, RUNS + 1):
            d = os.path.join(TMP, "m")
            rc, out = mpi(w, "upload", SRC, d)
            assert rc == 0, out
            rows.append(("mpi", w, i, secs(out))); print("mpi", w, i, rows[-1][3]); shutil.rmtree(d)
    with open(os.path.join(ROOT, "benchmarks", "results.csv"), "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["version", "workers", "run", "seconds", "input_mb", "cores"])
        wr.writerows([(*r, round(mb), os.cpu_count()) for r in rows])
    med = {w: statistics.median(r[3] for r in rows if r[0] == "mpi" and r[1] == w) for w in WORKERS}
    ser = statistics.median(r[3] for r in rows if r[0] == "serial")
    with open(os.path.join(ROOT, "benchmarks", "summary.csv"), "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["workers", "median_s", "speedup_vs_1_worker", "efficiency", "speedup_vs_serial"])
        for w in WORKERS:
            sp = med[1] / med[w]
            wr.writerow([w, round(med[w], 3), round(sp, 2), round(sp / w, 2), round(ser / med[w], 2)])
        wr.writerow(["serial", round(ser, 3), "", "", 1.0])
    plot(med, os.cpu_count())
    fault(mb)
    shutil.rmtree(TMP, ignore_errors=True)


def plot(med, cores):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    ws = WORKERS; sp = [med[1] / med[w] for w in ws]
    plt.figure(figsize=(6, 4))
    plt.plot(ws, ws, "--", color="gray", label="ideal (linear)")
    plt.plot(ws, sp, "o-", color="tab:blue", label="measured (median of 3)")
    for w, s in zip(ws, sp): plt.annotate(f"{s:.2f}x", (w, s), textcoords="offset points", xytext=(5, -12))
    plt.xlabel("storage nodes (MPI workers)"); plt.ylabel("speedup = T(1) / T(N)")
    plt.title(f"Upload speedup ({cores} CPU core(s) on the benchmark machine)"); plt.grid(alpha=.3); plt.legend()
    plt.tight_layout(); plt.savefig(os.path.join(ROOT, "docs", "speedup.png"), dpi=150)


def fault(mb):
    """Extension: kill storage nodes and measure what happens to download."""
    d, out = os.path.join(TMP, "f"), os.path.join(TMP, "f.out")
    mpi(4, "upload", SRC, d)
    rows = []
    for label, dead in [("no failure", ""), ("1 node crashed", "1"), ("2 non-adjacent nodes crashed", "0,2"), ("2 adjacent nodes crashed", "1,2")]:
        t = time.perf_counter()
        rc, o = mpi(4, "download", d, out, *(["--dead", dead] if dead else []))
        rows.append((label, "recovered" if rc == 0 else "DATA LOST (expected)", round(time.perf_counter() - t, 3)))
        print(rows[-1])
    with open(os.path.join(ROOT, "benchmarks", "fault_results.csv"), "w", newline="") as f:
        wr = csv.writer(f); wr.writerow(["scenario", "outcome", "download_seconds_incl_mpi_startup"]); wr.writerows(rows)


if __name__ == "__main__":
    main()
