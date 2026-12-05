---
atom_family: TKT
atom_id: AN-T-4305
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

Immutable same-image observer before installation claims

## Claim

### Prose Claim

Ordinary exact private image had a scoped observer.

## Resolution criteria

Record the exact image identity for the separate observer run and subsequent decision. If the image changes, invalidate that receipt. Admit parallel build work only when host capacity covers both arms.

C63 install and supported capacity under the actual delivery policy remain open.

## Evidence

Focused evidence available. Both observed runtime containers used the exact built workload image. The independently recorded observer sidecars shared a separate image digest. The receipt verifier rejected a changed workload image, and C81 unit checks refused mutable images and mismatched labels. [Immutable paired evidence](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/paired-checkpoint-audit-r01/receipt.json) · [C81 identity tests](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c81-evidence-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference T19 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4735](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4735-QA-POLICY--analyze-the-full-checkout-before-release.md), [AN-S-4737](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4737-QA-POLICY--verify-the-packaged-candidate-with-end-to-end-tests-and-a-canary.md), [AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md).

**Owner** C63 Delivery owner
