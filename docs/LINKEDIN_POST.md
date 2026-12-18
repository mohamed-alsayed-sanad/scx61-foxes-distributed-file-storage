We built a distributed file storage system as our capstone for SCx61 Distributed Computing at FCAI, Benha University.

The problem: one storage server is a single point of failure and a bottleneck.
What we built: files are cut into 1 MiB chunks, verified with SHA-256 and stored twice on different nodes, on a Docker cluster (REST system with heartbeats + an MPI engine, mpi4py).
Result: <X>x faster on <N> workers (median of 3 runs, 64 MB) and the file is still recovered after one node crashes; verified against a serial baseline.
The hardest part: our MPI download hung forever when a chunk had no healthy replica - rank 0 exited without releasing the storage ranks. We found it by reading the failing path and fixed it with a try/finally.
Code + benchmarks: <GitHub link>
Team: <@member1> <@member2> <@member3> <@member4> <@member5>

#DistributedComputing #ScientificComputing #MPI #Docker
