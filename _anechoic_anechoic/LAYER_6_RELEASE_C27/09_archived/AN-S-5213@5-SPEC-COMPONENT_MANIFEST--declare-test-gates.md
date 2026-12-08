---
atom_family: SPEC
atom_id: AN-S-5213
container:
  component: C27
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5213@3
  - AN-S-5213@4
state:
  status: archived
  version: 5
  updated_at: '2026-12-08T19:06:09.522727+00:00'
---

## Summary

Declare Test Gates

## Purpose

Select, execute, and report the suites that gate Local Release. Record
one switch per suite in `test_gates.toml`. Pin the selected gates and
Functional mode at Start so Continue reuses the same plan.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C96',
    name='Test Gates',
    layer=1,
    viewpoint_whitelist=['DevOps'],
)
```

## Component Boundaries

```python
{'code': {'exports': {'LAYER_1_TEST_GATES_C96__shared.GATE_NAMES': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state']},
                      'LAYER_1_TEST_GATES_C96__shared.HOST_GATES': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state']},
                      'LAYER_1_TEST_GATES_C96__shared.IMAGE_GATES': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state']},
                      'LAYER_1_TEST_GATES_C96__shared.gate_plan': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state']},
                      'LAYER_1_TEST_GATES_C96__shared.load_gate_plan': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state']},
                      'LAYER_1_TEST_GATES_C96__shared.valid_gate_plan': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state']},
                      'LAYER_1_TEST_GATES_C96__shared.gate_command': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_environment']},
                      'LAYER_1_TEST_GATES_C96__shared.SUITE': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_environment',
                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state']},
                      'LAYER_1_TEST_GATES_C96__tests.full_suite_cases': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite']},
                      'LAYER_1_TEST_GATES_C96__tests.full_suite_test_support.assert_build_call': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite']},
                      'LAYER_1_TEST_GATES_C96__tests.full_suite_test_support.interrupt_when_queued': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite']},
                      'functional_history.select_fast': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
                      'functional_suite.WORKBENCH': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/suite_runner']},
                      'functional_suite.valid_test_request': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/suite_runner']},
                      'language_checks.language_checks__shared': {'private': ['parent']},
                      'language_checks.python_boundaries': {'private': ['parent']},
                      'language_checks.python_bytecode': {'private': ['parent']},
                      'language_checks.python_bytecode.check': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'language_checks.python_bytecode.python_findings': {'private': ['parent',
                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'language_checks.python_bytecode.shell_findings': {'private': ['parent',
                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'language_checks.python_bytecode.unsafe': {'private': ['parent',
                                                                             'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'language_checks.python_bytecode.yaml_findings': {'private': ['parent',
                                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'language_checks.python_launch_policy': {'private': ['C96']},
                      'suite_runner.suite_images.APP': {'private': ['parent',
                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite',
                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
                      'suite_runner.suite_images.candidate_test_image': {'private': ['parent']},
                      'suite_runner.suite_images.current_code_test_image': {'private': ['parent']},
                      'source_inventory.source_inventory__shared': {'private': ['parent',
                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks',
                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'source_inventory.source_inventory__shared.CODE_ROOTS': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks']},
                      'source_inventory.source_inventory__shared.FRONTEND': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks']},
                      'source_inventory.source_inventory__shared.GENERATED_STATE_DIRECTORIES': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks']},
                      'source_inventory.source_inventory__shared.ROOT': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks']},
                      'source_inventory.source_inventory__shared.repository_paths': {'private': ['parent',
                                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks']},
                      'source_inventory.prose_lint': {'private': ['parent', 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'static_check_settings': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'source_inventory.source_sizes': {'private': ['parent',
                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static/source_layout']},
                      'source_inventory.source_timeouts._violations': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static/source_layout']},
                      'source_inventory.source_timeouts.check': {'private': ['C96']},
                      'source_sizes': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static/source_layout']},
                      'static_checks.CODE_ROOTS': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/suite_runner']},
                      'suite_runner.suite_runner__shared.run_phase': {'private': ['parent',
                                                                                  'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                                  'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite',
                                                                                  'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                                                  'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
                      'suite_config.load_suite_config': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks',
                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/source_inventory',
                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/suite_runner']},
                      'suite_runner.suite_report.suite_report': {'private': ['parent',
                                                                             'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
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
                                                                                  'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
                      'suite_runner.suite_preflight': {'private': ['parent',
                                                                   'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit']},
                      'suite_runner.suite_preflight.run_preflight': {'private': ['parent']},
                      'suite_runner.suite_report.record_module': {'private': ['parent',
                                                                              'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                              'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite',
                                                                              'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                                              'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
                      'suite_runner.suite_runner__shared.check_suite_coverage': {'private': ['parent']},
                      'test_suite__pub': 'public',
                      'gate_suite': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite',
                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools',
                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/release']},
                      'gate_suite.APP': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite']},
                      'gate_suite.CODE_ROOTS': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'gate_suite._release_canary': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/release',
                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/image',
                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/release/dev_e2e']},
                      'gate_suite._test_phase': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                             'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
                      'gate_suite.full_suite_docker': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                   'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite']},
                      'gate_suite.prune_private_tmp': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                   'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
                      'gate_suite.python_findings': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'gate_suite.run_full_suite': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static',
                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static/source_layout']},
                      'gate_suite.shell_findings': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'gate_suite.source_comments': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'boundary_lint': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'gate_suite.static_checks': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static',
                                                               'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static/source_layout']},
                      'gate_suite.suite_preflight': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit']},
                      'gate_suite.unsafe': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'gate_suite.yaml_findings': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/static']},
                      'suite_runner.suite_images': {'private': ['parent',
                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite',
                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
                      'suite_runner.suite_images.IMAGE_DEADLINES': {'private': ['parent',
                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite',
                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
                      'suite_runner.suite_images.image_deadline_mode': {'private': ['parent',
                                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite',
                                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
                      'suite_runner.suite_runner__shared': {'private': ['parent',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/suite',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools']},
                      'suite_runner._suite_runner_module': {'private': ['parent',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks']},
                      'suite_runner._suite_runner_inputs': {'private': ['parent',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks']},
                      'language_checks.test_package_access.test_package_access__shared': {'private': ['parent',
                                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96',
                                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests',
                                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/functional_tools',
                                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/LAYER_1_TEST_GATES_C96__tests/unit',
                                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/language_checks']},
                      'LAYER_1_TEST_GATES_C96__shared.LEGACY_SUITE': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state']}},
          'imports': ['release_runtime_settings.release_runtime_settings__shared.runtime_timeout',
                      'boundary_lint',
                      'LAYER_1_TEST_GATES_C96__tests.full_suite_cases',
                      'LAYER_1_TEST_GATES_C96__tests.full_suite_test_support.assert_build_call',
                      'LAYER_1_TEST_GATES_C96__tests.full_suite_test_support.interrupt_when_queued',
                      'functional_history.select_fast',
                      'functional_suite.WORKBENCH',
                      'functional_suite.valid_test_request',
                      'gate_suite',
                      'gate_suite.APP',
                      'gate_suite.CODE_ROOTS',
                      'gate_suite._release_canary',
                      'gate_suite._test_phase',
                      'gate_suite.full_suite_docker',
                      'gate_suite.prune_private_tmp',
                      'gate_suite.python_findings',
                      'gate_suite.run_full_suite',
                      'gate_suite.shell_findings',
                      'gate_suite.source_comments',
                      'gate_suite.static_checks',
                      'gate_suite.suite_preflight',
                      'gate_suite.unsafe',
                      'gate_suite.yaml_findings',
                      'language_checks.language_checks__shared',
                      'language_checks.python_boundaries',
                      'language_checks.python_bytecode',
                      'language_checks.python_bytecode.check',
                      'language_checks.python_bytecode.python_findings',
                      'language_checks.python_bytecode.shell_findings',
                      'language_checks.python_bytecode.unsafe',
                      'language_checks.python_bytecode.yaml_findings',
                      'language_checks.python_launch_policy',
                      'language_checks.test_package_access.test_package_access__shared',
                      'source_inventory.source_inventory__shared',
                      'source_inventory.source_inventory__shared.CODE_ROOTS',
                      'source_inventory.source_inventory__shared.FRONTEND',
                      'source_inventory.source_inventory__shared.GENERATED_STATE_DIRECTORIES',
                      'source_inventory.source_inventory__shared.ROOT',
                      'source_inventory.source_inventory__shared.repository_paths',
                      'source_inventory.prose_lint',
                      'static_check_settings',
                      'source_inventory.source_sizes',
                      'source_inventory.source_timeouts._violations',
                      'source_inventory.source_timeouts.check',
                      'source_sizes',
                      'static_checks.CODE_ROOTS',
                      'suite_config.load_suite_config',
                      'suite_runner._suite_runner_inputs',
                      'suite_runner._suite_runner_inputs.CHILD',
                      'suite_runner._suite_runner_inputs._module_command',
                      'suite_runner._suite_runner_inputs._module_environment',
                      'suite_runner._suite_runner_inputs._report_scope',
                      'suite_runner._suite_runner_inputs._suite_parser',
                      'suite_runner._suite_runner_inputs.discover_test_modules',
                      'suite_runner._suite_runner_module',
                      'suite_runner._suite_runner_module.discover_selected',
                      'suite_runner._suite_runner_module.finish_suite',
                      'suite_runner._suite_runner_module.run_module',
                      'suite_runner._suite_runner_module.schedule_modules',
                      'suite_runner.functional_history.select_fast',
                      'suite_runner.suite_images',
                      'suite_runner.suite_images.APP',
                      'suite_runner.suite_images.IMAGE_DEADLINES',
                      'suite_runner.suite_images.candidate_test_image',
                      'suite_runner.suite_images.current_code_test_image',
                      'suite_runner.suite_images.image_deadline_mode',
                      'suite_runner.suite_preflight',
                      'suite_runner.suite_preflight.run_preflight',
                      'suite_runner.suite_report.record_module',
                      'suite_runner.suite_report.suite_report',
                      'suite_runner.suite_runner__shared',
                      'suite_runner.suite_runner__shared.check_suite_coverage',
                      'suite_runner.suite_runner__shared.run_phase']},
 'io': {'server': {'test_suite': {'transport': 'cli',
                                  'runner': 'uv',
                                  'path': 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/test_suite__pub.py'}},
        'client': [{'component': 'C19', 'interface': 'test_canary'},
                   {'component': 'C46', 'interface': 'source_function_sizes'},
                   {'component': 'C46', 'interface': 'source_imports'},
                   {'component': 'C61', 'interface': 'import_ownership'},
                   {'component': 'C75', 'interface': 'formal_verification', 'transport': 'json_lines'},
                   {'component': 'C61', 'interface': 'stage_realization', 'transport': 'json_lines'},
                   {'component': 'C74', 'interface': 'carrier_compare'},
                   {'component': 'C21', 'interface': 'candidate_test_image_build'},
                   {'component': 'C21', 'interface': 'candidate_test_image_cleanup'}]}}
```

## Component Contract

Return one ordered plan for the configured switches and Functional mode.
Refuse a missing, extra, or non-Boolean gate switch.

```python trace
declare_trace_contract(
    action='select_release_gate_plan',
    cases={
        'selected': {'must_effect': (('gate_plan', 'selected'),)},
        'refused': {'forbid_effect': ('gate_plan',)},
    },
)
```

### Run a Test Gate suite

#### Guarantee

Given a Project root and an optional selection of source test Modules,
run the discovered or selected tests in fresh Python interpreters.
Report each Module's result and the suite totals on the output streams.

Return zero when the selected suite passes. Return a nonzero status when
selection, the required test environment, or a test Module fails. A
skipped required test fails the suite.

#### Static checks

Use `--phase static` to run source analysis and the registered Static tests.
Read the release gate settings from the source checkout. Apply the group
status and per-check overrides under AN-S-4739. Verify Test Package
ownership and one valid switch for each suite.

#### Test reports

The shared Test Suite launcher writes JSON results and logs under
`.anechoic_tmp/test_runs/<YY-MM-DD_HH-MM>-<run-id>/<group>/`. Write
`overview.json` at the run root with counts and results. Green means
clean, yellow means findings are warnings only, and red means at least one
error. Yellow permits the suite to pass. Static verifies this format by
launching the Test Suite against disposable fixtures.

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
