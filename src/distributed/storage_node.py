"""
Storage Node Module

Team member: Mohamed Khder

Handles chunk storage, retrieval, and deletion.
Sends periodic heartbeats to the Metadata Server.
"""
import os, threading, time, requests
from flask import Flask, request, send_file, abort

ID = os.getenv("NODE_ID", "node-1"); PORT = int(os.getenv("PORT", 5101))
DIR = os.path.abspath(os.path.join(os.getenv("DATA_DIR", "data"), ID))
app = Flask(__name__)

@app.route("/chunks/<cid>", methods=["GET", "PUT", "DELETE"])
def chunk(cid):
    if not cid.isalnum(): abort(400)
    p = os.path.join(DIR, cid)
    if request.method == "PUT":
        with open(p, "wb") as f: f.write(request.data)
    elif not os.path.exists(p): abort(404)
    elif request.method == "GET": return send_file(p)
    else: os.remove(p)
    return {"ok": True}

def heartbeat():
    while True:
        try:
            requests.post(os.getenv("METADATA_URL", "http://127.0.0.1:5001") + "/nodes", timeout=3, json={
                "id": ID, "url": os.getenv("NODE_URL", f"http://127.0.0.1:{PORT}"),
                "capacity": int(os.getenv("CAPACITY_MB", 500)) * 2**20,
                "used": sum(e.stat().st_size for e in os.scandir(DIR))})
        except (requests.RequestException, OSError): pass
        time.sleep(3)

def main():
    os.makedirs(DIR, exist_ok=True)
    threading.Thread(target=heartbeat, daemon=True).start()
    app.run(os.getenv("HOST", "127.0.0.1"), PORT)

if __name__ == "__main__":
    main()
