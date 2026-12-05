---
atom_family: TKT
atom_id: AN-T-4285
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

Query-log retention and completion contract tests

## Claim

### Prose Claim

AN-T-4243 remains open. Query-only cleanup changed the writer boundary; a new Rust-owned log was directed.

## Resolution criteria

Under the accepted 48-hour rule, verify physical expiry and the admitted visibility of named and SQL reads. With a saturated log queue, prove Run completion meets the contract and record the log-delivery outcome separately.

Prove DuckDB-owned lazy persistence and terminal independence at the admitted C117 route, including saturation and sink failure. Prove the accepted expiry rule, admitted visibility and separate saved-definition lifetime.

## Evidence

Focused evidence available. The log unit deleted expired history on the next append. A saved SQL definition survived reopening, and the schema had no output-row field. The test advances stored timestamps. It leaves idle expiry, admitted visibility and completion under backpressure open. The owner verified two-process serialization and a native scoped HTTP response. On the committed pin, source still writes the history record synchronously before emitting the terminal frame. This leaves the non-delaying completion criterion open. [Rust query-log test](/Users/am/.bb/thread-storage/thr_5c2ngegjef/4190-stream-native-r04/log-test.stdout) · [Native lock serialization test](/Users/am/.bb/thread-storage/thr_5c2ngegjef/4190-log-serialized-r01/lock-test.stdout) · [Owner native stream test](/Users/am/.bb/thread-storage/thr_5c2ngegjef/4190-stream-log-route-r01/http-test.stdout) · [Committed terminal and log source](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-61b26d-r01/terminal-log-source.txt) Thirteen scoped transport checks passed on stream-only `0df526f9`, including intermediate frame and lease handling. The committed native test adds an assertion that stream output creates no retained result. The ordinary C117 route and history remain open. [Committed stream-only replay](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-only-0df526-r01/receipt.json) Five generation launch checks passed at the separately committed native stream pin. [Committed launch controls](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-61b26d-r01/receipt.json) The privately built exact-pin server sent the row, then withheld the terminal for the whole 1.007 s observation with the log lock held. The same invocation sent one done after release. This is direct evidence of delayed completion at C115. The operator then superseded request-handler history with a DuckDB-owned lazy history requirement. Intermediate lock refusal is outside that design. A separate seven-invocation native check verified six success history records and one failure record, with no returned-row column in the log. [Native log contention failure](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/standalone-61b26d-r01/native-probe.json) · [Calibrated terminal probe](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/log-contention-control-r01/receipt.json) · [Native streaming and log result](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-result-parity-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P26 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-5071](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5071-SWCS-POLICY--emit-structured-programmatic-diagnostics.md), [AN-S-5072](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5072-SWCS-POLICY--report-programmatic-operation-failures-explicitly.md), [AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-5305](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/DB_KERNEL_beta_C115/01_draft/AN-S-5305@1-draft-SWE-POLICY--record-c115-reader-settlement-and-delivery-independently.md).

**Owner** C115 query-log owner with Workbench spec owner

## Current verification

The Operator accepts shared DuckDB log visibility and buffering delay. The `e292617c` C117 restart preserved saved SQL and an older engine history record. One list removed a backdated wholly expired CSV. The public route returned three history entries for one saved Run, which conflicts with AN-S-2242. Check suppression, sink failure and handler-only delay remain open. [Restart and expiry](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/issue-migration/querylog-c117-e29261-controlled-expiry.json) · [Run cardinality](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/issue-migration/e29261-public-querylog-cardinality.json)

The focused C30 create, append and deletion controls are selected by the existing workflow. Verify that live C117 history changes trigger no source reconciliation. [Watcher scope](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/issue-migration/c30-watcher-892742-workflow.json)

Active Workbench history requirements remain in [AN-S-2242](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/IWE_CONSOLE_C43/_DES/AN-S-2242-DES--record-workbench-query-log.md) and [AN-S-1356](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/IWE_CONSOLE_C43/_SWD/AN-S-1356-SWD--write-workbench-query-history-in-hourly-batches.md).
