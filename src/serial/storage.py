"""Serial baseline: the same task as the distributed system, in ONE process.

Task: split a file into 1 MB chunks, keep 2 copies of every chunk (each with a
SHA-256 checksum), then read the chunks back and rebuild the file.
No network, no HTTP, no other process: this is the reference for E1/E2/E3.

Usage:  python src/serial/storage.py <file>
"""
import hashlib, os, shutil, sys, tempfile, time

CHUNK = 2**20      # 1 MB, same as the distributed version
REPLICAS = 2       # same replication factor


def store(path, root):
    """Write every chunk twice under root/copy-<i>/ ; return the chunk index."""
    index = []
    with open(path, "rb") as f:
        while data := f.read(CHUNK):
            sha = hashlib.sha256(data).hexdigest()
            for r in range(REPLICAS):
                d = os.path.join(root, f"copy-{r}"); os.makedirs(d, exist_ok=True)
                with open(os.path.join(d, sha), "wb") as out: out.write(data)
            index.append({"sha": sha, "size": len(data)})
    return index


def load(index, root, dest):
    """Rebuild the file from the chunks, verifying each checksum."""
    with open(dest, "wb") as out:
        for c in index:
            with open(os.path.join(root, "copy-0", c["sha"]), "rb") as f: data = f.read()
            if hashlib.sha256(data).hexdigest() != c["sha"]: raise IOError("corrupt chunk")
            out.write(data)


def roundtrip(path, dest):
    """Upload + download in one process. Returns (index, seconds)."""
    root = tempfile.mkdtemp(prefix="serial-")
    t = time.perf_counter()
    try:
        index = store(path, root); load(index, root, dest)
    finally:
        shutil.rmtree(root, ignore_errors=True)
    return index, time.perf_counter() - t


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while b := f.read(CHUNK): h.update(b)
    return h.hexdigest()


if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit("usage: storage.py <file>")
    out = tempfile.mktemp(prefix="serial-out-")
    idx, sec = roundtrip(sys.argv[1], out)
    print(f"chunks={len(idx)} time={sec:.3f}s sha256={sha256_file(out)}")
    os.remove(out)
