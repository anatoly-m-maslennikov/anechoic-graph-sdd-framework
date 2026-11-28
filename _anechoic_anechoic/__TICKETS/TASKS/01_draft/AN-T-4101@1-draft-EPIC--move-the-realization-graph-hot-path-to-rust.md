---
atom_family: TKT
atom_id: AN-T-4101
container:
  component: C61
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-11-28T18:31:08.770932+00:00'
---

## Summary

Move the Realization Graph hot path to Rust

## Objective

Reduce C61 Realization Graph build and refresh time. Start with source
capture. Reuse the Rust ingestion patterns verified under AN-T-4099.

## Work

1. Profile C61 inventory, reads, hashing, parsing, import resolution,
   graph assembly, and publication. Measure full builds and graph-only
   refreshes through the first complete Workbench query.
2. Select a Rust library for the measured bottleneck. Compare candidate
   output, runtime, memory, maintenance, license, and build costs on
   the same sources.
3. Move the measured work into Rust. Reuse a small bridge for Python
   callers and bound reads and batches. Write large fact batches directly
   from Rust to DuckDB staging. Keep scheduling, Project policy,
   Model admission, and generation publication in their current owners.
4. Compare graph rows and diagnostics against the current path. Cover
   source edits, renames, deletions, read errors, and a source change during
   a build. Keep the last complete Graph queryable if a build is stale
   or interrupted.

## Done when

Stable node and occurrence keys, locations, resolution status, diagnostics,
and source evidence match the current Graph contract AN-S-5171. Verify the
public SQL relations and generation behavior in a packaged Workbench.
Record the gains in time to query-ready, throughput, CPU, disk reads,
and RAM before deciding whether to adopt the Rust path.

Apply the Rust checks from AN-T-4099. These include a pinned toolchain
and lockfile, no unsafe crate code, the package layout and size checks,
and Linux and macOS tests.

## Starting evidence

- AN-T-4099 recorded C61 source capture at 21.97 s wall and 8.46 CPU
  seconds for 1,810 sources. Import resolution took 4.91 s wall and
  0.95 CPU seconds. The trial measured these steps before Component
  ownership, Graph admission, and publication.
- AN-T-2311 and AN-T-2312 contain prior Graph candidate research.
  AN-T-4102 contains the Atom ingestion benchmark method.
