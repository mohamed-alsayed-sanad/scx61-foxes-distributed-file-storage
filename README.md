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