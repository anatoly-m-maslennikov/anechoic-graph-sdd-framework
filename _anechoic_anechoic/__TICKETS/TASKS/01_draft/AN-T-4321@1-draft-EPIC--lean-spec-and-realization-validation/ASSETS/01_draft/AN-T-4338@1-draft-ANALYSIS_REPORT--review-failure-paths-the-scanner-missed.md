---
atom_family: TKT
atom_id: AN-T-4338
container:
  atom: AN-T-4321
priority: 2
context:
  template: analysis_report
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T12:54:30.653067+00:00'
---

## Summary

Review failure paths the scanner missed

## Scope

An independent AST search found 434 exception handlers with a selected control-flow pattern and no scanner finding within the handler. Terra reviewed a fixed hash sample of six per pattern. The patterns were repeated calls, default assignments, loop continuation, and return paths. The 24 sampled handlers do not establish repository-wide recall.

## Results

Of 24 cases, 3 confirmed, 16 expected or surfaced, 5 unresolved. A separate follow-up confirmed two more unflagged replay handlers in generation. Fault injections confirmed two calls in each replay branch. A release interruption test returned status 130 without reporting the injected effect. A compile-only syntax error returned no import-order findings.

## Confirmed

- Case 2. Implicit retry. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_runtime/native_query_projection.py:439`
  Lines 432–439 catch NativeManifestChanged; lines 442–466 resolve the project again and call capture_project again, returning its success without reporting the first failed invocation. Caller lines 474–479 publishes the replacement capture. No scanner finding within 35 lines.
- Case 7. Interrupted release unknown effects. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RELEASE_C27__shared.py:171`
  Lines 161–176 catch KeyboardInterrupt across _invoke and return only failed/invocation/error_type, with no partial or unknown effects. _invoke lines 48–84 routes to image launch and release operations, which may already have effects when interrupted. No finding near the handler.
- Case 13. Silent partial analysis. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/analysis/python_import_order.py:60`
  python_import_order.py:56-61 skips parse/compile failures; 196-222 returns normal results. SOURCE_CAPTURE/source_parser.py:60 uses ast.parse only, so compile-only errors such as top-level return are not reported there. Scanner finding line 35 is a different handler. Test at test_python_import_order.py:128-141 exercises such a case but checks only absence of confirmed findings.

## Expected or surfaced

- Case 1. Explicit failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/PROJECT_SUPPORT/PROJECT_SELECTION/project_selection_boundary.py:211`
  Lines 211–214 chain the original exception into ProjectSelectionError; no second boundary operation occurs.
- Case 3. Explicit validation failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_FORMAL_MODEL_ENGINE/_native_model_lint_paths.py:62`
  Lines 59–63 convert invalid address parsing to the error callback; no retry occurs.
- Case 4. Process shutdown escalation. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/runtime_contracts/json_line_client.py:124`
  Lines 117–126 wait, terminate, then kill and reap the same process; the repeated wait is shutdown cleanup, not a repeat of the failed service operation. The line 135 empty_handler finding covers a different socket shutdown.
- Case 5. Process shutdown escalation. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/sessions/project_tool_session.py:306`
  Lines 290–316 close the session and escalate from wait to terminate and kill, then reap; this is lifecycle cleanup, not a retry of an operation. Finding at line 282 addresses different cancellation handling.
- Case 6. Explicit failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/sources/capture/indexed_lifecycle_capture.py:284`
  Lines 273–285 translate OSError into chained ValueError; open/fstat revalidation is not repeated in the handler.
- Case 8. Explicit unresolved outcome. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARCHITECTURE_ANALYSIS_C73/IMPLEMENTATION_VERIFICATION_C74/carrier_compare.py:100`
  Invalid JSON becomes None at lines 98–101; lines 102–111 return status unresolved with comparison failure evidence. Finding at 131 is a separate handler.
- Case 9. Parser alternative. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_FORMAL_MODEL_ENGINE/claim_lint/lint_python_model_claim_validation.py:120`
  Lines 116–124 treat failed simple-address lookup as no bound target and return None; validate_reference lines 137–146 then invokes the full reference resolver, whose parser returns false or raises. This is a parsing alternative, not an operation retry.
- Case 10. Parser alternative. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_FORMAL_MODEL_ENGINE/claim_lint/lint_python_model_claim_validation.py:109`
  Lines 105–113 use failed canonical-address parsing only to reject an exact-match path; lines 114–124 and validate_reference lines 137–146 continue full reference validation. Finding at line 76 addresses a separate handler.
- Case 12. Explicit protocol error. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_MODEL_VALIDATION/access/code_access_runtime__pub.py:73`
  Lines 57–81 convert caught request/identity failures into an error response emitted to the caller. No second call occurs.
- Case 16. Explicit ingestion issue. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/sources/snapshots/native_generation_snapshot.py:245`
  native_generation_snapshot.py:245-256 reraises manifest failure or appends path, invalid_value, error, exact ref. snapshot():298-327 includes ingestion_issues. No nearby scanner finding required.
- Case 19. Error with recorded effects. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/updates/tickets/directory_effect.py:300`
  directory_effect.py:291-308 returns explicit stale_state/backend_failure after verification fails; _copy_tree:174-205 accumulates known or unknown effects, including created files and directories. No nearby scanner finding.
- Case 20. Explicit error. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/process/backend_process.py:223`
  backend_process.py:212-224 translates QueryExecutionError to query_error response. Neighbor scanner findings at 182 and 187 are distinct paths.
- Case 21. Explicit error. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/lifecycle/documents/atom_document.py:260`
  atom_document.py:232-261 returns _document_unavailable; 276-279 maps to workbench_unavailable HTTP 503. Read-only document path and no nearby scanner finding.
- Case 22. Explicit failure outcome. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/snapshot_release.py:320`
  snapshot_release.py:307-332 handles constructor validation errors with outcome failed, failed step, error and effects []; execution otherwise proceeds at 333. No nearby scanner finding.
- Case 23. Explicit unavailable outcome. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_MIXER_beta_C91/CORE/admission.py:141`
  admission.py:113-142 maps failed read-only readiness checks to state unavailable; no success or retry is claimed. No nearby scanner finding.
- Case 24. Expected absence and explicit failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_MIXER_beta_C91/CORE/admission.py:39`
  admission.py:36-56 accepts absent gate only when manifest stat matches expected binding; failed stat reports project_manifest_invalid; mismatch falls through to reloading at 73. Scanner finding at 58 covers a separate OSError/UnicodeError gate-read branch.

## Unresolved

- Case 11. Abort effect reporting. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/generation_flow.py:143`
  WorkerAborted produces explicit aborted outcome at lines 141–148 and is recorded by _finish_generation lines 162–183. Whether partial generation effects require additional reporting depends on WorkerAborted sources and generation persistence; not established by this handler. Separate recovery catches at lines 205–222 retry generation but are outside the sampled handler and need separate scanner coverage assessment.
- Case 14. Silent skipped namespace candidate. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/projection/_subject_projection_contexts.py:113`
  _subject_projection_contexts.py:109-114 suppresses normalization ValueError and subject_projection_data.py:216 returns namespaces; tree/contracts diagnostics may independently cover invalid carriers, but coverage for this exact error was not established. No nearby scanner finding.
- Case 15. Silent skipped claim metadata. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/contract_graph_relations.py:29`
  contract_graph_relations.py:21-30 skips a malformed Python claim block. _contract_graph_candidates.py:82-105 separately calls extract_claim_constraints and records diagnostics; whether it catches every same ValueError was not established. No nearby scanner finding.
- Case 17. Silent skipped namespace expression. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/projection/_subject_projection_contexts.py:124`
  _subject_projection_contexts.py:120-125 suppresses subject notation errors and subject_projection_data.py:216 returns namespaces; upstream tree diagnostics may cover the same malformed expression, but not established. No nearby scanner finding.
- Case 18. Concurrent disappearance. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_graph/projection_rows/journal_table.py:87`
  journal_table.py:79-91 ignores invalid UUID names, which are outside the matching record set, and skips files disappearing between listdir and stat. sync_journal:178-186 processes remaining records; whether deletion must be reported depends on concurrent inbox contract. No nearby scanner finding.

## Follow-up outside the sample

- Case F1. Generation replay after rejected basis. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/generation_flow.py:205`
  The handler calls _attempt_generation again for the same target after GenerationBaseChanged or CompilerColumnsChanged. An injected GenerationBaseChanged produced two calls and returned success. The main scan lists neither the handler nor the second call.
- Case F2. Generation replay after rejected delta. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/generation_flow.py:213`
  The handler removes checkpoint fields from the witness and calls _attempt_generation again for the same target. An injected DeltaRequiresReconciliation produced two calls and returned success. The main scan lists neither the handler nor the second call.
