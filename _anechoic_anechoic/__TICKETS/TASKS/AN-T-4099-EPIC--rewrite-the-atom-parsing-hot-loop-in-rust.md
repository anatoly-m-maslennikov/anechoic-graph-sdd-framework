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
  status: in_queue
  version: 1
  updated_at: '2026-11-28T09:57:46+00:00'
---

## Summary

Rewrite the Atom parsing hot loop in Rust

## Objective

Reduce the time ANECHOIC spends parsing Atoms during source capture.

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
