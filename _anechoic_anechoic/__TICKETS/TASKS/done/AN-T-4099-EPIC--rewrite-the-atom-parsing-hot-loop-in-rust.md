---
atom_family: TKT
atom_id: AN-T-4099
container:
  component: C00
priority: 2
context:
  template: task
  label: Epic
state:
  status: done
  version: 1
  updated_at: '2026-11-28T18:31:08.770932+00:00'
---

## Summary

Rewrite the Atom parsing hot loop in Rust

## Objective

Reduce the time ANECHOIC spends parsing Atoms during source capture.

## Completion

The standalone Rust ingestion path is complete on this worktree at
`e5265a4fd6`. It includes batched DuckDB staging, restart from stored
file versions, native watcher updates, and regression checks.
Production Workbench admission remains a separate integration result.

Work Reports AN-T-4102, AN-T-4103, and AN-T-4104 preserve performance,
verification, and Lean extraction evidence. AN-T-4101 takes forward
the Realization Graph work. The PyO3 trial and candidate notes below
remain as historical evidence.

## Tasks

1. Profile Atom parsing in a full capture and a small incremental refresh. Identify the hot loop and record the Python baseline.
2. Find a Rust library for the measured parsing step. Test candidates against existing Atom fixtures. Compare behavior, speed, maintenance, license, and build cost.
3. Collect and apply checkable Rust standards to the parser crate. Run the
   checks below and record the results.
4. Rewrite the measured hot loop in Rust. Preserve the caller contract,
   parsed values, source locations, and diagnostics.
5. Compare parse time, capture time, and peak memory on the same Project
   snapshot. Adopt the Rust path if parity holds and the end-to-end gain
   justifies the build and release cost.

## Rust standards

- Pin the Rust toolchain and the dependency lockfile. Use `--locked` for
  builds and checks. Record the selected library's license and maintenance.
- Require `cargo fmt --check` and
  `cargo clippy --locked --all-targets -- -D warnings` to pass.
- Forbid unsafe code in the parser crate. Require
  `cargo test --locked --all-targets` to pass.
- Compare against the Python parser on valid and malformed Atoms. Include
  aliases, duplicate keys, depth and event ceilings, and UTF-8 and line ending
  handling. Check the result and diagnostics through source capture.

[Formatting](https://doc.rust-lang.org/cargo/commands/cargo-fmt.html),
[Clippy](https://doc.rust-lang.org/clippy/usage.html),
[Cargo tests](https://doc.rust-lang.org/cargo/commands/cargo-test.html),
[Rust lint levels](https://doc.rust-lang.org/reference/attributes/diagnostics.html).

## Atom parser trial results

The full native capture parsed 55,279 carriers and admitted 55,264 Atoms.
The incremental capture added one Atom. Both runs used Project snapshot
`12310ed4d8` on macOS ARM64, CPython 3.14.7, and PyYAML with LibYAML
0.2.5. The Rust extension used Rust 1.100.1 and PyO3 0.30.1.

| Measure | Python | Rust trial |
| --- | ---: | ---: |
| Full capture | 208.82 s | 223.59 s |
| Full carrier parsing CPU | 11.30 s | 10.35 s |
| Full YAML limit checks CPU | 4.39 s | 1.65 s |
| One-Atom incremental capture | 4.57 s | 6.65 s |
| Peak process memory | 691.94 MiB | 713.23 MiB |

The prototype moved the YAML event loop for alias rejection and parser
ceilings to Rust. PyYAML still constructs metadata and reports errors when
the Rust loop declines an input. Both capture pairs returned the same
rows, containment, source hashes, and diagnostics. The 15 existing source
errors matched.

Library comparison on 56,606 frontmatter samples and edge cases:

- `saphyr-parser` 0.4.0 changed the undefined-alias result. This library
  uses the MIT or Apache-2.0 license and has recent releases.
- `yaml-rust2` 0.13.2 also accepted a NUL byte that PyYAML rejected.
  Its project states that it receives basic maintenance. It uses the
  MIT or Apache-2.0 license.
- `libyaml` 0.2.0 matched all guard results in the comparison. It uses the
  MIT license. Its Rust dependency `unsafe-libyaml` is archived. This
  library served as the prototype's parser.

[saphyr-parser](https://docs.rs/crate/saphyr-parser/0.4.0),
[yaml-rust2](https://docs.rs/crate/yaml-rust2/0.13.2),
[libyaml](https://docs.rs/crate/libyaml/0.2.0),
[unsafe-libyaml](https://github.com/dtolnay/unsafe-libyaml).

Rust formatting, Clippy, both Rust tests, and the locked release build
passed. The prototype passed 38 existing Python tests and matched the
Python parser on 10,024 additional carrier cases, including exact depth
and event limits.

**Decision. Keep the current parser.** The Rust loop reduced parser CPU.
The full and incremental captures took longer and peak process memory
increased in the paired run. Keeping the current parser avoids the
native build and the archived dependency.

## Other Rust bridge candidates

Use a small PyO3 interface to pass batches between Python and Rust.
Rust does the measured heavy work. Python keeps scheduling, Project
policy, and admission. Measure the bridge cost as part of each trial.

### Source Watcher

- Use [Notify](https://docs.rs/notify/latest/notify/) for native events.
  Rust also traverses the selected roots, takes snapshots, compares
  paths and file identity, matches moves, and batches changes.
- Return ordered changes, completed scans, and coverage failures. Keep
  the clean traversal and dispatch checks used by C68. Notify's default
  poll compares size and mtime. ANECHOIC also checks mode, inode, and
  nanosecond ctime, and detects changes during traversal.
- The current foreground watcher completed three clean fences in
  0.70–1.28 s each. Each used 0.28–0.30 CPU seconds. Compare this path
  with the prototype, including idle CPU, memory, change-to-admission
  latency, managed writes, rename, deletion, and coverage recovery on
  supported hosts and container mounts.

### Realization Graph

- Start with C61 source capture. On 1,810 sources it took 21.97 s wall
  and 8.46 s CPU. Import resolution took 4.91 s wall and 0.95 s CPU.
  These measurements cover C61 source capture and resolution without
  Component ownership, graph admission, or publication.
- Profile inventory, reads, hashing, and parsing within source capture.
  Move the measured work into Rust and hand back source facts in batches.
  For any later graph assembly work, preserve stable keys, locations,
  diagnostics, and input evidence.
- Keep generation checks, retries, policy, and DuckDB admission in Python.
  Compare complete graph rows and diagnostic witnesses on full builds
  and graph-only refreshes. Change source during a build and verify that
  a stale result cannot replace the last complete Graph.
