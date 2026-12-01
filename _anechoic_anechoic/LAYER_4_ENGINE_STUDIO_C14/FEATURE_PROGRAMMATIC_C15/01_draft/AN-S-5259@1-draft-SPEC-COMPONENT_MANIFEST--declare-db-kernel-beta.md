---
atom_family: SPEC
atom_id: AN-S-5259
container:
  component: C15
tier: 1
context:
  template: component_manifest
  lens: SPEC
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T23:08:39+00:00'
---
## Summary

Declare DB Kernel Beta

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C115',
    name='DB Kernel Beta',
    layer=4,
    lens_whitelist=['SPEC', 'DES'],
)
```

## Component Boundaries

```python
{'process': {'runtime': True,
             'layer': 1,
             'peer_access': 'peer-closed',
             'entry_points': ['database_api']},
 'code': {'peer_access': 'peer-closed', 'imports': [], 'exports': {}},
 'io': {'server': {'database_api': {'transport': 'http',
                                    'socket': 'private Unix socket',
                                    'arguments': ['<fixture-database>', '<socket>',
                                                  '<fixture-instance>', '<private-grant-file>',
                                                  '<duckpgq-extension-directory>'],
                                    'routes': {'operation': 'POST /database',
                                               'select': 'POST /database/read',
                                               'transaction': 'POST /database/write'}}},
        'client': []},
 'state': {'channels': {'RUNTIME_SCRATCH': 'rw'},
           'reads': ['C115-owned fixture database, private grant and DuckPGQ extension'],
           'writes': ['fixture database, WAL, temporary data and retained Results within the private fixture directory']}}
```

## Component Contract

### Serve one isolated fixture

#### Guarantee

Run the standalone process with its own fixture binding. Admit SQL through
its private socket and reject a different fixture identity. Preserve committed
data when a write fails. C115-owned tests are its only callers in this scope.

Admit zero Component clients. Declare no cross-Component imports, exports,
grants, or calls in either direction. Only C115-owned disposable tests may
launch or call this process. Studio does not launch or select it. Current
remains selected.

Project and Model admission, integration, selection, and cutover require
separate authorization and are not established by these Drafts.
