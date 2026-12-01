# Step 25 — measured Spark benchmark

One vs three actual GH Archive hours, 197,569 vs 545,401 records. Identical
eight-column projection in uncompressed CSV, Snappy Parquet and month-partitioned
Snappy Parquet. No replication. All six record-multiset round trips and query
result comparisons pass.

| Evidence | Contents |
|---|---|
| [summary.csv](summary.csv) | Medians/ranges, input bytes, stages/tasks and shuffle bytes |
| [trials.csv](trials.csv) | All 36 measured queries and result checksums |
| [storage.csv](storage.csv) | Row counts, data-file sizes, file counts and single write timings |
| [run.json](run.json) | Source hashes, environment, protocol and artifact checksums |
| [attempts.json](attempts.json) | Earlier incomplete attempts excluded from evidence |

All physical plans and shuffled trial orders are preserved beside these tables.
Spark event logs and data layouts remain under the local ignored cache. Task
input bytes are not physical disk reads. The OS cache is not flushed. This is a
local[2] scaling experiment, not a cluster-throughput or cold-cache claim.

At the larger size, Parquet full scan median is 0.209 s vs CSV 0.354 s, with
72.4% smaller data files. Month partitioning is slower than unpartitioned Parquet
here. Interpret the full ranges and small-scale overhead before generalizing.
The report compares the same projection, not full raw JSON size against Parquet.

[Methods and results](../../../../docs/steps_25_28.md).
