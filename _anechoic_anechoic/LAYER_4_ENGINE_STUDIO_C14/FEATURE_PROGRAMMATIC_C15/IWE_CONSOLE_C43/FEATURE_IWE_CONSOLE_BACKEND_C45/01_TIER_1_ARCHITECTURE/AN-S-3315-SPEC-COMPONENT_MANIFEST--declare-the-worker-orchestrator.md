---
atom_family: SPEC
atom_id: AN-S-3315
container:
  component: C45
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3315@9
state:
  status: active
  version: 10
  updated_at: "2026-12-02T12:04:00.000000+00:00"
---
## Summary

Declare the Worker Orchestrator

## Purpose

Start short-lived Manifest Compiler workers and own their run records.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C66',
    name='Orchestrator',
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'code': {'imports': {'only': ['component_rename__pub.rename_component_directory',
                              'kernel_http_contract.kernel_http_contract__shared.RebuildPublication']},
          'exports': {'ORCHESTRATOR_C66__shared.Orchestrator': {'private': ['C45', 'C62', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution']}}},
 'io': {'server': {'projection_rebuild': {'transport': 'in_process',
                                           'entry': 'ORCHESTRATOR_C66__shared.Orchestrator.rebuild_projection'},
                   'compiler_worker': {'transport': 'in_process',
                                       'entry': 'ORCHESTRATOR_C66__shared.Orchestrator.run_worker'},
                   'worker_runs': {'transport': 'in_process',
                                   'entry': 'ORCHESTRATOR_C66__shared.Orchestrator.worker_runs'}},
        'client': [{'component': 'C75', 'interface': 'compile_project'},
                   {'component': 'C114', 'interface': 'component_directory_rename'}]},
 'state': {'reads': ['compiler exit status and process identity'],
           'writes': ['active Worker runs',
                      'latest terminal Worker run per kind']}}
```

## Component Contract

### Track Manifest Compiler Worker runs

#### Guarantee

For the admitted Project, start Model builds and Structure refreshes in
short-lived processes. Reap a process when it finishes or exceeds its
deadline. Report the active runs and the latest terminal run of each kind
to C45 through the Worker Run interface. C45 serves the Project-bound
status route. Each record identifies the run, kind, process if started,
and Status.

#### References

AN-T-2944 and AN-S-3088.

For an explicit source rebuild, stage the input and submit it against the
selected Project and the current catalog basis.
