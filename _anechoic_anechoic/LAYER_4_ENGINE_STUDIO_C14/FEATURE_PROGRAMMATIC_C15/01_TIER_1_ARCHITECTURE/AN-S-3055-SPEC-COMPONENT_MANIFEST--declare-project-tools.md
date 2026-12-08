---
atom_family: SPEC
atom_id: AN-S-3055
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3055@47
state:
  status: "active"
  version: 48
  updated_at: "2026-12-02T13:01:00.000000+00:00"
---
## Summary

Declare PROJECT_TOOLS

## Purpose

Own Studio's Dev E2E and packaged canary drivers, Project maintenance tools,
and test support. Serve canary requests from C96.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C19',
    name='PROJECT_TOOLS',
    layer=6,
    viewpoint_whitelist=['DES', 'DevOps', 'QA', 'SWD'],
)
```

## Component Boundaries

```python
{'code': {'exports': {'header_migration.header_migration__shared.adjust_status': {'private': ['parent']},
                      'header_migration.header_migration__shared.admitted': {'private': ['parent']},
                      'header_migration.header_migration__shared.carrier_destination': {'private': ['parent']},
                      'header_migration.header_migration__shared.convert_tier': {'private': ['parent']},
                      'header_migration.header_migration__shared.timestamp_fallback': {'private': ['parent']},
                      'release_image._release_canary': {'private': ['parent',
                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release',
                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/dev_e2e',
                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/image']},
                      'release_image._release_canary.verify_candidate_image': {'private': ['parent',
                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner']},
                      'release_image.dev_e2e._dev_canary_host': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/dev_e2e']},
                      'release_image.dev_e2e.dev_e2e__shared.check_api': {'private': ['parent']},
                      'release_image.dev_e2e.dev_e2e__shared.dev_canary_progress': {'private': ['parent',
                                                                                                'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/dev_e2e']},
                      'release_image.dev_e2e.dev_e2e__shared.exercise_lifecycle': {'private': ['parent']},
                      'release_image.dev_e2e.dev_e2e__shared.exercise_queries': {'private': ['parent']},
                      'release_image.dev_e2e.dev_e2e__shared.host_canary': {'private': ['parent']},
                      'release_image.dev_e2e.dev_e2e__shared.prepare_browser': {'private': ['parent',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/dev_e2e']},
                      'release_image.dev_e2e.dev_e2e__shared.run_browser': {'private': ['parent',
                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/dev_e2e']},
                      'release_image.dev_e2e.dev_e2e__shared.seed_editable_drafts': {'private': ['parent']},
                      'release_image.release_image__shared': {'private': ['parent',
                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/suite']},
                      'release_image.release_image__shared.IMAGE_DEADLINES': {'private': ['parent',
                                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner']},
                      'release_image.release_image__shared.image_deadline_mode': {'private': ['parent',
                                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner']},
                      'release_image.release_image__shared.image_timeout': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/image']},
                      'release_image.release_image__shared.run_dev_canary': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner',
                                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/dev_e2e']},
                      'test_package_access.test_package_access__shared': {'private': ['parent']},
                      'FEATURE_PROJECT_TOOLS__shared.prune_private_tmp': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/functional_tools']}},
          'imports': ['FEATURE_MCP.docker.docker__shared.ImageManager',
                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/test_support',
                      'release_image._release_canary',
                      'release_image._release_canary.verify_candidate_image',
                      'release_image.release_image__shared',
                      'release_image.dev_e2e._dev_canary_host',
                      'release_image.dev_e2e.dev_e2e__shared.check_api',
                      'release_image.dev_e2e.dev_e2e__shared.dev_canary_progress',
                      'release_image.dev_e2e.dev_e2e__shared.exercise_lifecycle',
                      'release_image.dev_e2e.dev_e2e__shared.exercise_queries',
                      'release_image.dev_e2e.dev_e2e__shared.host_canary',
                      'release_image.dev_e2e.dev_e2e__shared.prepare_browser',
                      'release_image.dev_e2e.dev_e2e__shared.run_browser',
                      'release_image.dev_e2e.dev_e2e__shared.seed_editable_drafts',
                      'release_image.release_image__shared.IMAGE_DEADLINES',
                      'release_image.release_image__shared.run_dev_canary',
                      'release_image.release_image__shared.image_deadline_mode',
                      'test_support.scope_declaration_render__pub.render_scope_declaration',
                      'test_support.scope_declaration_test_support__pub.write_scope_unit_declarations',
                      'FEATURE_TOOLS__shared.discover_native_project',
                      'FEATURE_TOOLS__shared.is_native_control_name',
                      'ADAPTERS_C30__shared.parse_structure',
                      'ADAPTERS_C30__shared.realization_component_paths',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.load_native_model',
                      'ADAPTERS_C30__shared.owned_temporary_root',
                      'ADAPTERS_C30__shared.read_scope_unit_declarations',
                      'ADAPTERS_C30__shared.capture_native',
                      'ADAPTERS_C30__shared.active_spec_directories',
                      'carrier_syntax__pub.parse_carrier_syntax',
                      'ADAPTERS_C30__shared.project_goal_filename',
                      'model_host_CS2__shared.reviewed_native_model',
                      'FEATURE_GROUP_SINGLE_ACTIONS_C31.ATOM_LIFECYCLE_C35.NATIVE_LIFECYCLE.NATIVE_LIFECYCLE__shared.bind_status_specifications',
                      'ADAPTERS_C30__shared.canonical_native_header',
                      'ADAPTERS_C30__shared.native_header_view',
                      'ADAPTERS_C30__shared.ARCHIVE_DIRECTORY',
                      'ADAPTERS_C30__shared.COMPLETE_DIRECTORY',
                      'ADAPTERS_C30__shared.DRAFT_DIRECTORY',
                      'ADAPTERS_C30__shared.PROJECT_CONFIG_DIRECTORY',
                      'ADAPTERS_C30__shared.READY_DIRECTORY',
                      'ADAPTERS_C30__shared.TICKET_DIRECTORY',
                      'ADAPTERS_C30__shared.native_ticket_asset',
                      'ADAPTERS_C30__shared.spec_viewpoint_directories',
                      'test_package_access.test_package_access__shared',
                      'header_migration.header_migration__shared.adjust_status',
                      'header_migration.header_migration__shared.carrier_destination',
                      'header_migration.header_migration__shared.convert_tier',
                      'header_migration.header_migration__shared.timestamp_fallback',
                      'header_migration.header_migration__shared.admitted',
                      'realization_contracts.realization_sources__shared._file_language',
                      'carriers.header.header__shared.canonical_native_header',
                      'carriers.header.header__shared.native_carrier_path',
                      'carriers.header.header__shared.native_header_view',
                      'carriers.header.header__shared.ARCHIVE_DIRECTORY',
                      'carriers.header.header__shared.COMPLETE_DIRECTORY',
                      'carriers.header.header__shared.DRAFT_DIRECTORY',
                      'carriers.header.header__shared.PROJECT_CONFIG_DIRECTORY',
                      'carriers.header.header__shared.TICKET_DIRECTORY',
                      'structure.structure__shared.parse_structure',
                      'structure.structure__shared.realization_component_paths',
                      'settings.project.project__shared.owned_temporary_root',
                      'settings.project.project__shared.PROJECT_DATABASE',
                      'carriers.header.header__shared.native_ticket_asset',
                      'carriers.header.header__shared.READY_DIRECTORY',
                      'carriers.header.header__shared.active_spec_directories',
                      'carriers.header.header__shared.spec_viewpoint_directories',
                      'sources.inventory.inventory__shared.capture_native',
                      'carriers.header.header__shared.project_goal_filename',
                      'structure.scope.units.units__shared.read_scope_unit_declarations',
                      'PROJECT_SUPPORT.PROJECT_SELECTION.PROJECT_SELECTION__shared.discover_native_project',
                      'PROJECT_SUPPORT.PROJECT_SELECTION.PROJECT_SELECTION__shared.is_native_control_name',
                      'release_image.release_image__shared.image_timeout',
                      'settings.selection.selection__shared.discover_native_project',
                      'runtime_contracts.runtime_contracts__shared.formal_spec_request',
                      'runtime_contracts.runtime_contracts__shared.AdmissionClient',
                      'settings.selection.selection__shared.is_native_control_name',
                      'settings.project.native_workflow_definition__pub.bind_status_specifications',
                      'FEATURE_PROJECT_TOOLS__shared.prune_private_tmp']},
 'io': {'client': [{'component': 'C63', 'interface': 'test_packaged_image_identity'},
                   {'component': 'C21', 'interface': 'host_mcp'},
                   {'component': 'C116', 'interface': 'workbench_http'},
                   {'component': 'C116', 'interface': 'current_openapi_export',
                    'transport': 'cli'},
                   {'component': 'C21', 'interface': 'project_mcp'},
                   {'component': 'C53', 'interface': 'project_admission'},
                   {'component': 'C75',
                    'interface': 'formal_verification',
                    'transport': 'json_lines'}],
        'server': {'test_canary': {'transport': 'cli',
                                   'runner': 'uv',
                                   'path': 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/release_image/canary__pub.py'}}},
 'process': {'runtime': True,
             'layer': 6,
             'peer_access': 'peer-open',
             'entry_points': ['test_canary']},
 'state': {'reads': ['Project inputs and exact image canary requests'],
           'writes': ['disposable canary Projects and process state']}}
```

## Component Contract

Serve the C96 Test Gate canary request in a Studio process. Use the admitted
Project and exact candidate input. Return the canary outcome and evidence.


For the candidate canary, read the packaged OpenAPI document from the
container after confirming its immutable image ID. Require the Current
Tool REST operations. Compare the document with the API Backend export
from the selected build source. Report the document digest and image ID
before admitting canary success.
