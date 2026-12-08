---
atom_family: SPEC
atom_id: AN-S-4704
container:
  component: C27
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 10
  updated_at: "2026-11-30T15:35:10.024641+00:00"
---

## Summary

Declare Runtime Images

## Purpose

Build and run runtime images. Delegate shared container launch to the Engine shared MCP launcher and provide reusable Project-scoped container start for Local Release.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C81',
    name='Runtime Images',
    layer=2,
    viewpoint_whitelist=['DevOps'],
)
```

## Component Boundaries

```python
{'code': {'imports': {'only': ['release_runtime_settings.release_runtime_settings__shared.runtime_timeout', 'C81',
                               'image_container.image_container__shared',
                               'image_container.image_container__shared.find_release_container',
                               'image_container.image_container__shared.reconcile_release_container',
                               'image_container.image_container__shared.start_container',
                               'image_container.image_container__shared.verify_release_container',
                               'image_builder.image_builder__shared',
                               'image_builder.image_builder__shared.ImageManager',
                               'image_builder.image_builder__shared.ready_predecessor',
                               'image_identity.image_identity__shared',
                               'image_identity.image_identity__shared.LICENSE_INPUTS',
                               'image_identity.image_identity__shared.ENGINE',
                               'image_identity.image_identity__shared.DOCKERFILE',
                               'image_identity.image_identity__shared.DOCKERIGNORE',
                               'image_identity.image_identity__shared.RETIRED_ASSETS',
                               'image_identity.image_identity__shared.TOOL_REGISTRY',
                               'image_identity.image_identity__shared._EXCLUDED',
                               'image_identity.image_identity__shared._SECRETS',
                               'image_identity.image_identity__shared._REQUIRED',
                               'image_identity.image_identity__shared._excluded',
                               'image_identity.image_identity__shared.ImageIdentity',
                               'image_identity.image_identity__shared.ImageInputIdentity',
                               'input_selection.input_selection__shared',
                               'input_selection.input_selection__shared.read_release_selection',
                               'input_selection.input_selection__shared.read_atom_header',
                               'release_assets.LocalReleaseError',
                               'release_container.start_container',
                               'release_images',
                               'release_inputs',
                               'runtime_build']},
          'exports': {'image_container.image_container__shared': {'private': ['parent']},
                      'image_container.image_container__shared.find_release_container': {'private': ['parent',
                                                                                                     'C63',
                                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'image_container.image_container__shared.reconcile_release_container': {'private': ['parent',
                                                                                                          'C63',
                                                                                                          'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'image_container.image_container__shared.start_container': {'private': ['parent',
                                                                                              'C63',
                                                                                              'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'image_container.image_container__shared.verify_release_container': {'private': ['parent',
                                                                                                       'C63',
                                                                                                       'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests',
                                                                                                       'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'image_builder.image_builder__shared': {'private': ['parent']},
                      'image_builder.image_builder__shared.ImageManager': {'private': ['parent',
                                                                                       'C63',
                                                                                       'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests']},
                      'image_builder.image_builder__shared.ready_predecessor': {'private': ['parent',
                                                                                            'C63',
                                                                                            'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops']},
                      'image_identity.image_identity__shared': {'private': ['parent']},
                      'image_identity.image_identity__shared.LICENSE_INPUTS': {'private': ['parent',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests/images']},
                      'image_identity.image_identity__shared.ENGINE': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_builder']},
                      'image_identity.image_identity__shared.DOCKERFILE': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_builder']},
                      'image_identity.image_identity__shared.DOCKERIGNORE': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_builder']},
                      'image_identity.image_identity__shared.RETIRED_ASSETS': {'private': ['parent',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_builder',
                                                                                           'C63',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops']},
                      'image_identity.image_identity__shared.TOOL_REGISTRY': {'private': ['parent',
                                                                                          'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_builder',
                                                                                          'C63',
                                                                                          'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops']},
                      'image_identity.image_identity__shared._EXCLUDED': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_builder']},
                      'image_identity.image_identity__shared._SECRETS': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_builder']},
                      'image_identity.image_identity__shared._REQUIRED': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_builder']},
                      'image_identity.image_identity__shared._excluded': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_builder']},
                      'image_identity.image_identity__shared.ImageIdentity': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_builder']},
                      'image_identity.image_identity__shared.ImageInputIdentity': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_builder']},
                      'input_selection.input_selection__shared': {'private': ['parent']},
                      'input_selection.input_selection__shared.read_release_selection': {'private': ['parent',
                                                                                                     'C63',
                                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests',
                                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution',
                                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/cleanup',
                                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/lifecycle',
                                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/preparation',
                                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/preparation/verification',
                                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/simple/first',
                                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/simple/third']},
                      'input_selection.input_selection__shared.read_atom_header': {'private': ['parent']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.find_release_container': {'private': ['C63']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.reconcile_release_container': {'private': ['C63']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.verify_release_container': {'private': ['C63',
                                                                                                  'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests']},
                      'release_assets.LocalReleaseError': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests',
                                                                       'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/image_container']},
                      'release_container.start_container': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests']},
                      'runtime_build': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests',
                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests/images']},
                      'release_inputs': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests']},
                      'release_images': {'private': ['LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests',
                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests/images']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.Cleanup': {'private': ['parent',
                                                                                 'C63',
                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests',
                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/cleanup/image',
                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/cleanup']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.Container': {'private': ['parent',
                                                                                   'C63',
                                                                                   'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.FINGERPRINT': {'private': ['parent',
                                                                                     'C63',
                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests',
                                                                                     'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/cleanup']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.IDENTIFIER': {'private': ['parent',
                                                                                    'C63',
                                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.IMAGE': {'private': ['parent',
                                                                               'C63',
                                                                               'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.INSTALLATION_LOCK_PATH': {'private': ['parent',
                                                                                                'C63',
                                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests',
                                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/cleanup/image']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.ImageManager': {'private': ['parent',
                                                                                      'C63',
                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.LICENSE_INPUTS': {'private': ['parent',
                                                                                        'C63',
                                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests',
                                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_2_RUNTIME_IMAGES_C81/LAYER_2_RUNTIME_IMAGES_C81__tests/images']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.LocalReleaseError': {'private': ['parent',
                                                                                           'C63',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_environment',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/cleanup',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/preparation',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/preparation/verification',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/simple/second',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/simple/third',
                                                                                           'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/snapshot']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.RETIRED_ASSETS': {'private': ['parent',
                                                                                        'C63']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.Runner': {'private': ['parent',
                                                                                'C63',
                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.SCHEMA': {'private': ['parent',
                                                                                'C63',
                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests',
                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/cleanup']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.TOOL_REGISTRY': {'private': ['parent',
                                                                                       'C63']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._LAYER_NAMES': {'private': ['parent',
                                                                                      'C63',
                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state',
                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_environment']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._RUN_ID': {'private': ['parent',
                                                                                 'C63',
                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution',
                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._cleanup_staging': {'private': ['parent',
                                                                                          'C63',
                                                                                          'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._clear_owned': {'private': ['parent',
                                                                                      'C63']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._clear_target': {'private': ['parent',
                                                                                       'C63',
                                                                                       'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._copy_tree': {'private': ['parent',
                                                                                    'C63',
                                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._file_identity': {'private': ['parent',
                                                                                        'C63',
                                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state',
                                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_environment']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._git_checkpoint': {'private': ['parent',
                                                                                         'C63',
                                                                                         'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_environment',
                                                                                         'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._ignored': {'private': ['parent',
                                                                                  'C63',
                                                                                  'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._image_manager': {'private': ['parent',
                                                                                        'C63',
                                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._install_bootstrap': {'private': ['parent',
                                                                                            'C63',
                                                                                            'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._installation_lock': {'private': ['parent',
                                                                                            'C63',
                                                                                            'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._native_release_sources': {'private': ['parent',
                                                                                                 'C63',
                                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests',
                                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_environment',
                                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/preparation']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._new_staging_directory': {'private': ['parent',
                                                                                                'C63',
                                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._owned_directory': {'private': ['parent',
                                                                                          'C63',
                                                                                          'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                          'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._project_path': {'private': ['parent',
                                                                                       'C63',
                                                                                       'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                       'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                                       'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state',
                                                                                       'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_environment',
                                                                                       'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._relative': {'private': ['parent',
                                                                                   'C63',
                                                                                   'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._release_lock': {'private': ['parent',
                                                                                       'C63',
                                                                                       'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_environment']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._root': {'private': ['parent',
                                                                               'C63',
                                                                               'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                               'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_environment',
                                                                               'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._target': {'private': ['parent',
                                                                                 'C63',
                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                                 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._verify_package': {'private': ['parent',
                                                                                         'C63',
                                                                                         'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                         'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                                         'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared._walk_regular_files': {'private': ['parent',
                                                                                             'C63',
                                                                                             'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                             'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                                             'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_state',
                                                                                             'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_environment']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.build_image': {'private': ['parent',
                                                                                     'C63']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.image_labels': {'private': ['parent',
                                                                                      'C63',
                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_execution']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.image_metadata': {'private': ['parent',
                                                                                        'C63',
                                                                                        'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.launch_shared_image': {'private': ['parent',
                                                                                             'C63']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.local_release_safety': {'private': ['parent',
                                                                                              'C63',
                                                                                              'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests',
                                                                                              'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/simple/third']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.owner_labels': {'private': ['parent',
                                                                                      'C63',
                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests',
                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops',
                                                                                      'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/cleanup/image']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.read_release_selection': {'private': ['parent',
                                                                                                'C63',
                                                                                                'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.ready_predecessor': {'private': ['parent',
                                                                                           'C63']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.release_image_provenance': {'private': ['parent',
                                                                                                  'C63',
                                                                                                  'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests',
                                                                                                  'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_preparation',
                                                                                                  'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/LAYER_3_LOCAL_RELEASE_C63__tests/cleanup/image']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.release_inputs': {'private': ['parent',
                                                                                        'C63']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.run_docker': {'private': ['parent',
                                                                                    'C63',
                                                                                    'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_3_LOCAL_RELEASE_C63/release_cleanup_ops']},
                      'LAYER_2_RUNTIME_IMAGES_C81__shared.start_container': {'private': ['parent',
                                                                                         'C63']}}},
 'io': {'server': {'runtime_images': {'transport': 'cli',
                                      'runner': 'uv',
                                      'path': 'LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/release.py',
                                      'subcommands': {'build-image': 'C81', 'run-image': 'C81'}}},
        'client': [{'component': 'C21', 'interface': 'shared_mcp_launcher'}]}}
```

## Component Contract

### Build and run runtime images

#### Guarantee

Use the Release CLI in AN-S-3038. `build-image --project-root <root> --run-id <id>`
builds from the selected checkout. It returns the immutable image ID, input
fingerprint, and version. It performs no release or installation.

`run-image --image <sha256:id>` prepares the shared MCP launch for an exact
image. Use `--host-settings <path>` to select host settings. Without `--apply`,
it returns the launch plan with no container changes.

With `--apply`, launch through Engine Studio and wait for readiness. The JSON
result identifies the image and readiness outcome. Use `--verify-mcp` with
`--apply` to add an MCP probe before success.

For Local Release, start the selected image for the Project on the supplied
loopback port and return the health-checked MCP endpoint.
Report a blocking probe failure. Wait while the runtime is still starting.

```python cli
declare_cli_contract(
    interface='runtime_images',
    action='build_and_run_runtime_images',
    cases={
        'launch_planned': {
            'must_effect': (('C81', 'launch_plan_prepared'),),
            'forbid_effect': ('C21', 'apply_shared_runtime_launch'),
        },
        'image_result_reported': {
            'must_effect': (('C81.image_result', 'reported'),),
        },
    },
)
```

```python trace
declare_trace_contract(
    action='apply_shared_runtime_launch', output='runtime_ready',
    must_effect=(('shared_runtime_launch', 'apply_selected'), ('C21', 'launch_requested'), ('C21', 'ready')),
    must_precede=((('shared_runtime_launch', 'apply_selected'), ('C21', 'launch_requested')), (('C21', 'launch_requested'), ('C21', 'ready'))),
    forbid_effect=('shared_runtime_mcp_probe', 'shared_runtime_mcp'),
)
```

```python trace
declare_trace_contract(
    action='apply_shared_runtime_launch', output='mcp_verified',
    must_effect=(('shared_runtime_launch', 'apply_selected'), ('C21', 'launch_requested'), ('C21', 'ready'), ('shared_runtime_mcp_probe', 'requested'), ('shared_runtime_mcp', 'verified')),
    must_precede=((('shared_runtime_launch', 'apply_selected'), ('C21', 'launch_requested')), (('C21', 'launch_requested'), ('C21', 'ready')), (('C21', 'ready'), ('shared_runtime_mcp_probe', 'requested')), (('shared_runtime_mcp_probe', 'requested'), ('shared_runtime_mcp', 'verified'))),
)
```

```python trace
declare_trace_contract(
    action='build_project_image',
    output='succeeded',
    must_effect=(('C81.image', 'built'),),
)
```

```python trace
declare_trace_contract(
    action='start_project_runtime',
    output='succeeded',
    must_effect=(('C81.project_container', 'launch_requested'), ('C81.mcp_endpoint', 'healthy')),
    must_precede=((('C81.project_container', 'launch_requested'), ('C81.mcp_endpoint', 'healthy')),),
)
```
