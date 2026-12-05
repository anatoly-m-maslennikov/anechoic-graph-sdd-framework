---
atom_family: TKT
atom_id: AN-T-4273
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

Publication fault and recovery matrix

## Claim

### Prose Claim

The Current capture controls cover explicit stale refusal versus unknown cleanup. N04 stays unknown.

## Resolution criteria

A failed delivery produces one explicit outcome and zero automatic retries or fallback. Replaying the same watcher ID cannot duplicate committed effects. Coverage loss and recovery are observable. The permitted single pre-commit restage remains inside the original invocation.

Owner-bound recovery and no replay through all actual failure and restart paths.

## Evidence

Focused evidence available. [Pinned focused checks](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/verified/receipt.json) cover publication-and-continuity. One native response and the adapter cancellation path passed, including lease release. C116 tests exercise Project checks and refusal to synthesize a terminal frame. This leaves restart behavior and the C117 transport open. [Scoped HTTP test](/Users/am/.bb/thread-storage/thr_5c2ngegjef/4190-stream-route-r01/http-test.stdout) · [Adapter and lease checks](/Users/am/.bb/thread-storage/thr_5c2ngegjef/4190-stream-route-r01/python-test.stdout) · [C116 source-level route checks](/Users/am/.bb/thread-storage/thr_5c2ngegjef/4190-stream-c116-r02/python-test.stdout) Actual Selected C117 delivered an ordered 4,096-row NDJSON response with exact nanosecond text and one terminal. A distinct cancellation was unknown, and the following artifact check failed. No Current arm ran. [Selected C117 partial receipt](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-3ea9-partial-audit-r01/receipt.json) Pinned Uvicorn h11 and Starlette stopped the stock producer on TCP disconnect in the advertised ASGI 2.3 scope. A separate 2.4 scope simulation attempted four sends after disconnect. Capture the actual server scope and receive event at each hop before attributing the C117 failure. [Pinned ASGI disconnect control](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-asgi-disconnect-r01/receipt.json) The live instrumented route advertised ASGI 2.3 on all four HTTP hops. The C45 lease count reached zero with the generation fenced as unknown, and the same native kernel logged a broken pipe. The untagged repeat-write warnings do not locate the first failing writer. [Packaged disconnect trace audit](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-disconnect-trace-audit-r01/receipt.json) A second trace observed C117 and C116 complete upstream close. The C112 close completion and matching kernel reap were absent. Its green harness verdict establishes fixture and container settlement only. [Upstream close and harness-verdict audit](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-disconnect-close-audit-r02/receipt.json) A same-image four-hop yield diagnostic recorded zero untagged socket-send warnings in one attempt. The owner still fenced the generation as unknown after the native connection reset. Prove owner-bound settlement and a separately initiated subsequent Run. [Four-hop scheduling diagnostic](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-disconnect-yield-audit-r03/receipt.json) On pinned dependencies, the private ingress probe separated send fairness from cleanup. Yielding limited writes to one chunk, and the owner snapshot also completed the mock transport close through a suspension. Packaged native settlement remains open. [Independent C117 close control](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-close-contract-r01/receipt.json) The sealed successor passed all 14 selected Python node IDs in a private replay. Verified matching image custody separately. Stub transport coverage leaves packaged query and lease settlement open. [Sealed source replay and image custody](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-86c6-static-r01/receipt.json) The sealed image's instrumented Selected diagnostic verified C112 close completion with no repeat socket-send warnings. The lease count reached zero, generation status remained unknown, and the observed reap named a different kernel. [Sealed image cancellation trace](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-86c6-packaged-cancel-r01/receipt.json) A separate ordinary Selected Run after cancellation passed with 4,096 ordered rows, exact timestamp precision and one done. The same-image Current arm returned a single workbench_unavailable error. The later success used a fresh container and does not verify same-owner recovery. [Matched C117 Selected and Current receipts](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-86c6-paired-r01/receipt.json) The exact C45 owner lacks a Current streaming router at 86c65c19. The checked method refuses the missing router before SQL and maps to the observed public error. A live Current stream with equivalent output remains open. [Exact Current owner routing check](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-current-route-cause-r01/receipt.json) The cf1c72a1 packaged trace matched native read rollback, C45 lease and connection reset on the same query PID. C45 still treated the invocation as unknown, and no separately initiated same-owner recovery was observed. [Packaged C115 rollback tied to the canceled query](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-cf1c-packaged-rollback-r01/receipt.json) An ordinary fresh-container Selected Run after the traced rollback returned all 4,096 rows on the exact cf1c72a1 image. Its complete response matched the earlier successful payload. This is independent service after the cancellation. [Fresh ordinary Selected Run after traced rollback](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/c117-cf1c-good-r01/receipt.json) Thirteen scoped transport checks passed on stream-only `0df526f9`, including intermediate frame and lease handling. The committed native test adds an assertion that stream output creates no retained result. The ordinary C117 route and history remain open. [Committed stream-only replay](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-only-0df526-r01/receipt.json) Five generation launch checks passed at the separately committed native stream pin. [Committed launch controls](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/stream-61b26d-r01/receipt.json)

[Analysis Report](/Users/am/.bb/thread-storage/thr_s7mk2nxt95/rust-inventory/full-coverage/analysis-report.md). Inventory reference P14 under [AN-T-4256](../../AN-T-4256@1-draft-TASK--inventory-rust-and-db-kernel-beta-issues.md).

## Policy and implementation ownership

[AN-S-5071](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5071-SWCS-POLICY--emit-structured-programmatic-diagnostics.md), [AN-S-5072](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/AN-S-5072-SWCS-POLICY--report-programmatic-operation-failures-explicitly.md), [AN-S-4736](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/01_TIER_1_ARCHITECTURE/AN-S-4736-QA-POLICY--test-functional-behavior-at-supported-package-entrypoints.md), [AN-S-5305](../../../../../../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC_C15/DB_KERNEL_beta_C115/01_draft/AN-S-5305@1-draft-SWE-POLICY--record-c115-reader-settlement-and-delivery-independently.md).

**Owner** C45 watcher and Selected startup owner
