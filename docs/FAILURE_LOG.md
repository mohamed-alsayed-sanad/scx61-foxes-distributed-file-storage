# Failure log

## Failure 1: the MPI download hangs forever when a chunk has no healthy replica

- **Symptom**: `python tests/test_correctness.py` never finished (killed by a 300 s timeout, no output). The last step
  it runs is the scenario "2 adjacent storage nodes crashed". We had to kill the run and the leftover
  `mpirun` / `mpi_storage.py` processes by hand.
- **Hypotheses**:
  1. Deadlock between `comm.send` in `upload()` and the acks read in `drain()` (send/recv mismatch).
  2. Compression or hashing is slow on the input (a performance problem, not a hang).
  3. Rank 0 left the program through an exception and the storage ranks stayed blocked in `comm.recv()`, so `mpirun` never ends.
- **Tests**:
  1. Upload and the normal downloads (`--dead 1`, `--dead 2`) had already passed in a smoke test with the same code,
     so the send/recv pairing is correct, and the hang appeared only in the one scenario where chunk 1 has both replicas on dead nodes.
  2. The same input is processed in about 0.15 s, so slowness cannot explain a hang of more than 300 s.
  3. Reading `download()`: when no replica answers it does `raise IOError`. The `STOP` messages were sent only after
     a successful run, so on error rank 0 exits and ranks 1..W wait for a message that never comes. This fits the evidence.
- **Root cause**: the coordinator did not release the storage nodes on the error path (no `try/finally` around the `STOP` broadcast).
- **Fix**: in `src/distributed/mpi_storage.py` the `STOP` broadcast moved into a `finally:` block, and the error is turned into
  `sys.exit("mpi download FAILED: ...")` (exit code 1). Commit: `<paste commit link after pushing>`.
- **Verification**:
  ```
  $ mpirun -n 5 python src/distributed/mpi_storage.py download <store> out.bin --dead 1,2
  mpi download FAILED: chunk 1 has no healthy replica          (returns immediately, rc=1)
  $ python tests/test_correctness.py     ->  ... [PASS] W=4: 2 adjacent nodes crashed -> loss detected (expected)  ... PASS
  ```
- **AI use**: we asked Claude to build the MPI engine and the correctness test. The hang appeared when we ran the test.
  Claude proposed hypothesis 3 after reading the code; we checked hypotheses 1 and 2 against the earlier passing runs and
  the timing, rejected them, and accepted the fix only after seeing the command above return rc=1 and the full test print PASS.

## Failure 2: `tests/test_system.py` times out waiting for 3 nodes while the system starts 4

- **Symptom**: `AssertionError: timeout` at `wait(lambda: get("/dashboard").json()["active_nodes"] == 3)`.
- **Hypotheses**: (1) a node failed to start, (2) the metadata server is slow, (3) the test is out of sync with `run.py`.
- **Tests**: `run.py` and `docker-compose.yml` both start `node-1..node-4`, so the test could never see exactly 3 active nodes; nothing was wrong with the nodes or the server.
- **Root cause**: the test was written for 3 nodes (and the README diagram showed 3) after the system grew to 4.
- **Fix**: test expects 4 active nodes, then 3 after `node-1` is killed; wait time raised to 60 s because failure detection (10 s) + repair loop (10 s) are slow.
- **Verification**: `python tests/test_system.py` prints `ALL TESTS PASSED`.
- **AI use**: Claude spotted the mismatch by running the test; we confirmed it by counting nodes in `run.py` and the compose file.
