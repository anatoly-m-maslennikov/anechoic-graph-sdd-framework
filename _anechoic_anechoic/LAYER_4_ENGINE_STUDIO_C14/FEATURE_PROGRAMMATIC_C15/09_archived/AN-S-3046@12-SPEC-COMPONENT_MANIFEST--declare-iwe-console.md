---
atom_family: SPEC
atom_id: AN-S-3046
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 12
  updated_at: "2026-12-01T00:26:46.559195+00:00"
relations:
  CONTRIBUTES_TO:
  - AN-S-3330
---
## Summary

Declare IWE_CONSOLE

## Purpose

Provide the browser Workspace and the Project-bound Backend, Realization Graph, and Codex extension.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C43',
    layer=6,
    name='IWE_CONSOLE',
    viewpoint_whitelist=['DES', 'DevOps', 'QA', 'SPEC', 'SWD'],
)
```

## Component Boundaries

```python
{'code': {'peer_access': 'peer-closed', 'imports': [
                      'settings.project.project_database__pub.console_state_path','project_database__pub.console_state_path'], 'exports': {}},
 'io': {'client': {'workbench': {'component': 'C21',
                                 'interface': 'workbench_http'},
                   'tool_rest': {'component': 'C21',
                                 'interface': 'tool_rest'}}},
 'process': {'runtime': True, 'layer': 6, 'peer_access': 'peer-closed',
             'entry_points': ['C45.workbench_api',
                              'C45.shared_tool_coordinator',
                              'C45.project_admission',
                              'C45.read_host_settings',
                              'C46.console_view',
                              'C61.build_graph']},
 'state': {'reads': ['selected Project and admitted query results',
                     'source and projection inputs for a graph build'],
           'writes': ['browser Drafts, View state, and display preferences',
                      'Backend readiness and Project leases',
                      'private graph build output']}}
```

## Component Contract

### Provide a Project IWE Console

#### Guarantee

Provide a browser Workspace for an admitted Project and expose its IWE Console
operations through the Project interface. A View holds SQL and its result;
Run and Check use the selected Project. Report failed operations to the caller.

The browser maintains local drafts and display preferences. The Backend owns
Project operation dispatch; the Kernel owns query execution and projection.
Saved items and transient results follow their respective owners' lifetimes.
Provide the IWE Console MCP App resource and the static Realization Graph through
their respective Components.