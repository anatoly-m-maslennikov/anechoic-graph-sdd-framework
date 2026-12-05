---
atom_family: TKT
atom_id: AN-T-4274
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

Rust/Python carrier parser corpus

## Claim

### Prose Claim

Historical parser corpus.

## Resolution criteria

For the shared malformed and valid corpus, Rust agrees with Python and the byte contract on accept/refuse, typed Header, identity, and preserved framing. Rebuild old stages after a parser-semantics change.

No new C30 parser-corpus receipt in this review.

## Evidence

Focused evidence available. Four exact C30 parser tests passed on the integrated pin. They cover native metadata and body, alias and duplicate rejection, Python-key/tag expectations, and framing fuzzing. A new full Rust/Python corpus comparison was outside the run. [Exact C30 Darwin suite](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c30-2d47-darwin-r02/suite-receipt.json) The first C30 attempt hit the volume guard before tests. Its outcome remains separate from the freshly admitted Darwin suite. [C30 guarded build settlement](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c30-2d47-darwin-r01/settlement.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P15 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4740](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4740-QA-POLICY--check-source-ownership-and-boundaries.md), [AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md).

**Owner** C30 Rust Atom loader owner

## Current verification

The exact `e292617c` Darwin Rust loader matched Python on CRLF, malformed and duplicate Headers, Archive selection and an exact-path Body edit. The wider corpus and Linux remain open. [Exact Darwin build and capture](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/issue-migration/c30-staging-and-compiled-pair-e29261.json)
