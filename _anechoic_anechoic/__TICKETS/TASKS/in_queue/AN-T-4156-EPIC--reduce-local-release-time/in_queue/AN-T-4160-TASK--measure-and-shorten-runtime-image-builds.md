---
atom_family: TKT
atom_id: AN-T-4160
container:
  atom: AN-T-4156
priority: 2
context:
  template: task
  label: Task
state:
  status: "in_queue"
  version: 1
  updated_at: "2026-11-30T13:28:40.360332+00:00"
---
## Summary

Measure and shorten runtime image builds

## Work

Record context preparation, BuildKit cache hits, build and export time, and overlap with Dev E2E. Compare cold and warm builds on OrbStack. Measure deferring routine pre-build cache pruning while keeping a low-space guard. Cache stable dependency bytecode separately if compilation is a material cost.

## Acceptance

Report build-only and end-to-end release timings for comparable inputs. Preserve image identity verification, build and production tags, and the final obsolete image purge.

## Evidence

Run stage1-4130-main spent about 52s from Dev E2E completion to packaged smoke start, including package and image preparation. The receipt did not isolate BuildKit time.