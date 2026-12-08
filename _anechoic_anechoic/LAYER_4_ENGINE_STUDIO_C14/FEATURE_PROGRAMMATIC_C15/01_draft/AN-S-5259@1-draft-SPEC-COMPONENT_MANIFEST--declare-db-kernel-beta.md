---
atom_family: SPEC
atom_id: AN-S-5259
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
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
    viewpoint_whitelist=['SPEC', 'DES'],
)
```

## Query-only migration

The boundary below records the existing typed publication routes during
migration. It is not the target query-only interface. Keep its controls until
the Python owner and immutable-generation reader are verified, then replace
the structured routes and grants in the same cutover. Do not expose a C115
write, transaction or projection-publication substitute.

## Component Boundaries

```python
{'process': {'runtime': True, 'layer': 0, 'peer_access': 'peer-closed',
             'entry_points': ['database_read', 'database_write']},
 'code': {'peer_access': 'peer-closed', 'imports': {'only': []}, 'exports': {}},
 'io': {'server': {'database_read': {'transport': 'http',
                                     'socket': 'private Unix socket',
                                     'routes': {'atom_basis': 'POST /database/atom-basis',
                                                'rebuild_basis': 'POST /database/rebuild-basis',
                                                'lifecycle_catalog': 'POST /database/lifecycle-catalog',
                                                'lifecycle_atom_path': 'POST /database/lifecycle-atom-path'},
                                     'excluded_callers': ['C21', 'C46']},
                   'database_write': {'transport': 'http',
                                      'socket': 'private Unix socket',
                                      'routes': {'workbench_operations': 'POST /database',
                                                 'startup_publication_stage': 'POST /database/startup-publication/stage',
                                                 'startup_publication_seal': 'POST /database/startup-publication/seal',
                                                 'startup_publication_commit': 'POST /database/startup-publication/commit',
                                                 'startup_publication_discard': 'POST /database/startup-publication/discard',
                                                 'atom_publication_stage': 'POST /database/atom-publication/stage',
                                                 'atom_publication_seal': 'POST /database/atom-publication/seal',
                                                 'atom_publication_commit': 'POST /database/atom-publication/commit',
                                                 'atom_publication_discard': 'POST /database/atom-publication/discard',
                                                 'rebuild_publication_stage': 'POST /database/rebuild-publication/stage',
                                                 'rebuild_publication_seal': 'POST /database/rebuild-publication/seal',
                                                 'rebuild_publication_commit': 'POST /database/rebuild-publication/commit',
                                                 'rebuild_publication_discard': 'POST /database/rebuild-publication/discard'},
                                      'excluded_callers': ['C21', 'C46']}},
        'client': []},
 'state': {'channels': {'RUNTIME_SCRATCH': 'rw'},
           'reads': ['admitted Project database, scoped grant and DuckPGQ extension'],
           'writes': ['admitted Project database, WAL, temporary data and retained Results']}}
```

## Component Contract

### Serve one Project database

#### Guarantee

Own one admitted Project database. Expose one DB Server API through the
`database_read` and `database_write` interfaces above. C45 and C111 are
the direct native clients. They use the C112 in-process Database Adapter
Library with their own exact Runtime binding and scoped credentials.

Admit every request against the calling Component, exact Runtime and
Project, declared interface and named operation. An import or factory
choice grants no authority. C45 may read Atom and rebuild basis and use
only its named startup, Atom, rebuild, Workbench and save grants. C111's
SELECT grant permits only the committed lifecycle catalog and exact Atom
path routes. C111 may not obtain or call a write handle.

C21 and C46 use the C116 HTTP API mediated by C45. They have no DB grant,
DB client declaration or adapter import. C115 imports and exports no
Component code and makes no outbound Component calls. C112 is an in-process
library, with no Runtime or separately granted caller identity.

These routes are the native selected profile. Native `/database/read`
and `/database/write` are denied. The separately built declared-Content
audit fixture admits `POST /database/atom-audit-basis` and scoped stage,
seal, commit and discard under `/database/atom-audit-publication`;
standalone legacy and generic SQL replay routes remain fixture-only.
Current remains the default. There is no runtime mode switch in the library.
