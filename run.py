import os, subprocess, sys, time
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "distributed")

def start(data=".runtime"):
    def run(script, **env):
        return subprocess.Popen([sys.executable, os.path.join(SRC, script)], env={**os.environ, "DATA_DIR": data, **env})
    procs = {"meta": run("metadata_server.py", PORT="5001")}
    for i in (1, 2, 3, 4):
        procs[f"node-{i}"] = run("storage_node.py", NODE_ID=f"node-{i}", PORT=str(5100 + i))
    procs["web"] = run("web.py", PORT="5000")
    return procs

if __name__ == "__main__":
    procs = start()
    print("Dashboard: http://127.0.0.1:5000  (Ctrl+C to stop)")
    try:
        while all(p.poll() is None for p in procs.values()): time.sleep(1)
    except KeyboardInterrupt: pass
    finally:
        for p in procs.values(): p.terminate()
