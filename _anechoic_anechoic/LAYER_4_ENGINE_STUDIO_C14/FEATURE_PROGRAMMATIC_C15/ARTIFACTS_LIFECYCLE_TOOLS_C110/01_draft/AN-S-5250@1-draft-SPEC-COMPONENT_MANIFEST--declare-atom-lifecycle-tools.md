---
atom_family: SPEC
atom_id: AN-S-5250
container:
  component: C110
tier: 1
context:
  template: component_manifest
  lens: SPEC
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T00:14:00+00:00'
---
## Summary

Declare Atom Lifecycle Tools

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C111',
    name='Atom Lifecycle Tools',
    layer=0,
    lens_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'code': {'imports': [],
          'exports': {'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_READER.atom_file_reader__pub.AtomFileReader': {'private': ['C91']},
                      'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.ATOM_FILE_WRITER.atom_file_writer__pub.AtomFileWriter': {'private': ['C91']},
                      'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CREATE_UPDATE_ATOM.create_update_atom__pub.create_update_atom': {'private': ['C91']},
                      'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.CHANGE_ATOM_STATUS.change_atom_status__pub.change_atom_status': {'private': ['C91']}}}}
```

## Component Contract

Create Update Atom creates, revises, copies, or edits one Draft. Change Atom Status moves one selected revision through an admitted transition and applies its replacement and containment effects.

Atom File Reader searches and reads admitted Project carriers. Atom File Writer stages and applies guarded changes and recovers interrupted moves. These L1 Adapters import only their own Package and declared libraries. The two L2 Tools import only their own Package and the exposed file Adapter entries.

The Backend supplies the L0 Database Read-only interface. Tools use it to obtain governing facts and perform all durable effects on Project files. A write receipt identifies the verified carriers and paths.
