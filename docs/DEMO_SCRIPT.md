# Demo video script (3-5 min)

0:00  Problem in one sentence + docs/architecture.png
0:30  `docker compose up -d --build`, `docker compose ps` (all containers up), open http://localhost:5000/dashboard
1:00  `make run`: serial, then MPI, "manifests identical", crash a node, download still equals the original
2:30  `make bench`: show benchmarks/summary.csv and docs/speedup.png, explain where scaling stops
3:30  The failure: docs/FAILURE_LOG.md (hang), run `make test` and show PASS
4:15  `make fail` (REST system): stop storage-node-1, watch the dashboard re-replicate
