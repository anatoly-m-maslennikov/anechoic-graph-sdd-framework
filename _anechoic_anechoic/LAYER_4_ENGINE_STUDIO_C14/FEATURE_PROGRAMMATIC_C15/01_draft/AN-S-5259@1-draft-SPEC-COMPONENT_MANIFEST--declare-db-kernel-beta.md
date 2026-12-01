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
  updated_at: '2026-12-01T21:57:50+00:00'
---
## Summary

Declare DB Kernel Beta

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C113',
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
 'io': {'server': {'database_api': {'transport': 'http',
                                    'socket': 'private Unix socket',
                                    'routes': {'select': 'POST /database/read',
                                               'transaction': 'POST /database/write'}}}},
 'state': {'channels': {'RUNTIME_SCRATCH': 'rw'},
           'reads': ['admitted Project database and configuration'],
           'writes': ['admitted Project database, WAL and retained result state']}}
```

## Component Contract

### Serve one admitted Project

#### Guarantee

Admit one Project and its governing binding before opening its database.
Serve its authorized SQL and Workbench operations. Reject foreign Project
bindings. Preserve committed data and retained results when publication fails.

Run alongside Current C59 while Beta is prepared and qualified. Selection and
cutover require a separate reviewed decision. AN-S-5260 and AN-S-5261 describe
the proposed boundary and realization; these Drafts do not establish parity.
