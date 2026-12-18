"""E2 - correctness: serial result == distributed result. Prints PASS / FAIL.

Same input (fixed seed), both versions, compared by SHA-256 and chunk count.
Run:  python tests/test_correctness.py
"""
import hashlib, os, random, sys, tempfile, time
import requests

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "src", "serial"))
from run import start          # noqa: E402
import storage as serial       # noqa: E402
sys.path.insert(0, os.path.join(ROOT, "src", "distributed"))
import ray, ray_store          # noqa: E402

API = "http://127.0.0.1:5000"
SEED, SIZE = 42, 5_300_000     # 5.3 MB -> 6 chunks (last one partial)


def wait_nodes(n):
    for _ in range(60):
        try:
            if requests.get(API + "/dashboard", timeout=3).json()["active_nodes"] == n: return
        except requests.RequestException: pass
        time.sleep(0.5)
    raise AssertionError("cluster did not start")


def main():
    tmp = tempfile.mkdtemp()
    src = os.path.join(tmp, "input.bin")
    data = random.Random(SEED).randbytes(SIZE)
    open(src, "wb").write(data)
    expected = hashlib.sha256(data).hexdigest()

    # 1) serial baseline
    out = os.path.join(tmp, "serial.out")
    index, _ = serial.roundtrip(src, out)
    serial_sha, serial_chunks = serial.sha256_file(out), len(index)

    # 2a) distributed version 1: Ray (3 worker actors)
    ray.init(num_cpus=3, include_dashboard=False, logging_level="ERROR")
    ws = ray_store.make_workers(3, os.path.join(tmp, "ray"))
    ray_out = os.path.join(tmp, "ray.out")
    ray_index, _ = ray_store.roundtrip(src, ray_out, ws)
    ray_sha, ray_chunks = ray_store.sha256_file(ray_out), len(ray_index)
    ray.shutdown()

    # 2b) distributed version 2: HTTP cluster (3 storage nodes)
    procs = start(os.path.join(tmp, "cluster"), quiet=True)
    try:
        wait_nodes(3)
        r = requests.post(API + "/upload", files={"file": ("input.bin", data)})
        assert r.status_code == 201, r.text
        dist_chunks = len(r.json()["chunks"])
        dist_sha = hashlib.sha256(requests.get(API + "/download/input.bin").content).hexdigest()
    finally:
        for p in procs.values(): p.kill()

    checks = {
        "serial == original": serial_sha == expected,
        "distributed == original": dist_sha == expected,
        "ray == original": ray_sha == expected,
        "serial == ray": serial_sha == ray_sha,
        "serial == http cluster": serial_sha == dist_sha,
        "same chunk count (serial, ray, http)": serial_chunks == ray_chunks == dist_chunks,
    }
    for k, v in checks.items(): print(f"  {'ok ' if v else 'BAD'} {k}")
    print("serial     :", serial_sha, serial_chunks, "chunks")
    print("ray        :", ray_sha, ray_chunks, "chunks")
    print("http       :", dist_sha, dist_chunks, "chunks")
    ok = all(checks.values())
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
