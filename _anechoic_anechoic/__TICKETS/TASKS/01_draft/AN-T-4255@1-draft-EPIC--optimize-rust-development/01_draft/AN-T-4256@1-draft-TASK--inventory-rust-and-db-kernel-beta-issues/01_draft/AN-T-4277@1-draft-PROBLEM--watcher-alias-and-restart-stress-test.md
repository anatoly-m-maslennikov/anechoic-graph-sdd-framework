---
atom_family: TKT
atom_id: AN-T-4277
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

Watcher alias and restart stress test

## Claim

### Prose Claim

Historical alias and restart checks.

## Resolution criteria

Alias and split-batch events converge on both platforms. Invalid root replacement preserves the checkpoint, real deletion clears stale rows, and the journal stays within its bound during sustained churn.

Sustained journal and RSS evidence is still missing.

## Evidence

Focused evidence available. Darwin passed the ambiguous hard-link and oversized-batch reconciliation tests on the integrated pin. The separate archived fixture covered restart on an older overlay. Sustained churn and RSS remain open. [Exact C30 Darwin suite](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c30-2d47-darwin-r02/suite-receipt.json) Reverified the sealed historical Darwin overlay. It exercised native polling, rename, hard-link recovery and restart through C45 with C59 mocks. The overlay differs from the checkpoint, and the proof does not include Linux or sustained churn. [Archived Darwin watcher verification](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/watcher-seal-audit-r01/receipt.json) The first C30 attempt hit the volume guard before tests. Its outcome remains separate from the freshly admitted Darwin suite. [C30 guarded build settlement](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c30-2d47-darwin-r01/settlement.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P18 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4740](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4740-QA-POLICY--check-source-ownership-and-boundaries.md), [AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md).

**Owner** C30 Rust watcher owner
