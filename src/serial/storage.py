"""SERIAL BASELINE (E1): the whole storage pipeline in ONE plain Python process.

For every 1 MiB chunk: hash -> compress -> write 2 replicas to simulated node directories.
Same chunking, placement and compression as the MPI version (src/common/layout.py).

Usage:
    python src/serial/storage.py upload   <file> <store_dir> --nodes 4
    python src/serial/storage.py download <store_dir> <out_file> [--dead 1,2]
"""
import argparse, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import layout as L


def upload(path, root, nodes):
    os.makedirs(root, exist_ok=True)
    for n in range(nodes):
        os.makedirs(L.node_dir(root, n), exist_ok=True)
    chunks, size = [], 0
    for idx, data in enumerate(L.read_chunks(path)):
        digest, place = L.sha(data), L.placement(idx, nodes)
        for r, node in enumerate(place):
            # each copy gets the same per-node work the MPI storage node does: verify SHA + compress + write
            assert L.sha(data) == digest
            with open(L.chunk_path(root, node, idx, r), "wb") as f:
                f.write(L.pack(data))
        chunks.append({"idx": idx, "sha": digest, "size": len(data), "nodes": place})
        size += len(data)
    manifest = {"file": os.path.basename(path), "size": size, "chunk_size": L.CHUNK_SIZE,
                "workers": nodes, "chunks": chunks}
    L.write_manifest(root, manifest)
    return manifest


def download(root, out, dead=()):
    """Rebuild a file. Copies on nodes listed in `dead` are treated as unreachable."""
    m = L.read_manifest(root)
    with open(out, "wb") as f:
        for c in m["chunks"]:
            data = None
            for r, node in enumerate(c["nodes"]):
                p = L.chunk_path(root, node, c["idx"], r)
                if node in dead or not os.path.exists(p):
                    continue
                with open(p, "rb") as g:
                    cand = L.unpack(g.read())
                if L.sha(cand) == c["sha"]:
                    data = cand
                    break
            if data is None:
                raise IOError(f"chunk {c['idx']} has no healthy replica")
            f.write(data)
    return m["size"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["upload", "download"])
    ap.add_argument("a"); ap.add_argument("b")
    ap.add_argument("--nodes", type=int, default=4)
    ap.add_argument("--dead", default="")
    a = ap.parse_args()
    t = time.perf_counter()
    if a.cmd == "upload":
        m = upload(a.a, a.b, a.nodes)
        print(f"serial upload: {m['size']} bytes, {len(m['chunks'])} chunks, {time.perf_counter()-t:.3f}s")
    else:
        dead = {int(x) for x in a.dead.split(",") if x}
        n = download(a.a, a.b, dead)
        print(f"serial download: {n} bytes, {time.perf_counter()-t:.3f}s")
