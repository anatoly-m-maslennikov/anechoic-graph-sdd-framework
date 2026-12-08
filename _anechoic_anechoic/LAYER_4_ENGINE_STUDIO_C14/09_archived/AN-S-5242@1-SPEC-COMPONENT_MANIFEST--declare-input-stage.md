---
atom_family: SPEC
atom_id: AN-S-5242
container:
  component: C14
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 1
  updated_at: '2026-11-29T02:30:53+00:00'
---
## Summary

Declare Input Stage

## Purpose

Watch Project files. Stage parsed Atom carriers and source facts for
the Realization Graph. Send bounded batches to the DB Server.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C96',
    name='Input Stage',
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'io': {'client': {'staging_batch': {'component': 'C71',
                                     'interface': 'staging_batch',
                                     'transport': 'ipc'}}},
'process': {'runtime': True,
             'layer': 2,
             'peer_access': 'peer-closed',
             'entry_points': ['atom_ingest capture and watch',
                              'Realization Graph source capture']},
'code': {'peer_access': 'peer-open'}}
```
