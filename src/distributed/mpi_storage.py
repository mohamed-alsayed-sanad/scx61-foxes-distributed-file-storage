"""MPI DISTRIBUTED STORAGE ENGINE (mpi4py).

rank 0      = coordinator : reads the file, cuts 1 MiB chunks, decides placement, builds the manifest
rank 1..W   = storage nodes: verify SHA-256, compress, write the chunk copies to their own directory

What moves between processes: chunk bytes + SHA (coordinator -> node), ack (node -> coordinator),
chunk requests / decompressed bytes on download. Every chunk is stored twice on two different nodes.

Run:  mpirun -n <W+1> python src/distributed/mpi_storage.py upload <file> <store_dir>
      mpirun -n <W+1> python src/distributed/mpi_storage.py download <store_dir> <out_file> [--dead 1,2]
      (--dead N simulates the crash of storage node N: its copies are unreachable)
"""
import argparse, os, sys, time
from mpi4py import MPI
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from common import layout as L

comm = MPI.COMM_WORLD
rank, size = comm.Get_rank(), comm.Get_size()
WORKERS = size - 1
PUT, GET, STOP = "PUT", "GET", "STOP"


# ---------------------------------------------------------------- storage node (rank >= 1)
def node_loop(root):
    node = rank - 1
    os.makedirs(L.node_dir(root, node), exist_ok=True)
    dead = False
    while True:
        msg = comm.recv(source=0)
        cmd = msg[0]
        if cmd == STOP:
            return
        if cmd == "DEAD":                 # simulated crash: stop answering
            dead = True
            continue
        if cmd == PUT:
            _, idx, rep, digest, data = msg
            ok = L.sha(data) == digest    # integrity check on arrival
            if ok:
                with open(L.chunk_path(root, node, idx, rep), "wb") as f:
                    f.write(L.pack(data))
            comm.send(ok, dest=0)
        elif cmd == GET:
            _, idx, rep, digest = msg
            data = None
            p = L.chunk_path(root, node, idx, rep)
            if not dead and os.path.exists(p):
                with open(p, "rb") as f:
                    cand = L.unpack(f.read())
                data = cand if L.sha(cand) == digest else None   # corrupted copy -> treated as missing
            comm.send(data, dest=0)


# ---------------------------------------------------------------- coordinator (rank 0)
def upload(path, root):
    os.makedirs(root, exist_ok=True)
    chunks, total, sent = [], 0, 0
    wave = []                                    # (worker_rank) per outstanding message
    for idx, data in enumerate(L.read_chunks(path)):
        digest, place = L.sha(data), L.placement(idx, WORKERS)
        for rep, node in enumerate(place):
            comm.send((PUT, idx, rep, digest, data), dest=node + 1)  # standard send; nodes work in parallel
            wave.append(node + 1)
        chunks.append({"idx": idx, "sha": digest, "size": len(data), "nodes": place})
        total += len(data)
        if len(wave) >= 4 * WORKERS:
            drain(wave)
    drain(wave)
    manifest = {"file": os.path.basename(path), "size": total, "chunk_size": L.CHUNK_SIZE,
                "workers": WORKERS, "chunks": chunks}
    L.write_manifest(root, manifest)
    return manifest


def drain(wave):
    for w in wave:
        if not comm.recv(source=w):
            raise IOError("integrity check failed on a storage node")
    wave.clear()


def download(root, out, dead=()):
    m = L.read_manifest(root)
    for d in dead:
        comm.send(("DEAD",), dest=d + 1)         # simulate node crash
    with open(out, "wb") as f:
        for c in m["chunks"]:
            data = None
            for rep, node in enumerate(c["nodes"]):
                if node in dead:
                    continue
                comm.send((GET, c["idx"], rep, c["sha"]), dest=node + 1)
                data = comm.recv(source=node + 1)
                if data is not None:
                    break
            if data is None:
                raise IOError(f"chunk {c['idx']} has no healthy replica")
            f.write(data)
    return m["size"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["upload", "download"])
    ap.add_argument("a"); ap.add_argument("b")
    ap.add_argument("--dead", default="")
    a = ap.parse_args()
    if size < 2:
        sys.exit("need at least 2 MPI ranks (1 coordinator + 1 storage node): mpirun -n 2 ...")
    root = a.a if a.cmd == "download" else a.b
    if rank == 0:
        t, failed = time.perf_counter(), None
        try:
            if a.cmd == "upload":
                m = upload(a.a, a.b)
                msg = f"mpi upload: {m['size']} bytes, {len(m['chunks'])} chunks, {WORKERS} nodes, {time.perf_counter()-t:.3f}s"
            else:
                n = download(a.a, a.b, {int(x) for x in a.dead.split(",") if x})
                msg = f"mpi download: {n} bytes, {WORKERS} nodes, {time.perf_counter()-t:.3f}s"
        except IOError as e:
            failed = e
        finally:
            for w in range(1, size):          # ALWAYS release the storage nodes, even on error
                comm.send((STOP,), dest=w)
        if failed:
            sys.exit(f"mpi {a.cmd} FAILED: {failed}")
        print(msg)
    else:
        node_loop(root)
