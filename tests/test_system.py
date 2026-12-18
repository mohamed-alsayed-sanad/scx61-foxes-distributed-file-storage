"""Integration test of the live REST system (4 storage nodes): upload, search, download,
node crash, automatic re-replication, delete.  Run: python tests/test_system.py"""
import os, sys, tempfile, time, requests
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from run import start
API = "http://127.0.0.1:5000"

def wait(cond):
    for _ in range(120):
        try:
            if cond(): return
        except requests.RequestException: pass
        time.sleep(0.5)
    raise AssertionError("timeout")

def test_system():
    procs = start(tempfile.mkdtemp())
    get = lambda p: requests.get(API + p, timeout=10)
    try:
        wait(lambda: get("/dashboard").json()["active_nodes"] == 4)
        data = os.urandom(2_500_000)
        r = requests.post(API + "/upload", files={"file": ("test file.bin", data)})
        assert r.status_code == 201 and len(r.json()["chunks"]) == 3
        assert all(len(c["nodes"]) == 2 for c in r.json()["chunks"])
        assert len(get("/files?q=TEST").json()) == 1 and get("/files?q=nope").json() == []
        assert get("/dashboard").json()["total_files"] == 1
        assert get("/download/test%20file.bin").content == data
        procs["node-1"].kill()
        wait(lambda: get("/dashboard").json()["active_nodes"] == 3)
        assert get("/download/test%20file.bin").content == data
        wait(lambda: all(len(set(c["nodes"]) - {"node-1"}) == 2 for c in get("/files/test%20file.bin").json()["chunks"]))
        assert requests.delete(API + "/files/test%20file.bin").ok
        assert get("/files/test%20file.bin").status_code == 404
    finally:
        for p in procs.values(): p.kill()

if __name__ == "__main__":
    test_system(); print("ALL TESTS PASSED")
