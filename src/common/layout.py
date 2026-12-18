"""Shared layout rules so the serial and MPI versions produce IDENTICAL results.

Chunking : fixed 1 MiB chunks (same as the REST service in web.py).
Placement: chunk i -> primary node (i % W), replica node ((i + 1) % W).
           With W == 1 both copies live on the single node (same work, one failure domain).
Storage  : each copy is zlib-compressed (level 6) and written to <root>/node-<k>/<idx>.r<0|1>.z
Manifest : deterministic JSON (no timestamps / random ids) so two runs can be compared byte-for-byte.
"""
import hashlib, json, os, zlib

CHUNK_SIZE = 1 << 20
ZLEVEL = 6
REPLICAS = 2


def placement(idx, workers):
    return [(idx + r) % workers for r in range(REPLICAS)]


def node_dir(root, node):
    return os.path.join(root, f"node-{node}")


def chunk_path(root, node, idx, replica):
    return os.path.join(node_dir(root, node), f"{idx:06d}.r{replica}.z")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pack(data):
    return zlib.compress(data, ZLEVEL)


def unpack(blob):
    return zlib.decompress(blob)


def write_manifest(root, manifest):
    with open(os.path.join(root, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)


def read_manifest(root):
    with open(os.path.join(root, "manifest.json")) as f:
        return json.load(f)


def read_chunks(path):
    with open(path, "rb") as f:
        while data := f.read(CHUNK_SIZE):
            yield data
