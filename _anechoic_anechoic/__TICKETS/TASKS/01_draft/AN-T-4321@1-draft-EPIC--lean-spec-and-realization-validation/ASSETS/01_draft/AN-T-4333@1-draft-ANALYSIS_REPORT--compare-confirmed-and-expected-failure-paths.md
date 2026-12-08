---
atom_family: TKT
atom_id: AN-T-4333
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

Compare confirmed and expected failure paths

## Scope

The comparison covers the 50 Terra cases and five previously verified cases.
The discovery scan started with 382 candidates. The later scan kept all
382 visible and assigned 51 to warnings.

## Results

### Unresolved

2 cases. IDs 1, 46.

The path exists but its expected outcome or effect is unverified.
Retain the candidate until the governing Spec or a focused execution settles it.

### Failed capture becomes ordinary absence

2 cases. IDs 2, 12.

An I/O or capture error becomes the same sentinel as an ordinary missing or incompatible result.
Resolve the caller and check which path the sentinel selects.

- Case 2. Signature capture catches source and subprocess failures and returns None; refresh_inputs propagates None and native_refresh.py:291-293 abandons reuse, silently substituting a non-reuse path. Distinguish expected cache misses from actual caught failures. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION/graph_inputs.py:313`
- Case 12. OSError and unrepresentable delta both become None; native_refresh.py:59-66 maps this to incompatible or None, abandoning incremental capture without surfacing the actual I/O failure. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh/refresh_carriers.py:212`

### Invalid input becomes ordinary data

3 cases. IDs 3, 11, 55.

Invalid data becomes an ordinary rank, empty dependencies, or no lint finding.
Follow the returned value to the ordering, import graph, or diagnostic consumer.

- Case 3. An unrecognized nonnumeric priority raises ValueError and is silently assigned rank 0; candidate_sort_key uses that rank for ordering. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/COMPILE_APPLICABLE_METHODOLOGY/METHODOLOGY_READING/methodology_conflicts.py:54`
- Case 11. A shlex parse error returns False; shell_findings then emits no finding for that command line, silently skipping analysis. `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks/_python_launch_sources.py:123`
- Case 55. Fault injection confirmed that malformed package.json produces the same empty dependency result as an ordinary empty dependency inventory. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/SOURCE_CAPTURE/web_imports.py:110`

### Explicit failure

15 cases. IDs 4, 7, 10, 13, 16, 17, 22, 33, 34, 35, 36, 37, 38, 39, 40.

The caller receives a typed failure, a failed status, or a designated diagnostic.
Follow the failure result to its declared output or exit status.

### Expected absence

9 cases. IDs 5, 15, 19, 21, 26, 27, 28, 29, 41.

The handler receives an admitted missing, empty, or already absent outcome.
Require the specific absence outcome and its declared interpretation.

### Validation rejection

4 cases. IDs 6, 8, 14, 18.

The value is consumed as a failed check, admission, or health probe.
Read the caller's failure branch before treating a false value as apparent success.

### Reported fallback

1 cases. IDs 9.

The source reports the unavailable worker and announces its cold-start alternative.
Track the visible failure and the alternate attempt separately. Check fallback permission against the applicable Spec.

### Expected or best-effort cleanup

14 cases. IDs 20, 23, 25, 30, 31, 32, 42, 43, 44, 45, 47, 48, 49, 50.

The reviewed path is shutdown, cancellation, or secondary reporting with an observable outcome or alternate way to settle it.
Require evidence of secondary scope and preservation of the main outcome. Keep uncertain or required effects in review.

### Required effect uncertainty is lost

1 cases. IDs 24.

A primary error is still available, but the caller loses the fact that restoration may have failed.
Check that the terminal result preserves required effect state, including partial or unknown outcomes.

- Case 24. During rollback after failed source removal, read or rollback OSError, RuntimeError, or ValueError is silently discarded. Existing primary errors remain, but rollback failure and possible retained archive are not recorded. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35/updates/spec/native_spec_archive_publication.py:176`

### Automatic redispatch

4 cases. IDs 51, 52, 53, 54.

A failure leads to another call for the same operation and target within the same invocation.
Bind the call and stable intent, then follow the error edge through the same invocation.

- Case 51. Kernel client catches Manifest change, refreshes the Manifest, and resubmits the same publication or rebuild target. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:287`
- Case 52. Kernel client catches Manifest change, refreshes the Manifest, and resubmits the same publication or rebuild target. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:308`
- Case 53. Kernel client catches Manifest change, refreshes the Manifest, and resubmits the same publication or rebuild target. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/kernel_client.py:411`
- Case 54. Model ingestion catches Structure failure, restages the same input with a fallback, and calls Structure again. `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/manifest_compiler_CS1/ingestion/model_ingestion.py:255`
