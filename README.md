# Distributed File Storage: files split into 1 MB chunks, 2 replicas each, survives a node crash (full re-replication in about 10-20 s)

## Team
**Team Foxes** - SCx61 Distributed Computing, BFCAI Benha University, Fall 2026.

| Member | GitHub |
|--------|--------|
| Mohamed ElSayed Sanad (Team Leader) | @TODO |
| Mohamed Khedr | @TODO |
| Mohamed Ashraf Othman | @TODO |
| Mohamed Ahmed Elsayed Megahed | @TODO |
| Mohamed Ashraf Ibrahim Anwar | @mohamed1425678 |

## Demo
- Video (3-5 min): TODO_VIDEO_LINK
- ![demo](docs/screenshots/dashboard.png)

## The problem
A single file server is a single point of failure: if its disk or machine dies, every file is unavailable or lost, and one machine's capacity and bandwidth cap the whole service. Anyone storing important files (teams, labs, small companies) needs the data to stay readable when a machine fails, and to grow by adding machines. We built a small distributed store that splits files across several storage nodes, keeps two copies of every chunk, and repairs itself after a failure.

## Architecture
The project has two distributed implementations of the same task: a **Ray** version (`ray_store.py`, used for the benchmark) and an **HTTP cluster** (Flask services in Docker, with web dashboard, heartbeats and automatic repair, used for the fault-tolerance extension).

![architecture](docs/architecture.png)

- **Web service** (`web.py`, :5000): REST API and dashboard; splits uploads into 1 MB chunks, computes SHA-256, writes each chunk to 2 nodes, verifies checksums on download, runs the repair loop every 10 s.
- **Metadata server** (`metadata_server.py`, :5001): SQLite database of files, chunk replicas and nodes; marks a node offline after 10 s without heartbeat.
- **Storage nodes** (`storage_node.py`): store chunk files on disk and send a heartbeat every 3 s.
- **Ray workers** (`ray_store.py`): each storage worker is a Ray actor (a separate process) with its own directory; the driver sends each 1 MB chunk to 2 different workers and reads chunks back in parallel.
- **Client** (`client.py`): command-line upload / download / search / delete.
- What moves between them: chunk bytes (web <-> nodes over HTTP), metadata (web <-> metadata server), heartbeats (nodes -> metadata server).

## Quick start
```bash
git clone https://github.com/<you>/scx61-foxes-distributed-file-storage.git && cd scx61-foxes-distributed-file-storage
docker compose up -d --build
make run        # uploads data/sample/sample_2_5MB.bin through the cluster, downloads it, checks it is identical
make bench      # 1, 2, 4, 6 workers x 3 runs -> benchmarks/results.csv + docs/speedup.png
docker compose down
```
Dashboard: http://127.0.0.1:5000. Correctness test: `make test` (runs locally, needs `pip install -r requirements.txt`).
No Docker? `pip install -r requirements.txt && python run.py`.

## Results
Workload: 8 files of 16 MB (128 MB total, fixed seeds). Each file is split into 1 MB chunks, stored with 2 replicas and read back (SHA-256 verified). Workers = Ray storage actors (`src/distributed/ray_store.py`). Median of 3 runs (`benchmarks/results.csv`). Speedup = T(1)/T(N), efficiency = speedup/N.

| Workers | Median time (s) | Speedup | Efficiency |
|---|---|---|---|
| 1 | 2.51 | 1.00x | 100% |
| 2 | 1.91 | 1.31x | 66% |
| 4 | 1.33 | 1.89x | 47% |
| 6 | 1.25 | 2.00x | 33% |
| serial (1 process, no network) | 2.06 | - | - |

![speedup](docs/speedup.png)

**Reading the result:** distribution gives a real speedup: 2.00x with 6 workers (1.89x with 4) over 1 worker, and from 4 workers on it is faster than the serial baseline (1.25 s vs 2.06 s, about 1.65x). With 1 worker it is slower than serial (2.51 s vs 2.06 s) because Ray adds communication and serialization overhead. **Why scaling stops** (efficiency falls from 66% at 2 workers to 33% at 6): (1) the driver process reads each file and collects every chunk, so part of the work stays serial (Amdahl's law); (2) the work per chunk is small (one SHA-256 and one 1 MB write), so moving the bytes between processes through the Ray object store costs a large share of the time; (3) all workers run on the same machine and share its CPU cores and disk, so adding workers beyond the available cores or disk bandwidth gives no extra hardware. The real value of the system is availability (2 replicas on different workers) and capacity across machines.

## Correctness
`tests/test_correctness.py` generates a file with a fixed seed (5.3 MB), runs it through the serial version (`src/serial/storage.py`), the Ray version (`src/distributed/ray_store.py`) and the HTTP cluster, and compares SHA-256 of the original and of the three outputs, plus the chunk count. It prints `PASS` or `FAIL` (`make test`). `tests/test_system.py` additionally checks search, delete, and that downloads still work after a node is killed.

## Our extension
**Fault-tolerance test with measured recovery**: we kill a storage node while it holds data (`benchmarks/fault_tolerance.py`, 3 runs) and measure: file still downloadable immediately (yes in 3/3 runs), time until the node is marked offline (about 9.6 s, matching the 10 s heartbeat timeout), and time until every chunk again has 2 live replicas through automatic re-replication (9.9 s, 19.7 s, 19.8 s - it depends on where the 10 s repair loop is). Raw data: `benchmarks/fault_tolerance.csv`.

## What broke and how we fixed it
TODO: 3 lines about the real failure + link to [docs/FAILURE_LOG.md](docs/FAILURE_LOG.md).

## Limitations and next steps
- Speedup stops at about 2x with 6 workers on one machine (driver bottleneck, communication cost, shared CPU and disk); real gains need workers on separate machines and heavier work per chunk.
- Web service and metadata server are single points of failure (only storage nodes are replicated).
- No authentication; chunks deleted while their node is offline stay on that node's disk.
- Repair runs every 10 s, so recovery time has a 0-10 s jitter. Next: metadata replication, load balancing, authentication.

## Tech stack
Python 3.11 (Docker image `python:3.11-slim`), Ray 2.61.0, Flask 3.1.3, requests 2.34.2, SQLite, matplotlib 3.11.2 (charts), Docker Compose.

## Acknowledgements
SCx61 Distributed Computing, Faculty of Computers and AI, Benha University - thanks to the instructor and the TA (Nourhan). No external dataset: test data is generated with a fixed seed (see `data/README.md`).

LinkedIn post: TODO_LINK (add after publishing)
