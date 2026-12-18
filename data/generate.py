"""Deterministic synthetic input generator (same seed -> same bytes).

    python data/generate.py <out_file> <size_mb> [--kind text|random] [--seed 42]

text   : compressible, text-like bytes (alphabet of 40 symbols) -> realistic zlib work
random : incompressible bytes (like already-compressed media)
"""
import argparse, sys
import numpy as np

ALPHA = np.frombuffer(b"etaoin shrdlucmfwypvbgkqjxz.,\n0123456789", dtype=np.uint8)


def generate(path, size_mb, kind="text", seed=42):
    rng, left, block = np.random.default_rng(seed), int(size_mb * 2**20), 8 * 2**20
    with open(path, "wb") as f:
        while left > 0:
            n = min(block, left)
            if kind == "random":
                f.write(rng.integers(0, 256, n, dtype=np.uint8).tobytes())
            else:
                f.write(ALPHA[rng.integers(0, len(ALPHA), n)].tobytes())
            left -= n


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out"); ap.add_argument("size_mb", type=float)
    ap.add_argument("--kind", default="text", choices=["text", "random"])
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    generate(a.out, a.size_mb, a.kind, a.seed)
    print(f"wrote {a.out} ({a.size_mb} MB, {a.kind}, seed={a.seed})")
