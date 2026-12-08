---
atom_family: TKT
atom_id: AN-T-4332
container:
  atom: AN-T-4321
priority: 2
context:
  template: analysis_report
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T12:24:31.433054+00:00'
---

## Summary

Review hidden failure candidates batch 2

## Scope

Terra 6.1 reviewed this share of the stratified 50-case sample.

Confirmed 3. Expected or surfaced 21. Unverified 1.

## Cases

### Case 2 · confirmed

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION/graph_inputs.py:313` · `fallback_after_exception`

Signature capture catches source and subprocess failures and returns None; refresh_inputs propagates None and native_refresh.py:291-293 abandons reuse, silently substituting a non-reuse path. Distinguish expected cache misses from actual caught failures.

### Case 4 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/PROJECT_SUPPORT/RUNTIME_SUPPORT/operation_error_boundary.py:113` · `fallback_after_exception`

Diagnostic sink failure becomes an explicit diagnostic-emission-failed string, rather than success.

### Case 6 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_FORMAL_MODEL_ENGINE/claim_lint/lint_python_model_claim_validation.py:76` · `fallback_after_exception`

Canonical-address ValueError is used as a boolean predicate for whether a binding is qualified.

### Case 8 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current/current_subject_narrowing_resolve.py:69` · `fallback_after_exception`

Subject notation parse error means the target fails a validity predicate.

### Case 10 · expected or surfaced

`LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/gate_suite.py:222` · `fallback_after_exception`

Reports error to stderr and report object and returns nonzero exit status.

### Case 12 · confirmed

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh/refresh_carriers.py:212` · `fallback_after_exception`

OSError and unrepresentable delta both become None; native_refresh.py:59-66 maps this to incompatible or None, abandoning incremental capture without surfacing the actual I/O failure.

### Case 14 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/project/backend/project_mcp_backend.py:329` · `fallback_after_exception`

Boolean initialization health probe returns false on exception; failure is conveyed as probe failure.

### Case 16 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/VALIDATE_ATOMS/validate_atoms_workers/graph_rule_body.py:200` · `fallback_after_exception`

Records GRAPH_RULE_BODY failure through check.fail before returning false.

### Case 18 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/drafts/native_draft_guards.py:134` · `fallback_after_exception`

Invalid model claim is a false result of a validation predicate.

### Case 20 · expected or surfaced

`LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_BUILD_IMAGE_C81/release_package_files.py:191` · `fallback_after_exception`

Directory rmdir is cleanup after clearing owned entries, which intentionally preserves ignored entries; failure is incidental cleanup.

### Case 22 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/lifecycle_worker.py:287` · `fallback_after_exception`

Prints failure to stderr and returns process exit status 1.

### Case 24 · confirmed

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/updates/spec/native_spec_archive_publication.py:176` · `empty_handler`

During rollback after failed source removal, read or rollback OSError, RuntimeError, or ValueError is silently discarded. Existing primary errors remain, but rollback failure and possible retained archive are not recorded.

### Case 26 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/peers/warm_worker_process.py:42` · `empty_handler`

ProcessLookupError means the process group is already absent; shutdown continues to wait.

### Case 28 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/settings/settings_carrier__pub.py:47` · `empty_handler`

Cleanup ignores only an already missing temporary file.

### Case 30 · expected or surfaced

`LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state/local_release_journal.py:132` · `empty_handler`

Failure journal save is best effort during failure reporting; runner also writes a failure report. Original failure is not suppressed.

### Case 32 · expected or surfaced

`LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_BUILD_IMAGE_C81/runtime_support.py:229` · `empty_handler`

Best effort staging cleanup; retained staging is explicitly described if it remains.

### Case 34 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_MIXER_beta_C91/OPERATIONS/saved_sql.py:328` · `alternate_return_after_exception`

Converts argument parsing exception to explicit tool_input_invalid failure.

### Case 36 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/transport_support/tool_rest.py:120` · `alternate_return_after_exception`

Converts protocol exception into explicit shared_gateway_failure HTTP 503.

### Case 38 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/gateway/shared_backend.py:316` · `alternate_return_after_exception`

Converts ToolProtocolError into tool_failure rather than a successful result.

### Case 40 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/atom_lifecycle_tools__shared.py:103` · `alternate_return_after_exception`

Converts invalid request exceptions into explicit tool_input_invalid failure.

### Case 42 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_beta_C67/DATABASE_SERVER_beta_C71/storage/checkpoint/database_lifespan.py:42` · `exception_suppression`

Suppresses only cancellation after explicitly cancelling the maintenance task; other exceptions propagate.

### Case 44 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_MIXER_beta_C91/CORE/owner_client.py:127` · `exception_suppression`

Best effort lease release during context cleanup; enclosing connection closes, and peer owner observes EOF and cancels lease. Release acknowledgment errors are suppressed.

### Case 46 · unverified

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/shared_peer_owner.py:217` · `discarded_task_errors`

Task results during cancellation are gathered and discarded; lease.result() is checked if already done, but errors raised while cancellation unwinds lease cleanup may be lost. Impact and established cleanup boundary need deeper tracing.

### Case 48 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/sessions/project_tool_session.py:282` · `discarded_task_errors`

On caller cancellation waits for shielded operation to finish, then re-raises cancellation; operation result is deliberately discarded at cancellation boundary.

### Case 50 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/shared_peer_owner.py:291` · `discarded_task_errors`

Shutdown closes server and clients and joins remaining tasks; _handle converts expected operation errors into error responses. Unexpected errors during shutdown joining are discarded at cleanup boundary.
