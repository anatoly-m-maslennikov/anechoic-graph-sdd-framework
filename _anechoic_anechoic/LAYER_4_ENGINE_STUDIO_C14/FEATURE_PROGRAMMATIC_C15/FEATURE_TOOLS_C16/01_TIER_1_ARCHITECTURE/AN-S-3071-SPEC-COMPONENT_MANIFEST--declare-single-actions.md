---
atom_family: SPEC
atom_id: AN-S-3071
container:
  component: C16
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "active"
  version: 7
  updated_at: "2026-12-01T01:16:12.383591+00:00"
---
## Summary

Declare SINGLE_ACTIONS

## Purpose

Run one admitted use of an existing Single Action. C31 is a peer-closed Runtime at Layer 2. It accepts its named operations by process call. Its Atom Actions apply the admitted write and return the exact effects. Its Projection Actions publish the named derived outputs. The grouped Components preserve their own target contracts.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C31',
    layer=2,
    name='SINGLE_ACTIONS',
    viewpoint_whitelist=['DES', 'SPEC', 'SWD'],
)
```

## Component Boundaries

```python
{'process': {'runtime': True,
             'layer': 2,
             'peer_access': 'peer-closed',
             'entry_points': ['task_lifecycle']},
 'code': {'peer_access': 'peer-closed', 'imports': ['sources.capture.capture__shared.capture_indexed_lifecycle',
                      'sources.capture.lifecycle_capture_wire__pub.read_lifecycle_capture',
                      'structure.structure__shared.parse_structure',
                      'runtime_contracts.runtime_contracts__shared.open_model_binding',
                      'runtime_contracts.runtime_contracts__shared.open_serialized_model_binding',
                      'runtime_contracts.runtime_contracts__shared.LIFECYCLE_TOOLS',
                      'NATIVE_LIFECYCLE.NATIVE_LIFECYCLE__shared.execute_native_lifecycle',
                      'settings.selection.selection__shared.NativeProjectSelection',
                      'settings.selection.selection__shared.is_native_control_name',
                      'settings.selection.selection__shared.resolve_native_project',
                      'settings.selection.selection__shared._instance_id',
                      'settings.selection.selection__shared._project_root',
                      'PROJECT_SUPPORT.RUNTIME_SUPPORT.RUNTIME_SUPPORT__shared.bind_native_runtime',
                      'ATOM_LIFECYCLE__shared.result']},
 'io': {'client': {'model_binding': {'component': 'C53', 'interface': 'model_binding'}},
        'server': {'task_lifecycle': {'input': 'bound Task, Epic, or Ticket Asset lifecycle '
                                               'request and Model and Structure attestation on '
                                               'stdin',
                                      'module': 'FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.task_lifecycle__shared',
                                      'optional_inputs': ['indexed_task', 'lifecycle_context'],
                                      'output': 'native outcome and file effects on stdout',
                                      'runner': 'managed_python',
                                      'transport': 'cli'}}},
 'state': {'reads': ['admitted Project carriers and governing declarations'],
           'writes': ['admitted Atom carrier changes',
                      'Project write locks and temporary staging']}}
```