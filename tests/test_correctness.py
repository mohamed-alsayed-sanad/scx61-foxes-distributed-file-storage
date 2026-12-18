"""E2 - Correctness: serial result == MPI result.  Prints PASS / FAIL (exit code 0 / 1).

For W = 1, 2, 3 storage nodes, on the same input:
  1. SERIAL and MPI upload produce the IDENTICAL manifest (chunk SHA-256 + placement).
  2. Every stored chunk file is byte-for-byte identical between the two versions.
  3. MPI download reproduces the original file (SHA-256 equal).
Fault-tolerance extension (W = 4):
  4. one crashed node            -> download still equals the original (PASS expected)
  5. two crashed ADJACENT nodes  -> must fail: both copies of some chunk are gone (FAIL expected, proves
     that the test can detect loss and that 2 replicas tolerate exactly 1 failure)

    python tests/test_correctness.py [input_file]
"""
import filecmp, hashlib, os, shutil, subprocess, sys, tempfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PY = sys.executable
MPIRUN = os.getenv("MPIRUN") or "mpirun"
SAMPLE = os.path.join(ROOT, "data", "sample", "sample_text.bin")


def mpi(workers, *args):
    cmd = [MPIRUN, "--allow-run-as-root", "--oversubscribe", "-n", str(workers + 1), PY,
           os.path.join(ROOT, "src", "distributed", "mpi_storage.py"), *args]
    return subprocess.run(cmd, capture_output=True, text=True)


def serial(*args):
    return subprocess.run([PY, os.path.join(ROOT, "src", "serial", "storage.py"), *args],
                          capture_output=True, text=True)


def h(path):
    d = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def same_tree(a, b):
    cmp = filecmp.dircmp(a, b)
    if cmp.left_only or cmp.right_only or cmp.funny_files:
        return False
    _, mism, errs = filecmp.cmpfiles(a, b, cmp.common_files, shallow=False)
    return not mism and not errs and all(same_tree(os.path.join(a, d), os.path.join(b, d)) for d in cmp.common_dirs)


def check(name, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name} {detail}")
    return ok


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else SAMPLE
    tmp, ok = tempfile.mkdtemp(prefix="scx61_"), True
    try:
        print(f"input: {src}  sha256={h(src)[:16]}...")
        for w in (1, 2, 3):
            s, m, out = (os.path.join(tmp, f"{x}{w}") for x in ("serial", "mpi", "out"))
            r1, r2 = serial("upload", src, s, "--nodes", str(w)), mpi(w, "upload", src, m)
            if r1.returncode or r2.returncode:
                print(r1.stderr, r2.stderr); ok = False; continue
            ok &= check(f"W={w}: manifests identical", filecmp.cmp(s + "/manifest.json", m + "/manifest.json", shallow=False))
            ok &= check(f"W={w}: every stored chunk file identical", same_tree(s, m))
            r = mpi(w, "download", m, out)
            ok &= check(f"W={w}: MPI download == original", r.returncode == 0 and h(out) == h(src))
        # fault tolerance
        m, out = os.path.join(tmp, "ft"), os.path.join(tmp, "ft.out")
        mpi(4, "upload", src, m)
        r = mpi(4, "download", m, out, "--dead", "1")
        ok &= check("W=4: 1 node crashed -> file still recovered", r.returncode == 0 and h(out) == h(src))
        r = mpi(4, "download", m, out + "2", "--dead", "0,2")
        ok &= check("W=4: 2 non-adjacent nodes crashed -> file still recovered", r.returncode == 0 and h(out + "2") == h(src))
        r = mpi(4, "download", m, out + "3", "--dead", "1,2")
        ok &= check("W=4: 2 adjacent nodes crashed -> loss detected (expected)", r.returncode != 0)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
