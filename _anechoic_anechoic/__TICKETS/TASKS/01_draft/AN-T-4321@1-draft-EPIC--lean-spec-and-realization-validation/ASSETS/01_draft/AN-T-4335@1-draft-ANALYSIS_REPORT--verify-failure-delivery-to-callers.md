---
atom_family: TKT
atom_id: AN-T-4335
container:
  atom: AN-T-4321
priority: 2
context:
  template: analysis_report
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T12:31:34.050836+00:00'
---

## Summary

Verify failure delivery to callers

## Scope

The formal checker follows modeled error replies through assignments,
resolved helper calls, and the Endpoint return. It checks the selected
reply for partial or unknown effects. For a CLI, it accepts a nonzero
status only at a resolved SystemExit handoff.

## Results

- 27 candidate paths have direct or one-hop process
  exit evidence. 3 are among the 15
  previously reviewed explicit failures.
- All ten verified warnings remain. The discovery scan has
  51 warnings and
  331 review candidates.
- Malformed settings input exits with status 1 and a stderr diagnostic.
  Missing optional settings emit JSON null and exit with status 0.
- An injected Tool catalog transport failure returns HTTP 503 and
  the typed shared_gateway_failure error.
- 51 focused tests and eight subtests passed. Ruff passed.

## Fresh sample

The five cases are outside the prior 55-case comparison. Source review
confirmed the process exit evidence for each. A nonzero status confirms
failure delivery. Error detail has its own evidence.

- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/sources/capture/native_capture_process.py:193`. The failure path emits structured diagnostics to stderr and returns 1. status 1 reaches SystemExit at line 198.
- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/ADAPTERS_C30/ADAPTERS_C30__pub.py:281`. The helper returns 1 for read failure. This branch has no error detail output. status 1 reaches SystemExit at line 285.
- `LAYER_5_USER_SETUP_C65/setup.py:311`. The failure path prints a failed JSON outcome with a reason and returns 1. status 1 reaches SystemExit at line 317.
- `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/realization_graph.py:217`. The signature operation reports the caught error to stderr and returns 1. status 1 reaches SystemExit at line 229.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/source_inventory/source_inventory__shared.py:305`. The source comment check reports the caught error to stderr and returns 2. status 2 reaches SystemExit at line 320.

## Remaining scope

The automatic CLI check recognizes a direct SystemExit handoff and one
returned helper. Other CLI layouts and unbound transport behavior need
evidence. A process exit code alone leaves partial or unknown effects
unverified. The configured Atom revision check still reports unresolved
code and a possible custom rollback.
