---
atom_family: TKT
atom_id: AN-T-4287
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

Pinned crate-local check and lint sequence

## Claim

### Prose Claim

Native owner reports pinned fmt and clean all-target check. The fresh review ran Python only.

## Resolution criteria

Verify formatter, compiler and all-target Clippy on the candidate lockfile. The relevant build and linked test suites pass. A known compile and lint defect produces the expected nonzero result.

Strict Clippy and all named diagnostic/linked-test controls on the same candidate.

## Evidence

Focused evidence available. Pinned Rust 1.100.1 rustfmt passed the C115 crate entry and its modules. A deliberately malformed layout returned exit 1. This is formatter evidence only. [Pinned rustfmt](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/rustfmt-r01/command.txt) · [Formatter refusal](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/rustfmt-r01/negative.stdout) The same verified formatter checked both sealed stream successors with an identical lockfile and passed. Exact-pin Clippy and linked negative controls remain open. [Exact successor Rust formatter checks](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c115-cf1c-rustfmt-r01/receipt.json) The exact entry predicate compiled. The same compiler refused a private type-mismatch variant with E0308. Its verified toolchain lacks Clippy. [Exact source extract and compiler refusal](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c115-compiler-negative-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference T01 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4739](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4739-QA-POLICY--check-engine-source-quality.md), [AN-S-4735](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4735-QA-POLICY--analyze-the-full-checkout-before-release.md), [AN-S-5306](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/DB_KERNEL_beta_C115/01_draft/AN-S-5306@1-draft-SWE-POLICY--verify-c115-rust-source-with-pinned-tools-and-exact-checks.md).

**Owner** C115 Rust crate owner
