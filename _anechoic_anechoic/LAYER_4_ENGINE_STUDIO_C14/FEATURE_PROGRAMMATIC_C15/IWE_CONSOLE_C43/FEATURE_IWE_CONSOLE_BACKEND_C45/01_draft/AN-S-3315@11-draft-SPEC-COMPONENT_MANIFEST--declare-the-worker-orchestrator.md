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
  - AN-S-3315@10
state:
  status: draft
  version: 11
  updated_at: '2026-12-03T02:05:21+00:00'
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
          'exports': {'formal_rebuilds.FormalSnapshot': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query']},
                      'formal_rebuilds.FormalCandidate': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query']},
                      'formal_rebuilds.RenameRestage': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query']},
                      'formal_rebuilds.rebuild_formal': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query']},
                      'formal_rebuilds.read_committed_jobs': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query']},
                      'ORCHESTRATOR_C66__shared.Orchestrator': {'private': ['C45', 'C62', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/query']}}},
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

For the admitted Project, start each Manifest Compiler run as an owned
job. Its scope includes the compiler and the subprocesses it starts for
that run. Observe process completion or failure. On accepted stop or
interruption, terminate only the owned job. Confirm that its subprocesses
have stopped and reap the direct compiler before recording the terminal
Status or returning. Apply AN-S-5212.

Report the active runs and the latest terminal run of each kind to C45
through the Worker Run interface. Each record identifies the run, kind,
process if started, and Status.

#### References

AN-T-2944 and AN-S-3088.

For an explicit source rebuild, stage the input and submit it against the
selected Project and the current catalog basis.
