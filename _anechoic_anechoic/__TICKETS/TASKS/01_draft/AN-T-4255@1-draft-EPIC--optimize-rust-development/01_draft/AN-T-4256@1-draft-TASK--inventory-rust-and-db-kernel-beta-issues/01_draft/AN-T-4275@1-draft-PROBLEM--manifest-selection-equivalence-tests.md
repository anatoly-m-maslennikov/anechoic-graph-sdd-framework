---
atom_family: TKT
atom_id: AN-T-4275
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

Manifest selection equivalence tests

## Claim

### Prose Claim

Historical 19/20 manifest-equivalence result.

## Resolution criteria

Rust and the approved validator agree on the selected control root or refusal for the corpus, including name spelling and reserved roots. Record the approved scan-depth exception and verify the compiled Model.

Keep scan-depth exception explicit and verify compiled-selection parity.

## Evidence

Focused evidence available. A changed Manifest invalidates the Python capture delta. Compiled Model parity remains open. [Capture tests](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-controls-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P16 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4740](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4740-QA-POLICY--check-source-ownership-and-boundaries.md), [AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md).

**Owner** C30 capture owner with Model validator owner

## Current verification

Exact Darwin Rust and the attested compiled Model agreed on 19 of 20 identical fixtures at `e292617c`. Both accepted 62 nested lists. Rust refused 63 and 68 before staging under the retained settings-literal limit. Linux and workflow integration remain open. [Exact Darwin build and capture](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/issue-migration/c30-staging-and-compiled-pair-e29261.json)
