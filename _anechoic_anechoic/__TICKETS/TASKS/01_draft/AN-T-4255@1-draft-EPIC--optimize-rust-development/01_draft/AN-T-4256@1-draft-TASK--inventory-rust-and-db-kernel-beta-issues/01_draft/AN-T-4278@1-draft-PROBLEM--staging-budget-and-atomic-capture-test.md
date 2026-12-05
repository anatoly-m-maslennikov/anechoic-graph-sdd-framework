---
atom_family: TKT
atom_id: AN-T-4278
container:
  atom: AN-T-4256
priority: 2
context:
  template: problem
state:
  status: draft
  version: 1
  updated_at: '2026-12-04T18:03:56.567933+00:00'
---
## Summary

Staging budget and atomic capture test

## Claim

### Prose Claim

Historical staging budget and atomicity checks.

## Resolution criteria

Admit a valid near-limit entry and keep metadata-only diagnostics for over-limit input. Invalid ancestors and mid-capture moves cannot corrupt unrelated rows or commit stale paths.

Confirm the current Rust producer with the original near-limit and move fixtures.

## Evidence

Focused evidence available. The integrated staging table test passed, as did metadata-only staging at the compiled 256-byte batch value. The non-UTF-8 control is Linux-only and was not collected. [Exact C30 Darwin suite](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c30-2d47-darwin-r02/suite-receipt.json) The first C30 attempt hit the volume guard before tests. Its outcome remains separate from the freshly admitted Darwin suite. [C30 guarded build settlement](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c30-2d47-darwin-r01/settlement.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P19 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4740](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4740-QA-POLICY--check-source-ownership-and-boundaries.md), [AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md).

**Owner** C30 Rust staging owner

## Current verification

Exact Darwin staging admitted a carrier with 18 bytes of headroom and kept a metadata-only diagnostic for the over-limit input. The forced Archive write rolled back. An observed move refused with zero rows committed. A separate resume staged 13 current paths. Linux non-UTF-8 remains open. [Boundary and rollback](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/issue-migration/c30-staging-boundary-e29261.json) · [Move replay](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/issue-migration/c30-mid-capture-move-e29261.json)
