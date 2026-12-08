---
atom_family: TKT
atom_id: AN-T-4337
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

Review lower-priority failure candidates

## Scope

Terra checked 24 lower-priority candidates from the scan. A fixed hash selected the sample after excluding the prior 55 reviewed sites and the failure checker itself. These cases test warning priority.

## Results

Of 24 cases, 6 confirmed, 16 expected or surfaced, 2 unresolved. An isolated Git filter probe confirmed that a permission error removes an ignore rule and includes a source that the successful read excludes.

## Confirmed

- Case 3. Silent optional read failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_MIXER_beta_C91/OPERATIONS/projection.py:215`
  _add_ingestion_issues suppresses HTTP and schema errors at projection.py:196-216; status awaits it and returns response(value) at 255-256, with no failure diagnostic or unavailable marker.
- Case 6. Silent evidence read failure. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state/local_release_journal.py:188`
  production_source_sha suppresses LocalReleaseError reading or validating prior journal and returns None (local_release_journal.py:170-188); runner passes that value as production_source_sha (local_release_runner_phases.py:138), indistinguishable from absent or unmatched proof.
- Case 7. Primary failure masked by temporary cleanup. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/settings/journal/work_journal__pub.py:179`
  work_journal__pub.py:165–181 attempts to remove its temporary carrier after a write or publication failure. Temporary-file cleanup is allowed. An unlink error other than FileNotFoundError replaces the original error.
- Case 9. Suppressed resource failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/analysis/python_import_order.py:35`
  _binding treats ast.literal_eval MemoryError or RecursionError like an ordinary nonliteral and returns None (python_import_order.py:27-50); traversal continues with conservative evidence and no diagnostic for resource failure.
- Case 12. Filesystem failure as unresolved import. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/SOURCE_CAPTURE/web_imports.py:129`
  _dependency_file turns every OSError resolving an anchor into None (web_imports.py:117-129); lookup_web returns unresolved at 219-221, so permission or I/O failure is indistinguishable from an ordinary unresolved import.
- Case 13. Suppressed required input failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/SOURCE_CAPTURE/SOURCE_CAPTURE__shared.py:149`
  SOURCE_CAPTURE__shared.py:133-164 suppresses every OSError reading configured Git ignore filters, including permission and I/O failures, then _discover at 193-215 filters candidates using the incomplete manager and returns normal results. Missing optional ignore files are expected, but other failures can silently include ignored sources.

## Expected or surfaced

- Case 1. Explicit error. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/sessions/server/shared_backend_process.py:295`
  invoke catches SharedProjectRefusal and returns _fault(str(error)); the route returns that response directly (shared_backend_process.py:291-303).
- Case 4. Expected nonempty directory. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_cleanup_ops/release_cleanup_tmp.py:37`
  _remove_empty treats ENOTEMPTY as a normal zero removal count and propagates other OSError (release_cleanup_tmp.py:28-38); _prune_directory counts only completed removals at 59.
- Case 5. Validation diagnostic. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/VALIDATE_ATOMS/validate_atoms_workers/graph_rule_body_models.py:73`
  ValidationError calls check.fail with GRAPH_RULE_BODY and a schema diagnostic before return (graph_rule_body_models.py:64-74).
- Case 10. Explicit unavailable reason. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/workbench_links.py:67`
  _saved_page returns None for invalid URL input; public_saved returns saved_query_url null and saved_query_url_reason workbench_url_unknown (workbench_links.py:34-67,81-102).
- Case 11. Caller rejects query. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_graph/projection_rows/query_admission.py:21`
  token_spans exception makes admission predicate false (query_admission.py:15-21); admit_sql_read then raises ValueError and sql_read_route returns query_error (sql_read.py:25-39,53-71).
- Case 14. Shutdown race. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/shared_peer_owner.py:308`
  shared_peer_owner.py:301-309 suppresses RuntimeError from call_soon_threadsafe after the event loop is closed; stop sets startup_stopped first. This is a shutdown notification race, not replay or an operation result.
- Case 15. Explicit unavailable. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/gateway/shared_http_server.py:53`
  shared_http_server.py:35-36, 39-56 and 69-79 logs the failed snapshot and returns state unavailable with HTTP 503; no success or retry is reported.
- Case 16. Expected exists. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_BUILD_IMAGE_C81/local_release_safety.py:139`
  local_release_safety.py:126-146 tolerates only FileExistsError from mkdir, then opens each existing directory with O_DIRECTORY and O_NOFOLLOW; other OSError produces LocalReleaseError.
- Case 17. Explicit rejection. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/warm_worker.py:73`
  warm_worker.py:63-74 validates an admission request before running work; _serve at 148-165 sends accepted:false if validation fails or deadline expires. Separate _job failures at 159-163 are outside this specific finding.
- Case 18. Cli failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/sessions/config/host_runtime_config.py:318`
  host_runtime_config.py:309-318 prints invalid_host_settings to stderr and returns exit status 1.
- Case 19. Cli failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/manifest_build_CS4/manifest_build_CS4__shared.py:331`
  manifest_build_CS4__shared.py:302-332 prints the caught error to stderr and returns 1, with model diagnostics where present. build at 267-299 stages output and publishes via os.replace; this finding does not prove downstream treatment of a lost receipt.
- Case 20. Cli failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/realization_graph_cli.py:307`
  realization_graph_cli.py:305-307 prints the caught error to stderr and returns status 1; consistency errors have an explicit structured failure at 292-304.
- Case 21. Expected exists. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_query/query_database/result_files.py:39`
  result_files.py:28-46 tolerates only FileExistsError for mkdir, then opens the component with O_DIRECTORY and O_NOFOLLOW; other errors propagate.
- Case 22. Diagnostic and failure. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/static_checks.py:334`
  static_checks.py:324-337 prints an explicit failure and returns 2; _source_checks:386-410 passes it through static_check_settings.run, which only downgrades status 1 in warning mode, and check:427-434 returns nonzero.
- Case 23. Explicit http error. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/gateway/workbench_web.py:259`
  workbench_web.py:244-259 delegates caught exceptions to _error at 76-93, which emits an error response and preserves tool_result for ToolProtocolError. No alternate operation call is made.
- Case 24. Explicit request error. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/sessions/server/shared_backend_process.py:297`
  shared_backend_process.py:291-303 catches JSON/envelope TypeError or ValueError before dispatch and returns _fault invalid_tool_request; _fault at 50-60 returns a structured error. No invocation is replayed.

## Unresolved

- Case 2. Suppressed shutdown error. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/native_startup.py:120`
  _AdmissionClient.interrupt ignores socket.shutdown OSError (native_startup.py:117-121); project_admission yields the client at 201, but a reachable caller of interrupt was not established.
- Case 8. Diagnostic not returned to caller. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_services/realization_audit/package_audit.py:136`
  Invalid manifest prints an error to process stderr and returns (package_audit.py:127-136); replace_package_audit proceeds to replace audit rows at 313-335. Caller-visible delivery of stderr to the invoking operation is not established.
