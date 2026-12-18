# Data

This project (a distributed file store) has **no external dataset**: its input is any file.

| Item | Details |
|------|---------|
| Source | Generated locally with a fixed seed (`random.Random(42)`), so every run uses identical bytes |
| Size | `data/sample/` is under 5 MB (committed). Larger files are generated on demand |
| Licence | Not applicable: synthetic random bytes, no third-party data |

- `bash data/download.sh [MB]` generates `data/generated/seed42_<MB>MB.bin` (default 64 MB). It is git-ignored; never commit it.
- `data/sample/` is a tiny sample so the demo runs offline.
