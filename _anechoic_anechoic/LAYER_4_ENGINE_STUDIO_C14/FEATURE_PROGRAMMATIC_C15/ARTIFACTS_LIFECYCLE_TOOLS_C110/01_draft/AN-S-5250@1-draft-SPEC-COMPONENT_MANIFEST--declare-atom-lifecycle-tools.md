---
atom_family: SPEC
atom_id: AN-S-5250
container:
  component: C110
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 1
  updated_at: '2026-12-03T01:00:04+00:00'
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
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'io': {'server': {
            'current_lifecycle_descriptors': {
                'transport': 'in_process',
                'entry': 'atom_lifecycle_tools__shared.descriptors'},
            'current_lifecycle_invoke': {
                'transport': 'in_process',
                'entry': 'atom_lifecycle_tools__shared.invoke_current'}},
        'client': [{'component': 'C115', 'interface': 'database_read'}]},
 'code': {'imports': ['DATABASE_ADAPTER.read.open_read',
                      'DATABASE_ADAPTER.read.KernelReadError',
                      'DATABASE_READ_ONLY.database_reader__pub.open_project_database',
                      'DATABASE_ADAPTER.compatibility.DatabaseReader',
                      'DATABASE_READ_ONLY.database_reader__pub',
                      'tool_http_contract.tool_http_contract__shared.tool_failure',
                      'ATOM_FILE_READER.atom_file_reader__pub.AtomFileReader',
                      'ATOM_FILE_READER.atom_file_reader__pub.enclosing_carrier',
                      'ATOM_FILE_READER.atom_file_reader__pub.FAMILY_MARKERS',
                      'ATOM_FILE_READER.atom_file_reader__pub.summary_heading_end',
                      'ATOM_FILE_READER.atom_file_reader__pub.summary_line',
                      'ATOM_FILE_WRITER.atom_file_writer__pub.AtomFileWriter',
                      'ATOM_FILE_WRITER.atom_file_writer__pub.DestinationCollision',
                      'ATOM_FILE_WRITER.atom_file_writer__pub.FileChange',
                      'ATOM_FILE_WRITER.atom_file_writer__pub.renamed_status_bytes',
                      'ATOM_FILE_WRITER.project_mount_grant.require_project_grant',
                      'ATOM_FILE_WRITER.project_mount_grant.ProjectWriteGrant',
                      'ATOM_FILE_WRITER.project_mount_grant.ProjectWriteDenied',
                      'ATOM_FILE_WRITER.transaction.TRANSACTION',
                      'ATOM_FILE_WRITER.transaction',
                      'CHANGE_ATOM_STATUS.change_atom_status__pub.change_atom_status',
                      'CHANGE_ATOM_STATUS.change_atom_status__pub.run_change_status',
                      'CHANGE_ATOM_STATUS.status_policy.is_current_asset_editable',
                      'CHANGE_ATOM_STATUS.ticket_status_migration.migrate_ticket_statuses',
                      'CREATE_UPDATE_ATOM.create_update_atom__pub.create_update_atom',
                      'CREATE_UPDATE_ATOM.create_update_atom__pub.run_create_update',
                      'CREATE_UPDATE_ATOM.create_update_atom__pub.StaleDraft',
                      'atom_lifecycle_tools__shared',
                      'lifecycle_compat.CHANGE',
                      'lifecycle_compat.CREATE',
                      'lifecycle_compat.compatibility_receipt',
                      'lifecycle_compat.translate',
                      'runtime_contracts.runtime_contracts__shared.open_serialized_model_binding',
                      'runtime_settings_CS7__public.atom_lifecycle_read_mode'],
          'exports': {
              'ATOM_FILE_READER.atom_file_reader__pub.AtomFileReader': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'ATOM_FILE_READER.atom_file_reader__pub.enclosing_carrier': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM']},
              'ATOM_FILE_READER.atom_file_reader__pub.FAMILY_MARKERS': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM']},
              'ATOM_FILE_READER.atom_file_reader__pub.summary_heading_end': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM']},
              'ATOM_FILE_READER.atom_file_reader__pub.summary_line': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM']},
              'ATOM_FILE_WRITER.atom_file_writer__pub.AtomFileWriter': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'ATOM_FILE_WRITER.atom_file_writer__pub.DestinationCollision': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS']},
              'ATOM_FILE_WRITER.atom_file_writer__pub.FileChange': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'ATOM_FILE_WRITER.atom_file_writer__pub.renamed_status_bytes': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS']},
              'ATOM_FILE_WRITER.project_mount_grant.require_project_grant': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CHANGE_ATOM_STATUS', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM']},
              'ATOM_FILE_WRITER.project_mount_grant.ProjectWriteGrant': {'private': ['parent', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'ATOM_FILE_WRITER.project_mount_grant.ProjectWriteDenied': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'ATOM_FILE_WRITER.transaction.TRANSACTION': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'ATOM_FILE_WRITER.transaction': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'CHANGE_ATOM_STATUS.change_atom_status__pub.change_atom_status': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'CHANGE_ATOM_STATUS.change_atom_status__pub.run_change_status': {'private': ['parent']},
              'CHANGE_ATOM_STATUS.status_policy.is_current_asset_editable': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/CREATE_UPDATE_ATOM']},
              'CHANGE_ATOM_STATUS.ticket_status_migration.migrate_ticket_statuses': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'CREATE_UPDATE_ATOM.create_update_atom__pub.create_update_atom': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'CREATE_UPDATE_ATOM.create_update_atom__pub.run_create_update': {'private': ['parent']},
              'CREATE_UPDATE_ATOM.create_update_atom__pub.StaleDraft': {'private': ['parent']},
              'atom_lifecycle_tools__shared': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'lifecycle_compat.CHANGE': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'lifecycle_compat.CREATE': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'lifecycle_compat.compatibility_receipt': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'lifecycle_compat.translate': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ARTIFACTS_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS/ATOM_LIFECYCLE_TOOLS__tests']},
              'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.descriptors': {'private': ['C45', 'C91', 'C116', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/providers']},
              'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.invoke': {'private': ['C45', 'C91', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution']},
              'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.invoke_sync': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution']},
              'FEATURE_PROGRAMMATIC.ARTIFACTS_LIFECYCLE_TOOLS.ATOM_LIFECYCLE_TOOLS.atom_lifecycle_tools__shared.invoke_current': {'private': ['C116']}}}}
```

## Component Contract

Provide a host-neutral in-process Tool library. C116 uses the declared
Current descriptor and invocation interfaces. It holds C45's private
lifecycle lease during a Current invocation. In selected mode, the C45
Project Backend invokes the library locally with C111's own catalog-only
credential. C111 owns legacy argument translation and the C75 validation
call.

Create Update Atom creates, revises, copies, or edits one Draft. Change Atom Status moves one selected revision through an admitted transition and applies its replacement and containment effects.

Atom File Reader searches and reads admitted Project carriers. Atom File Writer stages and applies guarded changes and recovers interrupted moves. These L1 Adapters import only their own Package and declared libraries. Both L2 Tools import the L1 Atom File Reader and Atom File Writer directly.

Use the Current catalog compatibility entry for Current calls. In selected
mode, use the declared C112 read entry with the exact Runtime and Project
binding and C111's own SELECT credential. The selected catalog reads cover
only the committed lifecycle catalog and exact Atom paths. It validates file changes
through the existing guard. A source receipt identifies verified carriers
and paths. Projection publication has a separate receipt.
