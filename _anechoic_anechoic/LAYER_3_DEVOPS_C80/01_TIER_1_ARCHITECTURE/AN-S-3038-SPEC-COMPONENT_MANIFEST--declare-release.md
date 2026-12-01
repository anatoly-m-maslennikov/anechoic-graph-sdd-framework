---
atom_family: SPEC
atom_id: AN-S-3038
container:
  component: C80
tier: 1
context:
  template: component_manifest
  lens: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3038@15
  - AN-S-3038@16
state:
  status: active
  version: 17
  updated_at: '2026-12-01T19:43:20.116462+00:00'
---

## Summary

Declare Release

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C27',
    name='Release',
    layer=2,
    lens_whitelist=['DevOps'],
)
```

## Component Boundaries

```python
{'code': {'imports': {'only': ['C27',
                               'C63',
                               'C64',
                               'C81',
                               'C96',
                               'LAYER_1_TEST_GATES_C96__shared.GATE_NAMES',
                               'LAYER_1_TEST_GATES_C96__shared.HOST_GATES',
                               'LAYER_1_TEST_GATES_C96__shared.IMAGE_GATES',
                               'LAYER_1_TEST_GATES_C96__shared.LEGACY_SUITE',
                               'LAYER_1_TEST_GATES_C96__shared.SUITE',
                               'LAYER_1_TEST_GATES_C96__shared.gate_command',
                               'LAYER_1_TEST_GATES_C96__shared.gate_plan',
                               'LAYER_1_TEST_GATES_C96__shared.load_gate_plan',
                               'LAYER_1_TEST_GATES_C96__shared.valid_gate_plan',
                               'LAYER_1_TEST_GATES_C96__tests.full_suite_cases',
                               'LAYER_1_TEST_GATES_C96__tests.full_suite_test_support.assert_build_call',
                               'LAYER_1_TEST_GATES_C96__tests.full_suite_test_support.interrupt_when_queued',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.LAYER_2_LOCAL_RELEASE_C63__tests__shared',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.LAYER_2_LOCAL_RELEASE_C63__tests__shared.SimpleReleaseFixture',
                               'LAYER_2_LOCAL_RELEASE_C63__tests._prepare_local_fixture',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.cleanup.test_release_cleanup',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.simple.first._simple_release_cases_1',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.simple.first._simple_release_cases_2',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.simple.first._simple_release_cases_3',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.simple.fourth._simple_release_four_cases_1',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.simple.fourth._simple_release_four_cases_2',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.simple.second._simple_release_two_cases_1',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.simple.second._simple_release_two_cases_2',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.simple.second._simple_release_two_cases_3',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.simple.test_simple_local_release',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.simple.third._simple_release_three_cases_1',
                               'LAYER_2_LOCAL_RELEASE_C63__tests.simple.third._simple_release_three_cases_2',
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
                               'image_builder.image_builder__shared',
                               'image_builder.image_builder__shared.ImageManager',
                               'image_builder.image_builder__shared.ready_predecessor',
                               'image_container.image_container__shared',
                               'image_container.image_container__shared.inspect_running_release_container',
                               'image_container.image_container__shared.find_release_container',
                               'image_container.image_container__shared.reconcile_release_container',
                               'image_container.image_container__shared.start_container',
                               'image_container.image_container__shared.verify_release_container',
                               'image_identity.image_identity__shared',
                               'image_identity.image_identity__shared.DOCKERFILE',
                               'image_identity.image_identity__shared.DOCKERIGNORE',
                               'image_identity.image_identity__shared.ENGINE',
                               'image_identity.image_identity__shared.ImageIdentity',
                               'image_identity.image_identity__shared.ImageInputIdentity',
                               'image_identity.image_identity__shared.LICENSE_INPUTS',
                               'image_identity.image_identity__shared.RETIRED_ASSETS',
                               'image_identity.image_identity__shared.TOOL_REGISTRY',
                               'image_identity.image_identity__shared._EXCLUDED',
                               'image_identity.image_identity__shared._REQUIRED',
                               'image_identity.image_identity__shared._SECRETS',
                               'image_identity.image_identity__shared._excluded',
                               'input_selection.input_selection__shared',
                               'input_selection.input_selection__shared.read_atom_header',
                               'input_selection.input_selection__shared.read_release_selection',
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
                               'release_cleanup_ops._package__shared.release_cleanup',
                               'release_cleanup_ops._package__shared.release_cleanup_image_scan',
                               'release_cleanup_ops._package__shared.release_cleanup_images',
                               'release_cleanup_ops._package__shared.release_cleanup_tmp',
                               'release_cleanup_ops._package__shared.release_package_copy',
                               'release_cleanup_ops._package__shared.release_support',
                               'release_environment._package__shared.local_release_delivery',
                               'release_environment._package__shared.local_release_gate_flow',
                               'release_environment._package__shared.local_release_gates',
                               'release_environment._package__shared.local_release_git',
                               'release_environment._package__shared.local_release_test_process',
                               'release_environment._package__shared.prepare_local_files',
                               'release_environment._package__shared.prepare_local_port',
                               'release_environment._package__shared.prepare_test_environment',
                               'release_execution._package__shared.local_release_recovery',
                               'release_execution._package__shared.local_release_recovery_artifacts',
                               'release_execution._package__shared.local_release_runner',
                               'release_execution._package__shared.local_release_runner_delivery',
                               'release_execution._package__shared.local_release_runner_phases',
                               'release_preparation._package__shared.local_release_package_phases',
                               'release_preparation._package__shared.local_release_progress',
                               'release_preparation._package__shared.local_release_proofs',
                               'release_preparation._package__shared.local_release_settings',
                               'release_preparation._package__shared.prepare_local',
                               'release_runtime_settings.release_runtime_settings__shared.runtime_timeout',
                               'release_runtime_settings.release_runtime_settings__shared.retention_settings_root',
                               'release_runtime_settings.release_runtime_settings__shared.runtime_retention',
                               'image_builder._release_image_receipt.read_ready_images',
                               'image_builder._release_image_receipt.ready_local_release_image',
                               'release_logs.archive_container_log',
                               'release_logs.open_release_log',
                               'release_logs.write_release_log_metadata',
                               'LAYER_1_BUILD_IMAGE_C81__shared.archive_container_log',
                               'LAYER_1_BUILD_IMAGE_C81__shared.LEGACY_RELEASE_TEMP',
                               'LAYER_1_BUILD_IMAGE_C81__shared.read_ready_images',
                               'LAYER_1_BUILD_IMAGE_C81__shared.RELEASE_LOGS',
                               'LAYER_1_BUILD_IMAGE_C81__shared.TEMP_RELEASE_LOGS',
                               'LAYER_1_BUILD_IMAGE_C81__shared.TEMP_RELEASE_STAGING',
                               'release_state._package__shared.local_release_journal',
                               'release_state._package__shared.local_release_previous',
                               'release_state._package__shared.local_release_state',
                               'release_state._package__shared.release_phase_inputs',
                               'release_state._package__shared.snapshot_inputs',
                               'source_inventory.source_inventory__shared',
                               'source_inventory.source_inventory__shared.CODE_ROOTS',
                               'source_inventory.source_inventory__shared.FRONTEND',
                               'source_inventory.source_inventory__shared.GENERATED_STATE_DIRECTORIES',
                               'source_inventory.source_inventory__shared.ROOT',
                               'source_inventory.source_inventory__shared.repository_paths',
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
                               'suite_runner.suite_runner__shared.run_phase',
                               'test_suite__pub']},
          'exports': {'release_runtime_settings.release_runtime_settings__shared.runtime_timeout': 'public',
                      'release_runtime_settings.release_runtime_settings__shared.retention_settings_root': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_state']},
                      'release_runtime_settings.release_runtime_settings__shared.runtime_retention': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/release_execution', 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_LOCAL_RELEASE_C63/LAYER_2_LOCAL_RELEASE_C63__tests/cleanup']},
                      'LAYER_2_RELEASE_C27__shared': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RELEASE_C27__tests']}}},
 'io': {'server': {'release': {'transport': 'cli',
                               'runner': 'uv',
                               'path': 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/release.py',
                               'subcommands': {'local': 'C63',
                                               'prepare-local': 'C63',
                                               'verify-image': 'C63',
                                               'public': 'C64',
                                               'build-image': 'C81',
                                               'run-image': 'C81'}}}}}
```

## Component Contract

Build Image and Test Gate are Layer 1 peers. Local Release in Layer 2 passes
the immutable image ID to Test Gate. Public Release in Layer 3 uses Local
Release evidence.

### Dispatch Release and Runtime Image commands

#### Guarantee

The Release CLI has one host entry point. Run this command from the Framework checkout root in the `release` environment.

Use the locked uv invocation in the Release guide.

Use `local --project-root <root> --run-id <id>` for a same-Project release.
For an explicit target, use
`local --project-root <source> --source-revision <full SHA> --target-project-root <target> --run-id <id>`.
Continue with `--resume`, the same Run ID, and the same Project bindings.
For a split run, pass the current exact source revision. After delivery starts,
pass the revision recorded at the delivery claim.

Use `verify-image --project-root <source> --run-id <id>` for the image
gate. C63 handles these commands under AN-S-3290.

Use `public --project-root <root> --run-id <id>` for Public Release
through C64 under AN-S-3291. Use `build-image --project-root <root>
--run-id <id>` to build an image through C81 under AN-S-4704.
`run-image` delegates launch to the Engine shared MCP launcher.

Release code imports no Project code outside the Release subtree.

The command writes one JSON result to stdout and sends progress to stderr. Exit 0 means completed. Exit 1 means another reported outcome. Exit 2 means invalid CLI usage. Exit 130 means interruption. `--help` lists the commands and exits 0.

```python cli
declare_cli_contract(
    interface='release',
    action='dispatch_framework_release',
    exit_codes={'completed': 0, 'incomplete': 1, 'interrupted': 130},
    stdout='json_object',
)
```
