---
atom_family: TKT
atom_id: AN-T-4336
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

Review all static failure warnings

## Scope

The current discovery scan covered 1,424 non-test Python files. It produced 51 warnings and 331 lower-priority candidates. Terra reviewed every warning against the handler and available callers. Confirmed means the source establishes a failure path under the failure rules in the owning Epic.

## Results

Of 51 warnings, 32 confirmed, 15 expected or surfaced, 4 unresolved. The review includes the ten previously confirmed cases. The malformed priority case was confirmed by a follow-up trace and a parser and ranker probe.

## Confirmed

- Case 2. Primary error masked by cleanup. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_BUILD_IMAGE_C81/runtime_support.py:229`
  runtime_support.py:222-239 suppresses cleanup exception; runtime_build.py:28-55 raises cleanup failure in finally if staging remains, replacing any active build exception and its caller-facing error.
- Case 3. Suppressed validation failure. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks/_python_launch_sources.py:123`
  _python_launch_sources.py:117-123 returns False on shlex ValueError; shell_findings:137-150 records only True, so malformed shell input is reported as no violation to bytecode.py:47,64 callers.
- Case 5. Hidden observation failure. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_cleanup_ops/release_support.py:191`
  release_support.py:169-198 treats OSError, invalid JSON, and path-validation failures as absent image; local_release_recovery.py:134-148 records prior_image as None when no predecessor exists, silently losing the observation failure.
- Case 7. Suppressed failure and automatic replay. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/release_image/_release_canary.py:236`
  _release_canary.py:226-247 catches health HTTP/read or JSON failures, discards them, then repeats the health request after sleep while container remains running; _await_canary is called at line 124. No diagnostic for the failed request.
- Case 8. Invalid priority default. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/COMPILE_APPLICABLE_METHODOLOGY/METHODOLOGY_READING/methodology_conflicts.py:54`
  methodology_conflicts.py:35-42 ranks candidates using priority_value; :45-54 maps any nonnumeric unrecognized string to zero. Need establish whether upstream validation makes invalid priority unreachable or zero is specified. Follow-up checked methodology_discovery_roles.py:65–75 and :122–129. It passes the priority scalar from eligible source directly to the ranker. The real parser and ranker mapped bogus to the same rank as 0.
- Case 9. Custom rollback. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/updates/native_update_publish.py:102`
  native_update_publish.py:25-34 first creates the destination, then :98-113 catches companion read failure, calls rollback(), and reports source_changed. This compensates a recorded effect even when the actual read failure is an OSError.
- Case 10. Custom rollback. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/updates/native_update_publish.py:141`
  native_update_publish.py:133-143 retains moved effects and errors but calls rollback after definite move failure; lines 90-95 and 144-153 also restore companion and roll back. This violates the no-custom-rollback policy.
- Case 11. Custom rollback after failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/updates/spec/native_spec_archive_publication.py:176`
  native_spec_archive_publication.py:58-80 writes destination, then on source remove errors calls _restore_spec_after_failed_removal and returns recorded effects/errors. Lines 156-176 conditionally remove the new destination as rollback; exceptions from this rollback are silently discarded.
- Case 17. Hidden signature failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION/graph_inputs.py:313`
  graph_inputs.py:267-313 converts source, checksum, subprocess and other errors to None. realization_graph.py:169-179 and :212-219 serialize signature null and return exit code 0, without the cause.
- Case 18. Scanner failure silently accepted. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/SOURCE_CAPTURE/web_imports.py:80`
  SOURCE_CAPTURE/web_imports.py:48-80 converts subprocess failure or malformed response to None; capture_web:268-271 returns without error; SOURCE_CAPTURE__shared.py:373-380 returns retained sources, potentially missing web imports.
- Case 19. Suppressed input failure changes result. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/SOURCE_CAPTURE/web_imports.py:110`
  web_imports.py:83-110 maps package.json read/JSON errors to empty dependencies. Callers :208-210 and :249-257 treat missing membership as no external package or unresolved import, without reporting the read/parse error.
- Case 20. Manifest read failure concealed. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/dependency_manifests.py:38`
  dependency_manifests.py:23-38 returns None for read or decode failure, and :41-58 and :65-70 treat it as absent metadata. rust_resolution.py:121-125 proceeds with an empty Cargo manifest, potentially producing incomplete resolution without diagnostic.
- Case 21. Hidden configuration read failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/web_analysis/web_import_review.py:63`
  web_import_review.py:48-64 treats missing tsconfig and OSError/UnicodeError alike; :11-45 passes null config to the Node review and can return successful results, concealing a failed read of a present configuration.
- Case 22. Standalone close failure suppressed. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/tool_registry/validation/tool_registry_runtime.py:83`
  tool_registry_runtime.py:77-83 suppresses every close exception; ProviderBinding.close:114-117 and registry close:195-197 return normally, even when close itself is the requested operation. During invalid candidate cleanup at 106-110 it preserves the primary contract error.
- Case 23. Automatic replay after failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:287`
  kernel_client.py:277-287 catches NativeManifestChanged, refreshes manifest, and repeats _publish_watched_atoms(pending) in the same invocation. _apply_atom_events is called at :237; other errors at :294-297 leave pending events and only log a warning.
- Case 24. Automatic replay. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:308`
  workbench_queries/execution/kernel_client.py:299-312 catches NativeManifestChanged, refreshes manifest and calls _publish_watched_atoms again; :314-343 constructs and publishes capture. Failure is replayed automatically rather than surfaced to caller.
- Case 25. Automatic replay. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:411`
  kernel_client.py:405-411 catches NativeManifestChanged, refreshes, and repeats _publish_rebuild; :413-430 performs rebuild basis and publication. :455-483 maps a server error response to NativeManifestChanged. The invocation receives no error if replay succeeds.
- Case 26. State read failure treated as absent. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_CODEX/start_workbench_codex.py:37`
  start_workbench_codex.py:33-38 conflates missing state with permission, I/O and JSON errors; main:143-161 treats that as no owned bridge and starts another process, despite unknown existing state. Readiness polling:119-132 eventually reports a generic timeout.
- Case 32. Unknown external effect concealed. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/shared_mcp_launcher.py:95`
  docker/shared_mcp_launcher.py:84-95 suppresses all subprocess exceptions; :116-136 maps them to docker_start_failed with no return code. A timeout or transport failure can leave Docker start effects unknown, but response reports failure without that uncertainty.
- Case 33. Silent retry of failed probe. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/shared_support/shared_mcp_launch_support.py:250`
  shared_mcp_launch_support.py:237-250 converts every health probe exception to None; shared_mcp_launcher.py:156-179 sleeps and probes again until ready or degraded, with no error for the failed probe and no timeout visible in that loop.
- Case 35. Suppressed path failure triggers fallback. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/generation.py:129`
  generation.py:121-129 converts OSError, ValueError or RuntimeError from resolution/lstat to None; ticket_delta_paths:95-98 propagates None. generation_flow.py:187-204 passes None to _attempt_generation, proceeding without surfacing the exception and abandoning the path-specific delta.
- Case 36. Checkpoint failure treated as absence. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/generation.py:199`
  generation/generation.py:162-176,197-199 converts socket, HTTP and decoding failures to the same None as an unavailable checkpoint; generation/worker/generation_worker.py:202-215 uses None for generation recovery, and generation/generation_flow.py:103-120 likewise accepts it without error.
- Case 37. Hidden structure read failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/generation.py:273`
  generation.py:254-276 turns HTTP, socket, and JSON errors into None; :244-251 submits a request without structure when this occurs. The failure is indistinguishable from non-reuse or stale generation.
- Case 40. Automatic fallback after unknown worker outcome. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/worker/warm_worker.py:97`
  generation/worker/warm_worker.py:69-97 returns None for transport and reply errors even after send and acceptance; generation_worker_capture.py:211-228 treats None as unavailable, and :169-195 runs a cold worker. The first worker outcome may be unknown when work is repeated.
- Case 42. Unexpected client task failures discarded. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/shared_peer_owner.py:291`
  shared_peer_owner.py:241-266 sends errors for specified exception types but not unexpected exceptions; :272-277 discards completed tasks from clients, and :284-291 gathers remaining tasks with return_exceptions=True without inspecting results. An unexpected client task failure can therefore close the connection without its explicit diagnostic.
- Case 45. Automatic replay and custom restoration. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/manifest_compiler_CS1/ingestion/model_ingestion.py:255`
  model_ingestion.py:239-263 catches a failed _structure, calls _stage with fallback and repeats _structure; :130-167 diagnoses, deletes staged children and restores accepted_model. A later success returns structure and diagnostics instead of failing the invocation.
- Case 46. Witness failure hidden in optional reuse. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/manifest_build_CS4/manifest_build_CS4__shared.py:253`
  manifest_build_CS4__shared.py:230-253 maps witness read, validation and timeout errors to None; refresh_inputs.py:135-140 maps that to no artifact inputs; generation/worker_generation.py:231-249 continues generation when managed witness is None. lifecycle_worker.py:134-154 separately reports a failure for this case.
- Case 47. Suppressed capture failure and fallback. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh/refresh_carriers.py:40`
  refresh_carriers.py:22-46 maps capture_ticket_delta exceptions to None. native_refresh.py:284-295 treats None as no delta and proceeds to artifact input checks or graph refresh, without reporting the capture error. Other callers include worker_runtime.py:182 and warm_worker.py:88.
- Case 48. Capture failure triggers fallback. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh/refresh_carriers.py:101`
  refresh/refresh_carriers.py:60-101 maps errors from native_carrier_hashes, ticket delta or witness to None; refresh/native_refresh.py:308-315 then runs _capture_reusable without reporting the failed startup refresh. Normal non-applicability is mixed with operation failures.
- Case 49. Hidden carrier read failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh/refresh_carriers.py:212`
  refresh_carriers.py:203-212 turns OSError and UnrepresentableCarrierDelta into the same None. native_refresh.py:41-66 returns None for non-archive or incompatible for archive, so a failed required read is conflated with unavailable incremental reuse.
- Case 50. Signature job failure hidden in optional reuse. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh/refresh_inputs.py:116`
  refresh_inputs.py:108-116 converts signature job OSError or ValueError to None, then :135-148 returns None; native_refresh.py:290-293 treats it as unavailable reuse and worker_generation.py:231-249 can continue a build without a caller error.
- Case 51. Suppressed request or transport failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/warm_worker.py:166`
  warm_worker.py:148-167 discards malformed request, socket read/write, and JSON failures without a response or diagnostic. An admitted _job exception is also converted to result None at :159-163; _serve is invoked by the socket loop at :207. A disconnected socket may make a response impossible, but failure is still not explicitly diagnosed here.

## Expected or surfaced

- Case 1. Secondary diagnostic filtering. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_BUILD_IMAGE_C81/image_container/_release_container_diagnostics.py:139`
  _safe_log_fields:133-147 discards malformed or oversized log lines; _release_container_diagnostics.py:200-222 attaches sanitized recent events to the existing failure, so log parsing is secondary.
- Case 4. Secondary failure report. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/local_release_reports.py:260`
  local_release_reports.py:241-260 suppresses failure to write the secondary report; release_execution/local_release_runner.py:214-215,219-250 returns failed outcome, original error and null report_path.
- Case 6. Fail closed. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_CODEX_HOOK/codex_hook.py:39`
  codex_hook.py:25-40 maps invalid or inaccessible root to None; pre_tool_use at 55-62 denies the ANECHOIC call with an explicit safe-worktree error.
- Case 12. Secondary temporary cleanup. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/PROJECT_SUPPORT/RUNTIME_SUPPORT/project_mcp_bootstrap.py:124`
  project_mcp_bootstrap.py:108-128 attempts removal of its temporary file after a copy failure, suppresses only cleanup errors, then raises ProjectMcpBootstrapError from the original error; no target restoration.
- Case 13. Secondary diagnostics. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/PROJECT_SUPPORT/RUNTIME_SUPPORT/runtime_failure_diagnostics.py:69`
  runtime_failure_diagnostics.py:57-69 suppresses binding errors, but report_failure:98-120 retains the classified primary failure and returns binding-unavailable secondary information, with an unbound logger if available.
- Case 14. Secondary diagnostic failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/PROJECT_SUPPORT/RUNTIME_SUPPORT/runtime_failure_diagnostics.py:79`
  runtime_failure_diagnostics.py:72-79 handles unbound logger creation failure; report_failure:105-117 preserves the classified primary failure and returns logger-unavailable as secondary. Diagnostic fallback is not replay of the failed operation.
- Case 15. Secondary diagnostic context. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/PROJECT_SUPPORT/RUNTIME_SUPPORT/runtime_process_boundary.py:77`
  runtime_process_boundary.py:66-78 uses None if bound_selection fails during diagnostic root discovery; run_process:144-159 still invokes callback and its failure handler. _report:81-91 and _handle_exit:132-137 preserve or surface primary failure when logging fails.
- Case 16. Error converted to diagnostic. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/PROJECT_SUPPORT/RUNTIME_SUPPORT/technical_diagnostics.py:76`
  technical_diagnostics.py:68-76 maps version read or parsing errors to None; :237-243 and :260-262 return explicit framework version is unavailable diagnostic to caller.
- Case 28. Secondary diagnostic sink. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/entrypoint.py:38`
  docker/entrypoint.py:24-40 attempts to print the primary startup error to stderr, suppresses errors in that diagnostic path and returns exit status 1; :116 returns that result. If stderr fails, status remains nonzero.
- Case 29. Best effort cleanup. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/image/image_docker_client.py:72`
  image_docker_client.py:63-73 suppresses kill/wait failure during subprocess cleanup; bounded_run:107-119 invokes cleanup in finally, preserving a primary exception. A successful wait leaves no running process to kill.
- Case 31. Best-effort secondary metadata. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/project/project_mcp_launcher_state.py:197`
  project_mcp_launcher_state.py:186-198 discards errors recording safe lifecycle metadata; _project_mcp_launcher_runtime.py:246-248 returns the original launch result and :270-277 returns the original LaunchError-derived failure after this secondary write. _atomic_metadata itself also suppresses write failures at state.py:177-183.
- Case 34. Startup failure exit. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/mcp_startup_boundary.py:155`
  mcp_startup_boundary.py:133-157 emits a failure event, attempts stderr diagnostic, and returns exit code 2 even if stderr fails. _emit:83-103 itself may fail, but nonzero status still surfaces failure to caller.
- Case 38. Optional timing parsing. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/worker/generation_worker.py:154`
  generation_worker.py:142-170 treats invalid timing metadata as ordinary stderr and retains the line in remainder. No operation is retried and the message is not discarded by this handler.
- Case 39. Best-effort timing output. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/generation/worker/generation_worker.py:166`
  generation_worker.py:157-170 drops only recognized timing records when forwarding them to stderr fails; non-timing stderr is retained. _worker_output:255-267 uses retained stderr and process return code to raise worker_failure on the primary worker failure.
- Case 44. Secondary subprocess cleanup. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/manifest_compiler_CS1/image_model_stage.py:268`
  image_model_stage.py:101-113 calls _close_process in finally after waiting or on error; :259-269 suppresses kill/wait cleanup errors, preserving the original result or exception. A surviving process is possible if cleanup fails.

## Unresolved

- Case 27. Diagnostic probe reachability. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_model/audit_ingest/source_inventory.py:171`
  source_inventory.py:150-173 silently ignores parse/read_view/group errors while determining whether a rejected candidate has a role-directory conflict. No direct caller of rejected_diagnostic was found in KERNEL_MIXER_C59; exported or dynamic use and whether its input failure is surfaced elsewhere remain unverified.
- Case 30. Secondary cleanup and unknown process state. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/project/backend/project_mcp_docker_command.py:32`
  project_mcp_docker_command.py:24-33 suppresses kill/wait errors and timeout; _bounded_run:72-91 calls cleanup in finally for both failure and success. Primary command failure remains, but a live subprocess after failed termination is not reported; whether that unknown effect is material depends on the invoked Docker command.
- Case 41. Discarded concurrent task errors. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/shared_peer_owner.py:217`
  shared_peer_owner.py:205-219 retrieves lease.result only if lease was in the first completed set, then cancels both tasks and discards gather exceptions. A race where lease fails after wait returns on stopped may hide the failure; reachability and impact require a concurrency test. _handle:241-264 surfaces exceptions that propagate.
- Case 43. Best-effort diagnostic emission. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/watching/poll_coverage/watcher_diagnostics.py:268`
  watcher_diagnostics.py:245-269 catches any failure while formatting or logging a diagnostic. This is secondary if its callers independently return or raise their primary failure, but the supplied occurrence alone does not establish that for all callers.
