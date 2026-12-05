---
atom_family: TKT
atom_id: AN-T-4266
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

MAP and LIST wire parity test

## Claim

### Prose Claim

Historical focused MAP and LIST parity.

## Resolution criteria

Match Current's typed and untyped empty MAP and list on Run and Page, including metadata and ordered rows. Refuse an unsupported non-string key explicitly.

Keep the wire parity case on the currently supported delivery surface.

## Evidence

Focused evidence available. Both local paths matched typed and untyped empty MAP and LIST output and rejected a non-string key. The native streaming successor matched the same rows and emitted one query_error for the unsupported key. It then served a separate valid read. [Matched Result receipts](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/result-parity-r02/result.json) · [Native streaming and log result](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-result-parity-r01/receipt.json) The sealed successor passed all 14 selected Python node IDs in a private replay. Verified matching image custody separately. Stub transport coverage leaves packaged query and lease settlement open. [Sealed source replay and image custody](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-86c6-static-r01/receipt.json) A private DuckDB and experimental PyArrow control preserved logical MAP and LIST types, but raw MAP values use pairs and include non-string keys. The original C115 refusal must still be applied by the live Current serializer. [Exact Current Arrow and Selected MAP fixtures](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/current-arrow-map-parity-r01/receipt.json) Thirteen scoped transport checks passed on stream-only `0df526f9`, including intermediate frame and lease handling. The committed native test adds an assertion that stream output creates no retained result. The ordinary C117 route and history remain open. [Committed stream-only replay](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-only-0df526-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P07 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4803](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4803-PUBLIC_API-POLICY--report-studio-http-status-by-request-outcome.md), [AN-S-5072](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5072-SWCS-POLICY--report-programmatic-operation-failures-explicitly.md), [AN-S-5304](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/DB_KERNEL_beta_C115/01_draft/AN-S-5304@1-draft-SWE-POLICY--preserve-c115-wire-values-and-terminal-outcomes.md).

**Owner** C115 Result serializer owner
