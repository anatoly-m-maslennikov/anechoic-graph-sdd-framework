---
atom_family: SPEC
atom_id: AN-S-5250
container:
  component: C110
tier: 1
context:
  template: component_manifest
  lens: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5250@3
state:
  status: active
  version: 4
  updated_at: '2026-12-01T16:56:36+00:00'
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
                      'tool_http_contract.tool_http_contract__shared.tool_failure'],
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

Create Update Atom accepts authored Header fields, Summary, Content, and
Relation changes. An empty ID creates a Draft. An ID selects a source
for revision or copy. An exact Draft reference allows an in-place edit.
An exact Current Ticket Asset reference allows an in-place Content edit.
A caller can supply the expected Updated At for either edit.

Change Atom Status accepts a reference, an optional Version, and a target
Status. Both Tools use AN-S-5255 to select a source revision. A bare
ID can select a revision in any Status. With multiple matches, prefer
Active, then Ready for SPEC or In Queue for TKT. A Version limits the
search to that Version in any Status. Return an ambiguity error when
the selector leaves more than one match.

Each successful call returns the saved exact reference, filename, and
path after readback, with the internal Revision binding under AN-S-5255.
Status changes report verified effects. If Archive needs a different
Version, return both references and their internal bindings. Publication
starts pending and is confirmed separately by the projection.

## Responsibility Boundaries

The Backend selects the active Project and passes its Project prefix
to the shared entry. The prefix is the Project ID. The entry resolves it
against the admitted Projects in the runtime to obtain the filesystem
roots and Kernel connection. A missing, unknown, or ambiguous prefix
returns an error. The Tool uses that Project for the full operation.
The shared entry owns the public input and result envelopes and uses
the global runtime settings.

Each Tool owns validation. Each Tool imports its own Package and uses
only the File Reader, File Writer, and Database Read-only Adapter for
access outside that Package within Anechoic. Each Adapter imports only
its own Anechoic Package. Declared third-party libraries and the Python
standard library are permitted.

The Formal Model Engine compiles schemas, Allowed Transitions, and
Transition Workflows from Manifests and Project Config Atoms. It
publishes them together in one database generation. The Tools use the pinned Project generation for validation and
may cache its schemas by Project prefix and generation. The Tools require no
Formal Model Engine call during an operation.

The File Reader owns file lookup and readback. The File Writer owns the
Project write guard, guarded changes, and interrupted-write recovery.
The Tools send no database writes.
