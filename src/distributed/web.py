import os, hashlib, uuid, threading, time, requests
from urllib.parse import quote
from flask import Flask, request, jsonify, abort, Response

META = os.getenv("METADATA_URL", "http://127.0.0.1:5001")
app = Flask(__name__)

def meta(method, path, **kw):
    r = requests.request(method, META + path, timeout=10, **kw)
    if r.status_code == 404: abort(404, "File not found")
    r.raise_for_status(); return r.json()

def live(): return {n["id"]: n for n in meta("GET", "/nodes") if n["online"]}
def path(name): return "/files/" + quote(name, safe="")

def send(method, node, cid, **kw):
    try:
        r = requests.request(method, f"{node['url']}/chunks/{cid}", timeout=10, **kw)
        return r if r.ok else None
    except requests.RequestException: return None

def drop(chunks):
    nodes = live()
    for c in chunks:
        for n in c["nodes"]:
            if n in nodes: send("DELETE", nodes[n], c["chunk"])

def fetch(c, nodes):
    for n in c["nodes"]:
        r = n in nodes and send("GET", nodes[n], c["chunk"])
        if r and hashlib.sha256(r.content).hexdigest() == c["sha"]: return r.content

@app.get("/")
def home(): return app.send_static_file("index.html")

@app.get("/files")
def files(): return jsonify(meta("GET", "/files", params={"q": request.args.get("q", "")}))

@app.get("/files/<name>")
def info(name): return meta("GET", path(name))

@app.get("/nodes")
def nodes(): return jsonify(meta("GET", "/nodes"))

@app.get("/dashboard")
def dashboard():
    all_nodes, on = meta("GET", "/nodes"), live().values()
    total, used = sum(n["capacity"] for n in on), sum(n["used"] for n in on)
    status = "down" if not on else "healthy" if len(on) == len(all_nodes) and len(on) > 1 else "degraded"
    return dict(total_files=len(meta("GET", "/files")), active_nodes=len(on), total_storage=total,
                used_storage=used, available_storage=total - used, status=status)

@app.post("/upload")
def upload():
    f = request.files.get("file")
    name = os.path.basename((f.filename or "").replace("\\", "/")) if f else ""
    if name in ("", ".", ".."): abort(400, "No valid file")
    nodes, chunks, size = live(), [], 0
    while data := f.stream.read(2**20):
        c = {"idx": len(chunks), "chunk": uuid.uuid4().hex, "size": len(data), "sha": hashlib.sha256(data).hexdigest(), "nodes": []}
        chunks.append(c)
        for n in sorted(
            nodes.values(),
            key=lambda n: (
                n["used"] / n["capacity"]
                if n["capacity"] > 0
                else float("inf")
            ),
        ):
            if n["capacity"] - n["used"] >= len(data) and send("PUT", n, c["chunk"], data=data):
                c["nodes"].append(n["id"]); n["used"] += len(data)
            if len(c["nodes"]) == 2: break
        if not c["nodes"]:
            drop(chunks); abort(503, "No storage node available")
        size += len(data)
    old = meta("PUT", path(name), json={"size": size, "chunks": chunks})["old"]
    if old: drop(old["chunks"])
    return meta("GET", path(name)), 201

@app.get("/download/<name>")
def download(name):
    info, nodes = meta("GET", path(name)), live()
    if any(not set(c["nodes"]) & set(nodes) for c in info["chunks"]): abort(503, "A chunk has no online replica")
    def stream():
        for c in info["chunks"]:
            data = fetch(c, nodes)
            if data is None: raise IOError("chunk unavailable")
            yield data
    return Response(stream(), mimetype="application/octet-stream", headers={
        "Content-Length": info["size"], "Content-Disposition": "attachment; filename*=UTF-8''" + quote(name)})

@app.delete("/files/<name>")
def delete(name):
    drop(meta("DELETE", path(name))["old"]["chunks"])
    return {"deleted": name}

def repair():  # restore 2 live copies after a node failure
    while True:
        time.sleep(10)
        try:
            nodes = live()
            for f in meta("GET", "/files"):
                for c in f["chunks"]:
                    spare = [i for i in nodes if i not in c["nodes"]]
                    if len(set(c["nodes"]) & set(nodes)) < 2 and spare:
                        data = fetch(c, nodes)
                        if data is not None and send("PUT", nodes[spare[0]], c["chunk"], data=data):
                            meta("POST", "/replicas", json={"node": spare[0], "chunk": c["chunk"]})
        except Exception as e: app.logger.warning("repair: %s", e)

if __name__ == "__main__":
    threading.Thread(target=repair, daemon=True).start()
    app.run(os.getenv("HOST", "127.0.0.1"), int(os.getenv("PORT", 5000)))