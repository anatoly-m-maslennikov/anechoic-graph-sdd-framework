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
  status: archived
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
{'code': {'imports': ['C112',
                      'CS7',
                      'tool_http_contract.tool_http_contract__shared.tool_failure',
                      'runtime_contracts.model_runtime_client',
                      'runtime_contracts.model_runtime_client.open_serialized_model_binding'],
          'exports': {'atom_lifecycle_tools__shared.invoke': {'private': ['C45',
                                                                          'C91',
                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests',
                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_MIXER_beta_C91',
                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/providers']},
                      'atom_lifecycle_tools__shared.descriptors': {'private': ['C45',
                                                                               'C91',
                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/API_MIXER_beta_C91',
                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/providers']},
                      'atom_lifecycle_tools__shared': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
                      'ATOM_FILE_READER.atom_file_reader__pub.AtomFileReader': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
                      'CHANGE_ATOM_STATUS.change_atom_status__pub.run_change_status': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS']},
                      'CREATE_UPDATE_ATOM.create_update_atom__pub.StaleDraft': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS']},
                      'CREATE_UPDATE_ATOM.create_update_atom__pub.run_create_update': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS']},
                      'ATOM_FILE_READER.atom_file_reader__pub.summary_line': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM',
                                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS']},
                      'ATOM_FILE_WRITER.atom_file_writer__pub.FileChange': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM',
                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS']},
                      'ATOM_FILE_READER.atom_file_reader__pub.FAMILY_MARKERS': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM']},
                      'ATOM_FILE_READER.atom_file_reader__pub.enclosing_carrier': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM',
                                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS']},
                      'ATOM_FILE_READER.atom_file_reader__pub.summary_heading_end': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM']},
                      'ATOM_FILE_WRITER.atom_file_writer__pub.AtomFileWriter': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
                      'ATOM_FILE_WRITER.atom_file_writer__pub.renamed_status_bytes': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS']},
                      'ATOM_FILE_WRITER.atom_file_writer__pub.DestinationCollision': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS']},
                      'CHANGE_ATOM_STATUS.change_atom_status__pub.change_atom_status': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
                      'CREATE_UPDATE_ATOM.create_update_atom__pub.create_update_atom': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']}}}}
```

## Component Contract

Provide one Tool dispatch entry for the Current and Beta Backend. It owns direct request admission and the C75 validation call.

Create Update Atom creates, revises, copies, or edits one Draft. It also edits a Current Ticket Asset's Content in place when the caller supplies the exact revision. Change Atom Status moves one selected revision through an admitted transition and applies its replacement and containment effects.

Atom File Reader searches and reads admitted Project carriers. Atom File Writer stages and applies guarded changes and recovers interrupted moves. These L1 Adapters import only their own Package and declared libraries. Both L2 Tools import the L1 Atom File Reader and Atom File Writer directly.

Both Tools also import the Programmatic L0 Database Read-only Library directly. The Backend supplies the Project and Kernel binding. The Tools read governing facts from the Library and apply all durable effects to Project files. A write receipt identifies the verified carriers and paths.
