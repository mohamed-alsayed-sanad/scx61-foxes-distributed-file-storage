"""Ray version of the SAME task as src/serial/storage.py.

Each storage worker is a Ray actor (a separate process) with its own directory.
The driver splits the file into 1 MB chunks and sends every chunk to 2 different
workers (replication = 2); the workers hash and write chunks in parallel.
Reading fetches each chunk from a worker, in parallel, and verifies its SHA-256.

Usage:  python src/distributed/ray_store.py <file> [workers]
"""
import hashlib, os, shutil, sys, tempfile, time
import ray

CHUNK = 2**20
REPLICAS = 2


@ray.remote
class StorageWorker:
    def __init__(self, root):
        self.dir = root; os.makedirs(root, exist_ok=True)

    def put(self, data):
        sha = hashlib.sha256(data).hexdigest()
        with open(os.path.join(self.dir, sha), "wb") as f: f.write(data)
        return sha

    def get(self, sha):
        with open(os.path.join(self.dir, sha), "rb") as f: data = f.read()
        if hashlib.sha256(data).hexdigest() != sha: raise IOError("corrupt chunk")
        return data


def make_workers(n, root):
    return [StorageWorker.remote(os.path.join(root, f"worker-{i}")) for i in range(n)]


def store(path, workers):
    """Send every chunk to REPLICAS different workers; return [(sha, [worker ids])]."""
    futures, owners = [], []
    n = len(workers)
    with open(path, "rb") as f:
        i = 0
        while data := f.read(CHUNK):
            ref = ray.put(data)                     # one copy in the object store, shared
            ids = [(i + r) % n for r in range(min(REPLICAS, n))]
            futures.append([workers[w].put.remote(ref) for w in ids]); owners.append(ids); i += 1
    shas = [ray.get(fs)[0] for fs in futures]
    return list(zip(shas, owners))


def load(index, workers, dest):
    refs = [workers[ids[0]].get.remote(sha) for sha, ids in index]   # parallel reads
    with open(dest, "wb") as out:
        for data in ray.get(refs): out.write(data)


def roundtrip(path, dest, workers):
    t = time.perf_counter()
    index = store(path, workers); load(index, workers, dest)
    return index, time.perf_counter() - t


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(CHUNK): h.update(b)
    return h.hexdigest()


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit("usage: ray_store.py <file> [workers]")
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    ray.init(num_cpus=max(n, 2), include_dashboard=False, logging_level="ERROR")
    root = tempfile.mkdtemp(prefix="ray-store-")
    ws = make_workers(n, root); out = os.path.join(root, "out.bin")
    idx, sec = roundtrip(sys.argv[1], out, ws)
    print(f"workers={n} chunks={len(idx)} time={sec:.3f}s sha256={sha256_file(out)}")
    shutil.rmtree(root, ignore_errors=True)
