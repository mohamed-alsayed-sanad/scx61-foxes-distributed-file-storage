# Distributed File Storage System

## Team Information

**Team Name:** Foxes

### Team Members

- Mohamed ElSayed Sanad (Team Leader)
- Mohamed Khadr
- Mohamed Ashraf Othman
- Mohamed Ahmed Elsayed Megahed
- Mohamed Ashraf Ibrahim

---

## Project Overview

The Distributed File Storage System is a Python-based application designed to store, retrieve, and manage files across multiple storage nodes. The system aims to provide reliable, scalable, and fault-tolerant file storage using distributed computing concepts.

---

## Project Objectives

- Store files across multiple nodes.
- Support file upload and download.
- Replicate files for reliability.
- Detect node failures using heartbeat messages.
- Recover data when a node becomes unavailable.

---

## Technologies

- Python 3
- Socket Programming
- Docker
- Git & GitHub

---

## Repository Structure

```
scx61-foxes-distributed-file-storage/
│
├── benchmarks/
├── data/
├── docs/
├── src/
│   ├── serial/
│   └── distributed/
├── tests/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── CONTRIBUTIONS.md
├── run.sh
└── README.md
```

---

## Project Extension

**Heartbeat & Failure Detection**

The system periodically checks the availability of storage nodes. If a node fails, the system detects the failure and redirects operations to available replicas.

---

## Project Status

**Checkpoint 1**

Current progress includes:

- Repository created
- Project structure completed
- Team members assigned
- Initial documentation prepared
- Development environment configured

---

## License

This project is developed for the **SCx61 Distributed Systems** course.

© 2026 Team Foxes
## Our Extension

Heartbeat-based failure detection and automatic file replication between storage nodes.

## Team

Team Foxes

Distributed File Storage System
---

## Running the System

Install and run locally (Python 3.9+): `pip install -r requirements.txt` then `python run.py`, and open http://127.0.0.1:5000

Docker: `docker compose up --build` (stop: `docker compose down`; add `-v` to erase data). Simulate a failure: `docker compose stop storage-node-1`

Client: `python src/distributed/client.py upload|download|search|delete <path or name>`

Tests (stop the app first): `python tests/test_system.py`

## Architecture

```
Browser / client.py
        | REST
     web.py :5000 ------> metadata_server.py :5001 (SQLite)
        | 1 MB chunks, 2 copies        ^ register + heartbeat (3 s)
        v                              |
   storage-node-1   storage-node-2   storage-node-3
```

A node is offline after 10 s without a heartbeat; the web service then copies its chunks to another node.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/files?q=text` | list / search files |
| GET | `/files/<name>` | metadata and chunk locations |
| POST | `/upload` | multipart field `file` (same name overwrites) |
| GET | `/download/<name>` | download |
| DELETE | `/files/<name>` | delete |
| GET | `/nodes` | nodes, usage, heartbeat |
| GET | `/dashboard` | totals and status |

## Folder Structure (added)

```
run.py                  starts everything locally
src/distributed/        metadata_server.py, storage_node.py, web.py, client.py, static/index.html
tests/test_system.py    end-to-end test
```

## Limitations

No authentication. Chunks deleted while their node is offline stay on its disk.
