# Distributed file storage: 4-node chunked replication with an MPI engine, verified against a serial baseline

Files are cut into 1 MiB chunks, verified with SHA-256 and stored on two different nodes; one crashed node never loses data.
(Measured speedup: see section 7.)

## 2. Team
**Team Foxes** - SCx61 Distributed Computing, BFCAI Benha University, Fall 2026

| Member | GitHub |
|---|---|
| Mohamed ElSayed Sanad (Team Leader) | @mohamed-alsayed-sanad |
| Mohamed Khedr | @<handle> |
| Mohamed Ashraf Othman | @<handle> |
| Mohamed Ahmed Elsayed Megahed | @<handle> |
| Mohamed Ashraf Ibrahim Anwar | @<handle> |

## 3. Demo
- Video (3-5 min): **<paste YouTube / Drive link>**
- LinkedIn post: **<paste link after publishing>**
- Screenshots: ![correctness](docs/screenshots/correctness_pass.png) ![benchmark](docs/screenshots/benchmark_summary.png)

## 4. The problem
Storing everything on one server means one failure loses or blocks every file, one disk limits capacity, and many users share one bottleneck.
Teams that store files (backups, media, logs) need the data split over several machines, kept in two copies, checked for corruption,
and repaired automatically when a machine dies. One machine cannot give availability, only more capacity at a higher price.

## 5. Architecture
![architecture](docs/architecture.png)

- **web** (Flask :5000): REST + dashboard; cuts files into 1 MiB chunks, hashes them, writes two replicas, serves downloads.
- **metadata-server** (Flask :5001, SQLite): file/chunk/replica table, receives node heartbeats (every 3 s; offline after 10 s).
- **storage-node-1..4** (Flask :5101): store chunks on their own volume; a repair loop in `web` restores 2 live copies after a failure.
- **MPI engine** (`src/distributed/mpi_storage.py`): rank 0 = coordinator, ranks 1..W = storage nodes. Moves between them: chunk bytes + SHA (rank 0 -> node), ack (node -> rank 0), chunk bytes on download.
- **Serial baseline** (`src/serial/storage.py`): the same pipeline in one process, same chunking, placement and compression (`src/common/layout.py`).

## 6. Quick start
Needs Docker only.
```bash
git clone https://github.com/mohamed-alsayed-sanad/scx61-foxes-distributed-file-storage.git && cd scx61-foxes-distributed-file-storage
docker compose up -d --build   # metadata + 4 nodes + web + mpi container
make run                       # serial vs MPI on the sample, compare, crash a node, download anyway
make test                      # correctness (PASS/FAIL) + live system test
make bench                     # 1/2/4/6 workers x 3 runs -> benchmarks/results.csv, docs/speedup.png
docker compose down
```
Dashboard: http://localhost:5000/dashboard. Live failure demo: `make fail` (stops `storage-node-1`).
Without Docker (needs OpenMPI): `pip install -r requirements.txt && bash run.sh run`.

CLI of the REST system: `python src/distributed/client.py upload|download|search|delete <path or name>`.
REST: `GET /files?q=`, `GET /files/<name>`, `POST /upload`, `GET /download/<name>`, `DELETE /files/<name>`, `GET /nodes`, `GET /dashboard`.

## 7. Results
Upload of a 64 MB generated file (`data/download.sh`), median of 3 runs (`benchmarks/results.csv`). Speedup = T(1 worker) / T(N workers), efficiency = speedup / N.

| workers | median time (s) | speedup vs 1 worker | efficiency | speedup vs serial |
|---|---|---|---|---|
| 1 | 4.528 | 1.0 | 1.0 | 0.99 |
| 2 | 4.509 | 1.0 | 0.5 | 1.0 |
| 4 | 4.679 | 0.97 | 0.24 | 0.96 |
| 6 | 4.663 | 0.97 | 0.16 | 0.96 |
| serial | 4.494 | - | - | 1.0 |

![speedup](docs/speedup.png)

> **Measurement environment: these committed numbers were produced on a machine with 1 CPU core, so no parallel hardware was available.**
> Result: flat speedup (about 1.0x) and about 1% MPI overhead versus the serial version. Run `make bench` on a multi-core machine and commit the new
> `results.csv`/`speedup.png`; update this table and the title line with the number you measure.

Why scaling stops: (1) the number of CPU cores bounds the speedup, workers beyond the core count only share time slices; (2) the coordinator reads the file,
hashes every chunk and sends every byte twice, so that part is serial (Amdahl's law); (3) every chunk crosses MPI (pickle + copy), which costs more than it saves for small inputs.

**Our extension: fault tolerance.** Download after crashing storage nodes (W=4, simulated crash: the node stops answering):

| scenario | outcome |
|---|---|
| no failure | recovered |
| 1 node crashed | recovered |
| 2 non-adjacent nodes crashed | recovered |
| 2 adjacent nodes crashed | DATA LOST (expected) |

One crash is always survived, two crashes only when the nodes are not neighbours, because chunk i lives on nodes i%W and (i+1)%W. The loss is detected, not silent.

## 8. Correctness
`tests/test_correctness.py` (run by `make test`) uploads the same input with the serial and the MPI version for W = 1, 2, 3 and checks:
identical `manifest.json` (SHA-256 and placement of every chunk), every stored chunk file byte-identical, MPI download SHA-256 equals the original.
It then crashes nodes (extension) and prints `PASS` or `FAIL`. `tests/test_system.py` tests the live REST system (upload, search, node kill, re-replication, delete).

## 9. What broke and how we fixed it
The MPI download hung forever when a chunk had lost both replicas: rank 0 raised an error and exited while the storage ranks waited in `recv()`.
We found it by reading the failing path, fixed it with a `try/finally` that always sends STOP, and proved it with `rc=1` and a PASS test run.
Details: [docs/FAILURE_LOG.md](docs/FAILURE_LOG.md).

## 10. Limitations and next steps
- The committed benchmark comes from a 1-core machine (no speedup possible); re-measure on multi-core hardware.
- MPI node crash is simulated (node stops answering); a real `kill` aborts an MPI job, so true recovery needs MPI fault tolerance (ULFM) or Ray/Spark.
- Rank 0 is a bottleneck and single point of failure; metadata server is a single point of failure in the REST system.
- No authentication; chunks deleted while a node is offline can remain on its disk.
- Next: parallel client reads, erasure coding instead of 2 full copies, authentication, an MPI-vs-Ray comparison.

## 11. Tech stack
Python 3.12 (Docker image `python:3.12-slim`), OpenMPI (Debian package) + mpi4py 4.1.2, Flask 3.1.3, requests 2.34.2, numpy 2.5.4, matplotlib 3.11.2, SQLite, Docker Compose.

## 12. Acknowledgements
SCx61 Distributed Computing, Faculty of Computers and AI, Benha University - instructor and TA. Data: generated by `data/generate.py` (no third-party dataset).
