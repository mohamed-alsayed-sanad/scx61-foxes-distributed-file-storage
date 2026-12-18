"""Our extension - fault-tolerance test: kill one storage node and measure
(1) is the file still downloadable?  (2) time until the node is marked offline,
(3) time until every chunk again has 2 live replicas (automatic re-replication).

Usage: python benchmarks/fault_tolerance.py      -> benchmarks/fault_tolerance.csv
"""
import csv, hashlib, os, random, shutil, sys, tempfile, time
import requests

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from run import start  # noqa: E402

API, RUNS, NODES = "http://127.0.0.1:5000", 3, 3
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fault_tolerance.csv")
data = random.Random(7).randbytes(16 * 2**20)
want = hashlib.sha256(data).hexdigest()
get = lambda p: requests.get(API + p, timeout=10)


def wait(cond, limit=90):
    t = time.perf_counter()
    while time.perf_counter() - t < limit:
        try:
            if cond(): return time.perf_counter() - t
        except requests.RequestException: pass
        time.sleep(0.2)
    raise RuntimeError("timeout")


def once():
    tmp = tempfile.mkdtemp(); procs = start(tmp, nodes=NODES, quiet=True)
    try:
        wait(lambda: get("/dashboard").json()["active_nodes"] == NODES)
        assert requests.post(API + "/upload", files={"file": ("ft.bin", data)}).status_code == 201
        procs["node-1"].kill(); t0 = time.perf_counter()
        readable = hashlib.sha256(get("/download/ft.bin").content).hexdigest() == want
        wait(lambda: get("/dashboard").json()["active_nodes"] == NODES - 1)
        detect = time.perf_counter() - t0
        wait(lambda: all(len(set(c["nodes"]) - {"node-1"}) == 2 for c in get("/files/ft.bin").json()["chunks"]))
        repair = time.perf_counter() - t0
        after = hashlib.sha256(get("/download/ft.bin").content).hexdigest() == want
        return readable, detect, repair, after
    finally:
        for p in procs.values(): p.kill()
        for p in procs.values(): p.wait()
        shutil.rmtree(tmp, ignore_errors=True); time.sleep(1)


if __name__ == "__main__":
    rows = []
    for r in range(1, RUNS + 1):
        readable, detect, repair, after = once()
        rows.append((r, readable, round(detect, 1), round(repair, 1), after)); print(rows[-1], flush=True)
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["run", "readable_right_after_kill", "seconds_to_detect", "seconds_to_full_replication", "readable_after_repair"]); w.writerows(rows)
