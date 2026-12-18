"""Median of 3 runs -> table (workers, time, speedup, efficiency) + docs/speedup.png"""
import csv, os, statistics as st
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "results.csv"))))
med = {}
for r in rows: med.setdefault((r["version"], int(r["workers"])), []).append(float(r["seconds"]))
med = {k: st.median(v) for k, v in med.items()}
ws = sorted(w for (v, w) in med if v == "distributed")
t1 = med[("distributed", ws[0])]
lines = ["| Workers | Median time (s) | Speedup | Efficiency |", "|---|---|---|---|"]
sp = []
for w in ws:
    s = t1 / med[("distributed", w)]; sp.append(s)
    lines.append(f"| {w} | {med[('distributed', w)]:.2f} | {s:.2f}x | {s / w * 100:.0f}% |")
if ("serial", 0) in med: lines.append(f"| serial (1 process, no network) | {med[('serial', 0)]:.2f} | - | - |")
table = "\n".join(lines); print(table)
open(os.path.join(HERE, "results_table.md"), "w").write(table + "\n")
plt.figure(figsize=(6, 4))
plt.plot(ws, sp, "o-", label="measured"); plt.plot(ws, [w / ws[0] for w in ws], "--", label="ideal")
plt.xlabel("Storage nodes (workers)"); plt.ylabel("Speedup = T(1) / T(N)"); plt.title("Speedup vs workers (median of 3)")
plt.xticks(ws); plt.grid(alpha=.3); plt.legend(); plt.tight_layout()
plt.savefig(os.path.join(HERE, "..", "docs", "speedup.png"), dpi=150)
