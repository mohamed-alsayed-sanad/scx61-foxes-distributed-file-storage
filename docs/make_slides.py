"""Builds docs/slides.pdf (10 slides) from the HTML below. Edit the [FILL IN] parts, then:
    python docs/make_slides.py
"""
import base64, os
from playwright.sync_api import sync_playwright
H = os.path.dirname(os.path.abspath(__file__))
img = lambda n: "data:image/png;base64," + base64.b64encode(open(os.path.join(H, n), "rb").read()).decode()
table = open(os.path.join(H, "..", "benchmarks", "results_table.md")).read().strip().splitlines()
rows = "".join("<tr>" + "".join(f"<{'th' if i == 0 else 'td'}>{c.strip()}</{'th' if i == 0 else 'td'}>" for c in l.strip("|").split("|")) + "</tr>"
               for i, l in enumerate(table) if i != 1)
def s(title, body): return f"<section><h1>{title}</h1>{body}</section>"
slides = [
 s("Distributed File Storage", "<p class=big>Team Foxes - SCx61 Distributed Computing, BFCAI Benha University</p><p>Files split into 1 MB chunks, 2 replicas each, self-healing after a node crash (full re-replication in 10-20 s)</p>"),
 s("The problem", "<ul><li>One file server = one point of failure: disk dies, files are gone</li><li>One machine limits capacity and bandwidth</li><li>We store each chunk on 2 different workers and repair automatically</li></ul>"),
 s("Architecture", f"<img src='{img('architecture.png')}' style='height:420px'>"),
 s("What is distributed and how", "<ul><li><b>Ray</b>: each storage worker is an actor (separate process); the driver sends every 1 MB chunk to 2 workers; reads are parallel</li><li><b>HTTP cluster</b>: web service + metadata server + 3 storage nodes in Docker; heartbeat every 3 s; repair loop every 10 s</li></ul>"),
 s("Live demo", "<ul><li>docker compose up -d --build</li><li>make run  (upload, download, compare)</li><li>Fallback: demo video (link in README)</li></ul>"),
 s("Correctness proof", "<ul><li>tests/test_correctness.py: same seeded file through serial, Ray and HTTP cluster</li><li>SHA-256 of the 3 outputs equals the original; same chunk count</li><li>Prints <b>PASS</b></li></ul>"),
 s("Benchmark", f"<table>{rows}</table><img src='{img('speedup.png')}' style='height:300px'>"),
 s("The failure: symptom - evidence - fix", "<p class=big>[FILL IN: the real bug your team hit, from docs/FAILURE_LOG.md]</p>"),
 s("Our extension + limitations", "<ul><li>Extension: kill a storage node; file stays readable; detected in ~9.6 s; 2 replicas restored in 10-20 s</li><li>Limits: speedup stops at 2.0x with 6 workers (driver bottleneck, communication cost, shared CPU and disk); web and metadata servers are single points of failure; no authentication</li></ul>"),
 s("What each member did", "<p class=big>[FILL IN from CONTRIBUTIONS.md: one line per member]</p>"),
]
html = "<style>@page{size:1280px 720px;margin:0}body{margin:0;font-family:Arial,sans-serif}section{width:1280px;height:720px;box-sizing:border-box;padding:50px 70px;page-break-after:always;background:#fff;color:#17202a}h1{color:#1f4e79;border-bottom:4px solid #e67e22;padding-bottom:8px}li,p{font-size:28px;line-height:1.5}.big{font-size:32px}table{border-collapse:collapse;font-size:22px;margin-bottom:10px}td,th{border:1px solid #bbb;padding:6px 14px}img{display:block;margin:auto}</style>" + "".join(slides)
open(os.path.join(H, "_slides.html"), "w").write(html)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(); pg.goto("file://" + os.path.join(H, "_slides.html"))
    pg.pdf(path=os.path.join(H, "slides.pdf"), width="1280px", height="720px", print_background=True); b.close()
os.remove(os.path.join(H, "_slides.html"))
print("wrote docs/slides.pdf")