# Data

The system stores arbitrary files, so there is **no external dataset**. Inputs are produced by a
seeded generator (`generate.py`): same seed, same bytes, on every machine.

| What | Where | Size | In Git? |
|---|---|---|---|
| Demo sample (2 MB text-like + 1.5 MB random) | `data/sample/` | 3.5 MB | yes (< 5 MB, runs offline) |
| Benchmark input (text-like, seed 42) | `data/bench_input.bin` | 64 MB (default) | no, created by `bash data/download.sh` |

* Change the benchmark size: `BENCH_MB=256 bash data/download.sh`
* "text" = compressible data (realistic compression work); "random" = incompressible data.
* Licence: generated data, no third-party licence.
