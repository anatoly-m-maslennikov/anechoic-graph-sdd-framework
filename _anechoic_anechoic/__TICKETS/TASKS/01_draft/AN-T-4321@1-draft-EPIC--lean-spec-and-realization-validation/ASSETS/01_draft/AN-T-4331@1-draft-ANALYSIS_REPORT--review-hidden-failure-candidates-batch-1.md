---
atom_family: TKT
atom_id: AN-T-4331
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

Review hidden failure candidates batch 1

## Scope

Terra 6.1 reviewed this share of the stratified 50-case sample.

Confirmed 2. Expected or surfaced 22. Unverified 1.

## Cases

### Case 1 · unverified

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/declarations/declaration_relations.py:73` · `fallback_after_exception`

Invalid subject notation returns None; caller skips the candidate without a diagnostic. Whether prior subject validation makes this path expected is not established.

### Case 3 · confirmed

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/COMPILE_APPLICABLE_METHODOLOGY/METHODOLOGY_READING/methodology_conflicts.py:54` · `fallback_after_exception`

An unrecognized nonnumeric priority raises ValueError and is silently assigned rank 0; candidate_sort_key uses that rank for ordering.

### Case 5 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/prune_private_tmp.py:24` · `fallback_after_exception`

A missing path is treated as an absent directory; mark rejects it explicitly.

### Case 7 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/start_mcp.py:211` · `fallback_after_exception`

Missing launcher is reported to stderr and returns nonzero exit 2.

### Case 9 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/peers/warm_worker_process.py:82` · `fallback_after_exception`

Invalid health response produces not-ready; startup reports warm worker unavailable and explicitly announces cold startup.

### Case 11 · confirmed

`LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks/_python_launch_sources.py:123` · `fallback_after_exception`

A shlex parse error returns False; shell_findings then emits no finding for that command line, silently skipping analysis.

### Case 13 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/container_settings_cli.py:104` · `fallback_after_exception`

Exception text is printed to stderr and the CLI returns exit 1.

### Case 15 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/sources/watch/source_watcher__pub.py:136` · `fallback_after_exception`

Queue Empty on timeout means no changes are currently available.

### Case 17 · expected or surfaced

`LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/module_encapsulation/module_encapsulation__shared.py:44` · `fallback_after_exception`

Static scan errors are printed and return exit 2.

### Case 19 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/runtime_settings_CS7/runtime_settings_CS7__public.py:61` · `fallback_after_exception`

Missing settings file is an optional absence, represented by None; other unsafe cases raise.

### Case 21 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/release_image/_release_canary_support.py:177` · `fallback_after_exception`

Missing optional runtime settings are represented by None; other OS errors become CanaryError.

### Case 23 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/sessions/shared_project_pool.py:61` · `empty_handler`

Best-effort stderr reporting suppresses secondary output errors and preserves cancellation.

### Case 25 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/manifest_compiler_CS1/image_model_stage.py:268` · `empty_handler`

Errors while killing or waiting for a subprocess are suppressed in shutdown cleanup.

### Case 27 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_beta_C67/DATABASE_SERVER_beta_C71/realization_support/model/accepted_model.py:223` · `empty_handler`

After os.replace, temporary pathname normally no longer exists; cleanup ignores FileNotFoundError.

### Case 29 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/effects_io.py:210` · `empty_handler`

Missing temporary file means cleanup is already complete; other OS errors are recorded.

### Case 31 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/image/image_docker_client.py:72` · `empty_handler`

Errors while killing or waiting for a subprocess are suppressed in shutdown cleanup.

### Case 33 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_FORMAL_MODEL_ENGINE/lint_python_model_claim__pub.py:236` · `alternate_return_after_exception`

The caught parse error is converted to diagnostics via _claim_error.

### Case 35 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_MIXER_beta_C91/shared_runtime.py:95` · `alternate_return_after_exception`

Health failure returns an explicit shared_gateway_failure response with HTTP 503.

### Case 37 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/atom_lifecycle_tools__shared.py:113` · `alternate_return_after_exception`

The input exception is returned as explicit tool_input_invalid failure with its message.

### Case 39 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/process/backend_process.py:182` · `alternate_return_after_exception`

Workbench unavailability is converted to an explicit error response.

### Case 41 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/shared_peer_owner.py:295` · `exception_suppression`

A parent pipe read error or EOF causes stop(); a disconnect is the expected shutdown signal.

### Case 43 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/release_image/_release_canary_support.py:230` · `exception_suppression`

Docker log collection is best-effort diagnostic reporting; failures are suppressed.

### Case 45 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/shared_peer_owner.py:243` · `exception_suppression`

ConnectionError during request handling is suppressed at the disconnected-client boundary; writer closes in finally.

### Case 47 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/peers/shared_project_pool.py:324` · `discarded_task_errors`

Pool shutdown cancels pending tasks and gathers their exceptions as cleanup.

### Case 49 · expected or surfaced

`LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/sessions/shared_project_pool.py:228` · `discarded_task_errors`

Pool shutdown cancels pending tasks and gathers their exceptions as cleanup.
