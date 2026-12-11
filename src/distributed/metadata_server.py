import os, sqlite3, time
from flask import Flask, request, jsonify, abort
app = Flask(__name__)
DATA = os.getenv("DATA_DIR", "data"); os.makedirs(DATA, exist_ok=True)

def q(sql, *a):
    c = sqlite3.connect(f"{DATA}/metadata.db", timeout=10); c.row_factory = sqlite3.Row
    with c: rows = [dict(r) for r in c.execute(sql, a)]
    c.close(); return rows

q("CREATE TABLE IF NOT EXISTS nodes(id TEXT PRIMARY KEY,url TEXT,capacity INT,used INT,seen REAL)")
q("CREATE TABLE IF NOT EXISTS files(name TEXT PRIMARY KEY,size INT,uploaded REAL)")
q("CREATE TABLE IF NOT EXISTS replicas(name TEXT,idx INT,chunk TEXT,size INT,sha TEXT,node TEXT,UNIQUE(chunk,node))")

@app.post("/nodes")  # registration and heartbeat
def beat():
    n = request.json
    q("INSERT OR REPLACE INTO nodes VALUES(?,?,?,?,?)", n["id"], n["url"], n["capacity"], n["used"], time.time())
    return {"ok": True}

@app.get("/nodes")
def nodes():
    out = q("SELECT n.*,COUNT(DISTINCT r.name) files FROM nodes n LEFT JOIN replicas r ON r.node=n.id GROUP BY n.id")
    for n in out:
        n["age"] = round(time.time() - n["seen"], 1); n["online"] = n["age"] < 10
    return jsonify(out)

def full(f):
    f["chunks"] = []
    for r in q("SELECT * FROM replicas WHERE name=? ORDER BY idx,rowid", f["name"]):
        if not f["chunks"] or f["chunks"][-1]["chunk"] != r["chunk"]:
            f["chunks"].append({k: r[k] for k in ("idx", "chunk", "size", "sha")} | {"nodes": []})
        f["chunks"][-1]["nodes"].append(r["node"])
    ids = list(dict.fromkeys(n for c in f["chunks"] for n in c["nodes"]))
    f["storage_node"], f["replica_nodes"] = (ids[0] if ids else None), ids[1:]
    return f

@app.get("/files")
def files():
    rows = q("SELECT * FROM files WHERE instr(lower(name),lower(?))>0 OR ?='' ORDER BY name", *[request.args.get("q", "")]*2)
    return jsonify([full(f) for f in rows])

@app.route("/files/<name>", methods=["GET", "PUT", "DELETE"])
def one(name):
    found = q("SELECT * FROM files WHERE name=?", name)
    old = full(found[0]) if found else None
    if request.method == "GET":
        return old or abort(404)
    if request.method == "DELETE" and not old: abort(404)
    c = sqlite3.connect(f"{DATA}/metadata.db", timeout=10)
    with c:  # one transaction
        c.execute("DELETE FROM files WHERE name=?", (name,)); c.execute("DELETE FROM replicas WHERE name=?", (name,))
        if request.method == "PUT":
            m = request.json
            c.execute("INSERT INTO files VALUES(?,?,?)", (name, m["size"], time.time()))
            c.executemany("INSERT INTO replicas VALUES(?,?,?,?,?,?)", [(name, k["idx"], k["chunk"], k["size"], k["sha"], n) for k in m["chunks"] for n in k["nodes"]])
    c.close(); return {"old": old}

@app.post("/replicas")
def add_replica():
    d = request.json
    q("INSERT OR IGNORE INTO replicas SELECT name,idx,chunk,size,sha,? FROM replicas WHERE chunk=? LIMIT 1", d["node"], d["chunk"])
    return {"ok": True}

if __name__ == "__main__":
    app.run(os.getenv("HOST", "127.0.0.1"), int(os.getenv("PORT", 5001)))
