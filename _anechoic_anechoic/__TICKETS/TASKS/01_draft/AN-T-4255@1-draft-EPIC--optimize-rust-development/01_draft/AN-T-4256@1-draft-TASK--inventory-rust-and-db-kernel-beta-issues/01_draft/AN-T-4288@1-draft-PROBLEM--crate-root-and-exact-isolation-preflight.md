---
atom_family: TKT
atom_id: AN-T-4288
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

Crate-root and exact isolation preflight

## Claim

### Prose Claim

Focused N08 zero-skip isolation passed on integrated source.

## Resolution criteria

Resolve the exact crate manifest and Draft identities before execution. Run all named isolation tests without skips, validate fixture imports, and verify proposed IDs are unused before allocation.

Use exact fixture identity checks each run. Keep Project Ticket allocation separate.

## Evidence

Focused evidence available. [Pinned focused checks](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/verified/receipt.json) cover C115 source isolation. The exact sealed successor passed all three named source-isolation cases. Removing ripgrep skipped reverse scanning and failed the harness. Draft paths and the crate manifest were checked separately from Ticket allocation. [Exact successor crate isolation and skip refusal](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c115-cf1c-isolation-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference T02 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4740](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4740-QA-POLICY--check-source-ownership-and-boundaries.md), [AN-S-5049](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5049-SWCS-POLICY--require-zero-programmatic-import-violations.md), [AN-S-5303](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/DB_KERNEL_beta_C115/01_draft/AN-S-5303@1-draft-SWE-POLICY--admit-c115-operations-only-through-the-declared-owner-boundary.md).

**Owner** C115 fixture owner with Project Ticket owner
