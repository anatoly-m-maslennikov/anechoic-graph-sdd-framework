---
atom_family: TKT
atom_id: AN-T-4276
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

Darwin and Linux watcher convergence suite

## Claim

### Prose Claim

Historical cross-platform watcher controls plus N07's full-size scan loss.

## Resolution criteria

Directory moves, root replacement, symlinks, same-inode round trips, and queue overflow converge to a fresh scan. Each live registration is unique, with any out-of-tree scope explicit.

Capture the unexpected Darwin event kind and path if the failure recurs before assigning product or harness cause. Verify Linux convergence independently.

## Evidence

Focused evidence available. Darwin fresh-staging convergence, rename order and overflow handling passed. The isolated two-registration test failed because the second queue received an event before its own edit. The existing assertion did not capture event paths or kind. Linux convergence remains open. [Exact C30 Darwin suite](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c30-2d47-darwin-r02/suite-receipt.json) · [Darwin watcher-isolation failure](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c30-2d47-darwin-r02/native_registrations_are_isolated.log) Reverified the sealed historical Darwin overlay. It exercised native polling, rename, hard-link recovery and restart through C45 with C59 mocks. The overlay differs from the checkpoint, and the proof does not include Linux or sustained churn. [Archived Darwin watcher verification](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/watcher-seal-audit-r01/receipt.json) A test-only diagnostic replay passed and emitted no unexpected event. Its separate guard settled. The first failure is still unattributed. [Darwin watcher diagnostic](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c30-darwin-watch-diagnostic-r01/guard.log) The first C30 attempt hit the volume guard before tests. Its outcome remains separate from the freshly admitted Darwin suite. [C30 guarded build settlement](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c30-2d47-darwin-r01/settlement.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P17 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4740](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4740-QA-POLICY--check-source-ownership-and-boundaries.md), [AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md).

**Owner** C30 Rust watcher owner
