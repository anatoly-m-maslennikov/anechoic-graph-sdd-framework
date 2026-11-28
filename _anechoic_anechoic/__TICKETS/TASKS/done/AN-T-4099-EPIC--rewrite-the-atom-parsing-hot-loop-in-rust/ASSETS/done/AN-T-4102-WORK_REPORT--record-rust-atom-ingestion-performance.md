---
atom_family: TKT
atom_id: AN-T-4102
container:
  atom: AN-T-4099
priority: 2
context:
  template: work_report
state:
  status: done
  version: 1
  updated_at: '2026-11-28T18:31:08.770932+00:00'
---

## Summary

Record Rust Atom ingestion performance

## Details

These historical comparisons use Project snapshot `706211c8f0` on macOS
ARM64 with DuckDB 2.0.0. They precede the final Astra review fixes.
Cold means a fresh database. Repeat the comparison to measure the
final build or to control file-cache state.

Python readiness used the public Workbench query `SELECT count(*) FROM
atoms` at the predeclared admitted count. Rust readiness used SQL against
`parsed_files` and `failed_files`, with a source hash witness. The rows/s
column reports the count delivered by each query divided by its elapsed time.

Python admitted 5,638 Atoms without Archive and 55,263 with Archive.
Rust staged 5,635 and 55,267 carriers. The endpoint and inventory
differences make the ratios useful for locating cost. A production
speedup needs a common Workbench endpoint and equal admission.

The resource cells show Python / Rust. CPU uses core-seconds and
100% means one logical core. Disk reads are kernel-attributed bytes
and can be zero for cached input. Each cold row has one trial for each
implementation. Each resume row uses one Python trial and the median
of three Rust trials. The matching startup receipts lack sampled CPU
peaks.

Rust latency cells show median and range over eight trials. Python
Archive-off latency has one trial per operation. A Python full-scope
latency series was unavailable.

### SQL-ready times

| Archive | Run | Python s | Rust s | Ratio | Python rows/s | Rust rows/s |
| --- | --- | --- | --- | --- | --- | --- |
| Without Archive | Cold | 31.30 | 2.30 | 13.6× | 180 | 2,450 |
| Without Archive | Incremental, unchanged | 31.27 | 0.34 | 91.3× | 180 | 16,445 |
| Without Archive | Incremental, 1 edit | 33.14 | 0.36 | 92.8× | 170 | 15,777 |
| Full | Cold | 87.42 | 11.43 | 7.7× | 632 | 4,837 |
| Full | Incremental, unchanged | 27.87 | 0.93 | 29.9× | 1,983 | 59,350 |
| Full | Incremental, 1 edit | 27.19 | 0.87 | 31.2× | 2,033 | 63,502 |

### Startup resources

| Archive | Run | Peak RSS MiB | Median RSS MiB | Mean RSS MiB | Mean CPU % | CPU core-s | Disk read MiB |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Without Archive | Cold | 830.8 / 198.6 | 533.9 / 54.1 | 561.0 / 59.3 | 153.9 / 47.7 | 48.16 / 1.10 | 180.2 / 51.3 |
| Without Archive | Incremental, unchanged | 798.0 / 41.2 | 582.7 / 41.1 | 538.4 / 25.9 | 151.5 / 94.3 | 47.38 / 0.32 | 148.3 / 0.0 |
| Without Archive | Incremental, 1 edit | 833.5 / 41.8 | 546.6 / 41.8 | 517.0 / 27.6 | 146.5 / 95.2 | 48.53 / 0.34 | 65.4 / 0.0 |
| Full | Cold | 1169.4 / 574.4 | 741.9 / 275.1 | 737.8 / 270.9 | 181.6 / 50.8 | 158.76 / 5.81 | 349.6 / 322.5 |
| Full | Incremental, unchanged | 850.0 / 71.4 | 609.0 / 71.0 | 592.2 / 61.9 | 149.8 / 97.3 | 41.75 / 0.90 | 389.4 / 0.0 |
| Full | Incremental, 1 edit | 942.8 / 72.9 | 666.9 / 72.4 | 633.3 / 62.0 | 152.9 / 97.4 | 41.57 / 0.84 | 374.3 / 0.0 |

### File-operation latency

| Operation | Python Archive off ms | Rust Archive off ms | Ratio | Rust full ms |
| --- | --- | --- | --- | --- |
| Added | 1,331 | 22 [11–124] | 59.6× | 15 [5–25] |
| Updated | 2,097 | 23 [17–150] | 91.4× | 18 [9–23] |
| Renamed | 1,332 | 28 [8–269] | 47.2× | 21 [11–24] |
| Moved | 2,696 | 22 [9–954] | 123.2× | 20 [10–56] |
| Removed | 45,318 | 29 [13–251] | 1,576.2× | 20 [12–26] |

### Repeat the benchmark

Pin the Project snapshot and binary, prepare separate databases, and
alternate the implementations. Use at least three paired runs. Record
the collector, DuckDB version, file-cache state, and sample interval.
Measure cold, unchanged resume, and one edit in both Archive modes.

For a Workbench comparison, poll `SELECT count(*) FROM atoms` every
250 ms until the expected generation and count are queryable. With
Archive enabled, verify foreground readiness before final readiness.
Use a separate content witness for the edited Atom.

Sample the process tree every 100 ms and at readiness. Record peak,
time-weighted median, and time-weighted mean RSS, total and sampled CPU,
and disk reads. Attribute counters from exited workers once. Mark
unavailable or invalid samples explicitly.

For watcher latency, verify the resulting rows for add, update, rename,
move, and remove. For malformed input, break the frontmatter delimiters
and verify the failed row and the unaffected published count.

### Full-restage cost

A separate macOS trial at `862c328d95` restaged 1,000 changed carriers
in a median of 1.2099 s. Fresh staging took 0.1763 s and unchanged resume
took 0.1047 s. Three runs supported each median. Per-path DuckDB deletes
remain a candidate for batching. Preserve rollback across both tables
when changing the delete order.
