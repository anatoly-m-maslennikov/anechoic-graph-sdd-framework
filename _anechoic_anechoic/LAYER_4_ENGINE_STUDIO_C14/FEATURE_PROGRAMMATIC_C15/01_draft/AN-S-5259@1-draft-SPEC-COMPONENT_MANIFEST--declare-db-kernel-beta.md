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
{'process': {'runtime': True, 'layer': 0, 'peer_access': 'peer-closed',
             'entry_points': ['database_read', 'database_write']},
 'code': {'peer_access': 'peer-closed', 'imports': {'only': []}, 'exports': {}},
 'io': {'server': {'database_read': {'transport': 'http',
                                     'socket': 'private Unix socket',
                                     'routes': {'select': 'POST /database/read'},
                                     'excluded_callers': ['C21', 'C46']},
                   'database_write': {'transport': 'http',
                                      'socket': 'private Unix socket',
                                      'routes': {'transaction': 'POST /database/write',
                                                 'operation': 'POST /database',
                                                 'startup_publication': 'POST /database/startup-publication',
                                                 'atom_publication': 'POST /database/atom-publication',
                                                 'rebuild_publication': 'POST /database/rebuild-publication'},
                                      'excluded_callers': ['C21', 'C46']}},
        'client': []},
 'state': {'channels': {'RUNTIME_SCRATCH': 'rw'},
           'reads': ['admitted Project database, scoped grant and DuckPGQ extension'],
           'writes': ['admitted Project database, WAL, temporary data and retained Results']}}
```

## Component Contract

### Serve one Project database

#### Guarantee

Own one admitted Project database. Provide RO and RW SQL services to
authorized non-frontend Components through the corresponding DB adapter
library. Require a declared client interface and a grant for the Project
and operation. Treat the caller as the Component that uses the library.

MCP (C21) and the IWE Console frontend (C46) may call the API Backend. They must not
import the DB adapters for database access, receive a DB grant, or call
either DB interface. The IWE Backend (C45) can use the same admission
rules as any other non-frontend Component.

Import no other Component and export no code symbols. Make no outbound
Component calls. RO and RW are in-process libraries. They have no Runtime,
entry point, server, or separately granted caller identity.

The scoped server validates each Project grant before it dispatches a request.
The disposable Beta selection admits C111 for catalog SELECT and C45 for the
granted Workbench operations. Studio keeps Current selected by default.
