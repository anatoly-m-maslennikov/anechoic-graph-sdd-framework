---
atom_family: TKT
atom_id: AN-T-4497
container:
  component: C00
priority: 2
context:
  template: analysis_report
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T18:46:08.630925+00:00'
---

## Summary

Register confirmed false positives

## Scope

Record reviewed findings where the implementation satisfies the governing
rule. Use these examples to refine checker patterns and retain regression
controls. A file rename or repeated signal needs a new match to its evidence.

## Register

| Project-relative directory | File | Function or method | Issue name | Status |
| --- | --- | --- | --- | --- |
| `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_BUILD_IMAGE_C81` | `local_release_safety.py` | `_owned_directory` | `hidden_failures.empty_handler` | `false_positive` |
| `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_cleanup_ops` | `release_cleanup_tmp.py` | `_remove_empty` | `hidden_failures.fallback_after_exception` | `false_positive` |
| `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/ATOM_LIFECYCLE_C35` | `common.py` | `_create_parents` | `hidden_failures.empty_handler` | `false_positive` |
| `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59/kernel_query/query_database` | `result_files.py` | `_directory_fd` | `hidden_failures.empty_handler` | `false_positive` |

## Review basis

The initial rows came from the C96 failure-pattern review. The source
paths and functions were checked at `7ef0dadd94`. Commit
`12dc5368e8` refined the checker and cleared these four findings while
retaining every warning in the repository scan.

- Existing directory. The three handlers accept only FileExistsError from
  mkdir and safely open the same directory before using it.
- Nonempty directory. The removal handler returns zero only for ENOTEMPTY
  and propagates other errors. The C63 regression exercises both cases.
