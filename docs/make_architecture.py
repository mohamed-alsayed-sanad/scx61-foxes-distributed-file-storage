"""Regenerates docs/architecture.png  (python docs/make_architecture.py)"""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(9, 5.2)); ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6)
def box(x, y, w, h, text, color):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=color, ec="#2c3e50", lw=1.4))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=10)
def arrow(a, b, label="", off=(0, 0.12)):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="<->", color="#34495e", lw=1.3))
    ax.text((a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1], label, fontsize=8, ha="center", color="#34495e")
box(3.4, 5.0, 3.2, 0.7, "Browser / CLI client", "#ecf0f1")
box(3.4, 3.6, 3.2, 0.9, "Web Service  :5000\nsplit 1 MB chunks, SHA-256,\nrepair loop (10 s)", "#d6eaf8")
box(7.0, 3.6, 2.6, 0.9, "Metadata Server :5001\nSQLite: files, replicas,\nnodes + heartbeats", "#fdebd0")
for i, x in enumerate((0.6, 3.9, 7.2), 1):
    box(x, 1.0, 2.2, 0.9, f"Storage Node {i}\nchunk files on disk", "#d5f5e3")
arrow((5.0, 5.0), (5.0, 4.5), "REST")
arrow((6.6, 4.05), (7.0, 4.05), "metadata", (0, 0.15))
for x in (1.7, 5.0, 8.3): arrow((5.0, 3.6), (x, 1.9), "")
ax.text(5.0, 2.75, "PUT / GET / DELETE chunk (2 replicas per chunk)", ha="center", fontsize=8, color="#34495e")
ax.annotate("", xy=(8.9, 3.6), xytext=(8.3, 1.9), arrowprops=dict(arrowstyle="->", ls="--", color="#c0392b"))
ax.text(9.35, 2.6, "heartbeat\nevery 3 s", fontsize=8, color="#c0392b", ha="center")
ax.set_title("Distributed File Storage - architecture", fontsize=12)
plt.savefig("docs/architecture.png", dpi=160, bbox_inches="tight")
