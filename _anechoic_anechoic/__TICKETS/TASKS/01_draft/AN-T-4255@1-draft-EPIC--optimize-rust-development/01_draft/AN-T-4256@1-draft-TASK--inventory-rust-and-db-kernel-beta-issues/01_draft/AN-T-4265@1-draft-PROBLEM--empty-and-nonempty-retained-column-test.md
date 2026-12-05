---
atom_family: TKT
atom_id: AN-T-4265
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

Empty and nonempty retained column test

## Claim

### Prose Claim

Historical focused retained-column parity.

## Resolution criteria

Match Current on empty typed collections, zero-row headers, and retained Pages including a later nonempty page. Compare every `has_values` flag.

Preserve the equivalent output metadata contract on streamed output if the Draft is adopted.

## Evidence

Focused evidence available. Rust C115 and Python Current matched full columns, has_values, counts and ordered rows on local Run and Page, including zero rows and values first appearing on the later Page. On the native streaming successor, the compatible names, types and ordered rows matched. The stream schema has no whole-result has_values field. [Matched Result receipts](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/result-parity-r02/result.json) · [Native streaming and log result](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-result-parity-r01/receipt.json) Actual Selected C117 delivered an ordered 4,096-row NDJSON response with exact nanosecond text and one terminal. A distinct cancellation was unknown, and the following artifact check failed. No Current arm ran. [Selected C117 partial receipt](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-3ea9-partial-audit-r01/receipt.json) A separate ordinary Selected Run after cancellation passed with 4,096 ordered rows, exact timestamp precision and one done. The same-image Current arm returned a single workbench_unavailable error. The later success used a fresh container and does not verify same-owner recovery. [Matched C117 Selected and Current receipts](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-86c6-paired-r01/receipt.json) The exact C45 owner lacks a Current streaming router at 86c65c19. The checked method refuses the missing router before SQL and maps to the observed public error. A live Current stream with equivalent output remains open. [Exact Current owner routing check](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-current-route-cause-r01/receipt.json) With the same SQL and the pinned Python-DuckDB API, all 4,096 typed TIMESTAMP_NS values lost nanosecond digits at fetch. Separate engine witnesses preserved positive and pre-epoch values. Verify both boundaries on the actual Current streaming reader. [Matched Python-DuckDB nanosecond control](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/current-duckdb-precision-r01/receipt.json) The same SQL preserved all 4,096 nanosecond values through Python DuckDB's Arrow C stream interface, including separate pre-epoch and NULL controls. Verify the accepted types and ordinary delivery on the live Current route. [Matched Arrow C stream precision probe](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/current-arrow-cstream-r01/receipt.json) The default capsule export returned all 9,001 rows in one batch and refused both tested size keywords. Use the ordinary configured limits for the small Current route. [Pinned DuckDB Arrow batch boundary](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/current-arrow-batch-boundary-r01/receipt.json) A private DuckDB and experimental PyArrow control preserved logical MAP and LIST types, but raw MAP values use pairs and include non-string keys. The original C115 refusal must still be applied by the live Current serializer. [Exact Current Arrow and Selected MAP fixtures](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/current-arrow-map-parity-r01/receipt.json) With producer-side counters, all 9,001 calls had completed before the first 2,048-row batch reached the caller. Consumer chunk size cannot establish when the producer stops or how much memory it retains. [Producer execution before first Arrow batch](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/current-arrow-prefetch-audit-r01/receipt.json) The owner’s paired streaming-buffer experiment reduced producer calls at first batch from 104,448 to 8,192 for the tested query. It supplies no measured end-to-end peak. [Paired Current buffer diagnostics](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/current-arrow-buffer-audit-r01/receipt.json) Thirteen scoped transport checks passed on stream-only `0df526f9`, including intermediate frame and lease handling. The committed native test adds an assertion that stream output creates no retained result. The ordinary C117 route and history remain open. [Committed stream-only replay](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-only-0df526-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P06 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-4803](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4803-PUBLIC_API-POLICY--report-studio-http-status-by-request-outcome.md), [AN-S-5072](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5072-SWCS-POLICY--report-programmatic-operation-failures-explicitly.md), [AN-S-5304](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/DB_KERNEL_beta_C115/01_draft/AN-S-5304@1-draft-SWE-POLICY--preserve-c115-wire-values-and-terminal-outcomes.md).

**Owner** C115 Result owner

## Current verification

The ordinary Run and Page agreed on one row and typed columns at `e292617c`. Empty typed collections, zero-row headers and a later nonempty Page remain open. [Matched Selected and Current receipt](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/issue-migration/retained-route-e29261-paired.json)
