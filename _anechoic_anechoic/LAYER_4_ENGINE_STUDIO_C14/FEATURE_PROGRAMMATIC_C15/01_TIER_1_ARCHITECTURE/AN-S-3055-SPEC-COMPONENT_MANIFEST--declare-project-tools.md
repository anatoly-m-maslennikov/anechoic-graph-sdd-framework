---
atom_family: SPEC
atom_id: AN-S-3055
container:
  component: C15
tier: 1
context:
  template: component_manifest
  lens: SPEC
state:
  status: "active"
  version: 44
  updated_at: "2026-11-30T15:30:54.581209+00:00"
---
## Summary

Declare PROJECT_TOOLS

## Purpose

Run the Project Test Suite and release canaries. C19 owns test
selection, child test processes, reports, and disposable fixture
state. Use the declared Runtime interfaces for analysis, admission,
and MCP checks.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C19',
    layer=6,
    name='PROJECT_TOOLS',
    lens_whitelist=['DES', 'DevOps', 'QA', 'SWD'],
)
```

## Component Boundaries

```python
{'code': {'exports': {
                      'FEATURE_PROJECT_TOOLS__tests.full_suite_cases': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/suite']},
                      'FEATURE_PROJECT_TOOLS__tests.full_suite_test_support.assert_build_call': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/suite']},
                      'FEATURE_PROJECT_TOOLS__tests.full_suite_test_support.interrupt_when_queued': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/suite']},
                      'functional_history.select_fast': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                                     'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/functional_tools']},
                      'functional_suite.WORKBENCH': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner']},
                      'functional_suite.valid_test_request': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner']},
                      'header_migration.header_migration__shared.adjust_status': {'private': ['parent']},
                      'header_migration.header_migration__shared.admitted': {'private': ['parent']},
                      'header_migration.header_migration__shared.carrier_destination': {'private': ['parent']},
                      'header_migration.header_migration__shared.convert_tier': {'private': ['parent']},
                      'header_migration.header_migration__shared.timestamp_fallback': {'private': ['parent']},
                      'language_checks.language_checks__shared': {'private': ['parent']},
                      'language_checks.python_boundaries': {'private': ['parent']},
                      'language_checks.python_bytecode': {'private': ['parent']},
                      'language_checks.python_bytecode.check': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'language_checks.python_bytecode.python_findings': {'private': ['parent',
                                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'language_checks.python_bytecode.shell_findings': {'private': ['parent',
                                                                                     'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'language_checks.python_bytecode.unsafe': {'private': ['parent',
                                                                             'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'language_checks.python_bytecode.yaml_findings': {'private': ['parent',
                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'language_checks.python_launch_policy': {'private': ['C19']},
                      'release_image._release_canary': {'private': ['parent']},
                      'release_image._release_canary.verify_candidate_image': {'private': ['parent',
                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner']},
                      'release_image.dev_e2e.dev_e2e__shared.check_api': {'private': ['parent']},
                      'release_image.dev_e2e.dev_e2e__shared.dev_canary_progress': {'private': ['parent', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/dev_e2e']},
                      'release_image.dev_e2e.dev_e2e__shared.exercise_lifecycle': {'private': ['parent']},
                      'release_image.dev_e2e.dev_e2e__shared.exercise_queries': {'private': ['parent']},
                      'release_image.dev_e2e.dev_e2e__shared.host_canary': {'private': ['parent']},
                      'release_image.dev_e2e.dev_e2e__shared.prepare_browser': {'private': ['parent', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/dev_e2e']},
                      'release_image.dev_e2e.dev_e2e__shared.run_browser': {'private': ['parent', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/dev_e2e']},
                      'release_image.dev_e2e.dev_e2e__shared.seed_editable_drafts': {'private': ['parent']},
                      'release_image.release_image__shared': {'private': ['parent',
                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/suite']},
                      'release_image.release_image__shared.APP': {'private': ['parent',
                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/suite']},
                      'release_image.release_image__shared.IMAGE_DEADLINES': {'private': ['parent',
                                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner']},
                      'release_image.release_image__shared.candidate_test_image': {'private': ['parent']},
                      'release_image.release_image__shared.current_code_test_image': {'private': ['parent']},
                      'release_image.release_image__shared.image_deadline_mode': {'private': ['parent',
                                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner']},
                      'release_image.release_image__shared.image_timeout': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/image']},
                      'release_image.release_image__shared.run_dev_canary': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/dev_e2e']},
                      'source_folders.folder_findings': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/source_inventory']},
                      'source_inventory.source_inventory__shared': {'private': ['parent',
                                                                                'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/language_checks',
                                                                                'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'source_inventory.source_inventory__shared.CODE_ROOTS': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/language_checks']},
                      'source_inventory.source_inventory__shared.FRONTEND': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/language_checks']},
                      'source_inventory.source_inventory__shared.GENERATED_STATE_DIRECTORIES': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/language_checks']},
                      'source_inventory.source_inventory__shared.ROOT': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/language_checks']},
                      'source_inventory.source_inventory__shared.repository_paths': {'private': ['parent',
                                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/language_checks']},
                      'source_inventory.source_line_length': {'private': ['parent',
                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'source_inventory.source_sizes': {'private': ['parent',
                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'source_inventory.source_sizes.check_functions': {'private': ['parent',
                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'source_inventory.source_sizes.check_module': {'private': ['parent',
                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'source_inventory.source_sizes.python_functions': {'private': ['parent',
                                                                                     'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'source_inventory.source_sizes.web_functions': {'private': ['parent',
                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'source_inventory.source_timeouts._violations': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'source_inventory.source_timeouts.check': {'private': ['C19']},
                      'source_sizes': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'static_checks.CODE_ROOTS': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner']},
                      'suite_cli.run_phase': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/functional_tools']},
                      'suite_config.load_suite_config': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/language_checks',
                                                                     'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/source_inventory',
                                                                     'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/suite_runner']},
                      'suite_report.suite_report': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                                'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/functional_tools']},
                      'suite_runner._suite_runner_inputs.CHILD': {'private': ['parent']},
                      'suite_runner._suite_runner_inputs._module_command': {'private': ['parent']},
                      'suite_runner._suite_runner_inputs._module_environment': {'private': ['parent']},
                      'suite_runner._suite_runner_inputs._report_scope': {'private': ['parent']},
                      'suite_runner._suite_runner_inputs._suite_parser': {'private': ['parent']},
                      'suite_runner._suite_runner_inputs.discover_test_modules': {'private': ['parent']},
                      'suite_runner._suite_runner_module.discover_selected': {'private': ['parent']},
                      'suite_runner._suite_runner_module.finish_suite': {'private': ['parent']},
                      'suite_runner._suite_runner_module.run_module': {'private': ['parent']},
                      'suite_runner._suite_runner_module.schedule_modules': {'private': ['parent']},
                      'suite_runner.functional_history.select_fast': {'private': ['parent',
                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/functional_tools']},
                      'suite_runner.suite_preflight': {'private': ['parent',
                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/unit']},
                      'suite_runner.suite_preflight.run_preflight': {'private': ['parent']},
                      'suite_runner.suite_report.record_module': {'private': ['parent']},
                      'suite_runner.suite_report.suite_report': {'private': ['parent',
                                                                             'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/functional_tools']},
                      'suite_runner.suite_runner__shared.check_suite_coverage': {'private': ['parent']},
                      'suite_runner.suite_runner__shared.run_phase': {'private': ['parent',
                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/functional_tools']},
                      'test_package_access.test_package_access__shared': {'private': ['parent']},
                      'test_suite__pub': 'public',
                      'test_suite__shared': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/unit',
                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/suite',
                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/functional_tools',
                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release']},
                      'test_suite__shared.APP': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                             'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/suite']},
                      'test_suite__shared.CODE_ROOTS': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'test_suite__shared._release_canary': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/unit',
                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release',
                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/image',
                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/release/dev_e2e']},
                      'test_suite__shared._test_phase': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                                     'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/functional_tools']},
                      'test_suite__shared.check_functions': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'test_suite__shared.check_module': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'test_suite__shared.full_suite_docker': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/suite']},
                      'test_suite__shared.prune_private_tmp': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests',
                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/functional_tools']},
                      'test_suite__shared.python_findings': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'test_suite__shared.python_functions': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'test_suite__shared.run_full_suite': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static',
                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'test_suite__shared.shell_findings': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'test_suite__shared.source_comments': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'test_suite__shared.source_line_length': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'test_suite__shared.static_checks': {'private': [
                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static',
                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout',
                      ]},
                      'test_suite__shared.suite_preflight': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/unit']},
                      'test_suite__shared.unsafe': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      'test_suite__shared.web_functions': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static/source_layout']},
                      'test_suite__shared.yaml_findings': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/FEATURE_PROJECT_TOOLS__tests/static']},
                      },
          'imports': ['FEATURE_MCP.docker.docker__shared.ImageManager',
                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/test_support',
                      'source_inventory.source_timeouts.check', 'source_inventory.source_timeouts._violations', 'release_image._release_canary',
                      'release_image._release_canary.verify_candidate_image',
                      'release_image.release_image__shared',
                      'release_image.release_image__shared.APP',
                      'release_image.dev_e2e.dev_e2e__shared.check_api',
                      'release_image.dev_e2e.dev_e2e__shared.dev_canary_progress',
                      'release_image.dev_e2e.dev_e2e__shared.exercise_lifecycle',
                      'release_image.dev_e2e.dev_e2e__shared.exercise_queries',
                      'release_image.dev_e2e.dev_e2e__shared.host_canary',
                      'release_image.dev_e2e.dev_e2e__shared.prepare_browser',
                      'release_image.dev_e2e.dev_e2e__shared.run_browser',
                      'release_image.dev_e2e.dev_e2e__shared.seed_editable_drafts',
                      'release_image.release_image__shared.IMAGE_DEADLINES',
                      'release_image.release_image__shared.candidate_test_image',
                      'release_image.release_image__shared.run_dev_canary',
                      'release_image.release_image__shared.current_code_test_image',
                      'release_image.release_image__shared.image_deadline_mode',
                      'source_sizes',
                      'FEATURE_PROJECT_TOOLS__tests.full_suite_test_support.assert_build_call',
                      'FEATURE_PROJECT_TOOLS__tests.full_suite_test_support.interrupt_when_queued',
                      'FEATURE_PROJECT_TOOLS__tests.full_suite_cases',
                      'test_support.scope_declaration_render__pub.render_scope_declaration',
                      'test_support.scope_declaration_test_support__pub.write_scope_unit_declarations',
                      'FEATURE_TOOLS__shared.discover_native_project',
                      'FEATURE_TOOLS__shared.is_native_control_name',
                      'ADAPTERS_C30__shared.parse_structure',
                      'ADAPTERS_C30__shared.realization_component_paths',
                      'FEATURE_FORMAL_MODEL_GENERATOR__shared.load_native_model',
                      'functional_history.select_fast',
                      'suite_cli.run_phase',
                      'suite_report.suite_report',
                      'test_suite__shared.source_comments',
                      'test_suite__shared._test_phase',
                      'test_suite__shared.suite_preflight',
                      'ADAPTERS_C30__shared.owned_temporary_root',
                      'ADAPTERS_C30__shared.read_scope_unit_declarations',
                      'ADAPTERS_C30__shared.capture_native',
                      'ADAPTERS_C30__shared.active_spec_directories',
                      'carrier_syntax__pub.parse_carrier_syntax',
                      'test_suite__shared.APP',
                      'test_suite__shared._release_canary',
                      'test_suite__shared.full_suite_docker',
                      'test_suite__shared.prune_private_tmp',
                      'test_suite__shared.source_line_length',
                      'test_suite__shared.python_findings',
                      'test_suite__shared.shell_findings',
                      'test_suite__shared.unsafe',
                      'test_suite__shared.yaml_findings',
                      'test_suite__shared.check_functions',
                      'test_suite__shared.check_module',
                      'test_suite__shared.python_functions',
                      'test_suite__shared.web_functions',
                      'test_suite__shared',
                      'test_suite__shared.static_checks',
                      'ADAPTERS_C30__shared.project_goal_filename',
                      'test_suite__shared.CODE_ROOTS',
                      'test_suite__shared.run_full_suite',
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
                      'ADAPTERS_C30__shared.spec_lens_directories',
                      'language_checks.python_boundaries',
                      'language_checks.python_bytecode',
                      'language_checks.language_checks__shared',
                      'test_package_access.test_package_access__shared',
                      'source_inventory.source_line_length',
                      'source_inventory.source_sizes',
                      'source_inventory.source_inventory__shared',
                      'suite_runner.suite_preflight',
                      'language_checks.python_bytecode.check',
                      'language_checks.python_bytecode.python_findings',
                      'language_checks.python_bytecode.shell_findings',
                      'language_checks.python_bytecode.unsafe',
                      'language_checks.python_bytecode.yaml_findings',
                      'source_inventory.source_sizes.check_functions',
                      'source_inventory.source_sizes.check_module',
                      'source_inventory.source_sizes.python_functions',
                      'source_inventory.source_sizes.web_functions',
                      'suite_runner.suite_runner__shared.run_phase',
                      'suite_runner.suite_runner__shared.check_suite_coverage',
                      'suite_runner.suite_preflight.run_preflight',
                      'suite_runner.suite_report.record_module',
                      'suite_runner.suite_report.suite_report',
                      'suite_runner._suite_runner_module.discover_selected',
                      'suite_runner._suite_runner_module.finish_suite',
                      'suite_runner._suite_runner_module.run_module',
                      'suite_runner._suite_runner_module.schedule_modules',
                      'suite_runner._suite_runner_inputs.CHILD',
                      'suite_runner._suite_runner_inputs._suite_parser',
                      'suite_runner._suite_runner_inputs._module_command',
                      'suite_runner._suite_runner_inputs._module_environment',
                      'suite_runner._suite_runner_inputs._report_scope',
                      'suite_runner._suite_runner_inputs.discover_test_modules',
                      'suite_runner.functional_history.select_fast',
                      'source_inventory.source_inventory__shared.repository_paths',
                      'source_inventory.source_inventory__shared.CODE_ROOTS',
                      'source_inventory.source_inventory__shared.GENERATED_STATE_DIRECTORIES',
                      'suite_config.load_suite_config',
                      'source_inventory.source_inventory__shared.FRONTEND',
                      'source_inventory.source_inventory__shared.ROOT',
                      'source_folders.folder_findings',
                      'functional_suite.valid_test_request',
                      'static_checks.CODE_ROOTS',
                      'functional_suite.WORKBENCH',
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
                      'carriers.header.header__shared.spec_lens_directories',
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
                      'language_checks.python_launch_policy',
                      'settings.project.native_workflow_definition__pub.bind_status_specifications']},
 'io': {'client': [{'component': 'C46', 'interface': 'source_function_sizes'},
                   {'component': 'C46', 'interface': 'source_imports'},
                   {'component': 'C61', 'interface': 'import_ownership'},
                   {'component': 'C59', 'interface': 'state_lint'},
                   {'component': 'C63', 'interface': 'test_packaged_image_identity'},
                   {'component': 'C21', 'interface': 'host_mcp'},
                   {'component': 'C21', 'interface': 'workbench_http'},
                   {'component': 'C21', 'interface': 'project_mcp'},
                   {'component': 'C53', 'interface': 'project_admission'},
                   {'component': 'C21', 'interface': 'candidate_test_image_build'},
                   {'component': 'C21', 'interface': 'candidate_test_image_cleanup'},
                   {'component': 'C75', 'interface': 'formal_verification', 'transport': 'json_lines'}],
        'server': {'test_suite': {'transport': 'cli',
                                  'runner': 'uv',
                                  'path': 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_PROJECT_TOOLS/test_suite__pub.py'}}},
 'process': {'runtime': True, 'layer': 6, 'peer_access': 'peer-open',
             'entry_points': ['test_suite']},
 'state': {'reads': ['Project sources, admitted structure, and suite configuration',
                     'test module outcomes and canary health receipts'],
           'writes': ['suite reports and functional test history',
                      'disposable test Projects and process state']}}
```

## Component Contract

### Run the Project Test Suite

#### Guarantee

Given a Project root and an optional selection of source test Modules,
run the discovered or selected tests in fresh Python interpreters.
Report each Module's result and the suite totals on the output streams.

Return zero when the selected suite passes. Return a nonzero status when
selection, the required test environment, or a test Module fails. A
skipped required test fails the suite.

#### Static checks

Run Ruff's unused-import check (F401) on the active Python source roots.
Use `--phase static` to run source analysis and tests in `static/`. Run the source analyzers once.
Check PROGRAMMATIC source by default. When `enforce_source_size` is
enabled, extend the check to the Test Suite source roots. Refuse modules
above 6 KiB (6,144 source bytes). Refuse functions above 45 nonblank
lines or four nested control-flow levels. Use the locked frontend
parser for web functions. Apply the 67 Rule to folders in those roots.
Use the Realization Graph file classifier for the executable budget.
Use Project Structure to exclude child Components from the ordinary
subfolder count. Report each exceeded bound as defined by AN-S-5197.

#### Host functional checks

Use `--phase functional` to run the required host Modules configured in
`tool.anechoic.test_suite.functional_test_modules`. Run them in fresh
interpreters. Report the selected Modules and results through the normal
Test Suite output.

Refuse empty, invalid, duplicate, or undiscovered selections. A skipped
required test fails the gate.

Use `--phase unit` to run source-side diagnostic tests and
`--test-module` to focus that run.

#### Image tests and canary

Run `--phase image-tests` with the Project root and exact candidate image ID.
Run `--phase canary` for a separate MCP canary on that verified candidate.
The combined `--phase image` runs image tests before the canary.

For the canary, supply the staged package, run ID, and `--canary-selection`.
The selection is a JSON object with `control_root`, `manifest_path`,
`manifest_ref`, `manifest_sha256`, `project_name`, `project_prefix`, and
`query_enabled`. Use `--canary-project-root` for a separate target Project.

Verify the pinned Manifest before using the staged Project. Start the
candidate, initialize MCP, and run a representative query. Use MCP ping
when the Project excludes Run Query. Report the loopback MCP endpoint
on success and clean up the disposable candidate resources.

#### References

AN-S-3290, AN-T-2944, and AN-T-2958.
