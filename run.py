import os, subprocess, sys, time
ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src", "distributed")

def start(data=os.path.join(ROOT, ".runtime"), nodes=3, web_port=5000, meta_port=5001, base_port=5100, quiet=False):
    """Start metadata server + <nodes> storage nodes + web service as local processes."""
    def run(script, **env):
        return subprocess.Popen([sys.executable, os.path.join(SRC, script)],
                                env={**os.environ, "DATA_DIR": data, **env},
                                stdout=subprocess.DEVNULL if quiet else None, stderr=subprocess.DEVNULL if quiet else None)
    meta_url = f"http://127.0.0.1:{meta_port}"
    procs = {"meta": run("metadata_server.py", PORT=str(meta_port))}
    for i in range(1, nodes + 1):
        procs[f"node-{i}"] = run("storage_node.py", NODE_ID=f"node-{i}", PORT=str(base_port + i), METADATA_URL=meta_url)
    procs["web"] = run("web.py", PORT=str(web_port), METADATA_URL=meta_url)
    return procs

if __name__ == "__main__":
    procs = start()
    print("Dashboard: http://127.0.0.1:5000  (Ctrl+C to stop)")
    try:
        while all(p.poll() is None for p in procs.values()): time.sleep(1)
    except KeyboardInterrupt: pass
    finally:
        for p in procs.values(): p.terminate()
