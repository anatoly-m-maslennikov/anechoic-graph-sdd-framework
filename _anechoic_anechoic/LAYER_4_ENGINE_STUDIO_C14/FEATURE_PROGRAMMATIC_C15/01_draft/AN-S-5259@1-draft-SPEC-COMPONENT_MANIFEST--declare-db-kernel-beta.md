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
{'process': {'runtime': False},
 'code': {'peer_access': 'peer-closed', 'imports': {'only': []}, 'exports': {}},
 'io': {'server': {}, 'client': []},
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
launch or call this process. The executable is a test-owned OS process, not
an admitted Model Runtime or server interface. Studio does not launch or
select it. Current remains selected.

Project and Model admission, integration, selection, and cutover require
separate authorization and are not established by these Drafts.
