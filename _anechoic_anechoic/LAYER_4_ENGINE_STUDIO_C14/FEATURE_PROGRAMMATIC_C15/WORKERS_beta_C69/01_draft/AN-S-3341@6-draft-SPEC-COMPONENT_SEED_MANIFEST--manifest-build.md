---
atom_family: SPEC
atom_id: AN-S-3341
container:
  component: C69
tier: 2
context:
  template: component_seed_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 6
  updated_at: '2026-11-29T02:33:13+00:00'
---
# Manifest Build

## Formal Manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentSeedManifest

declare_entity(
    entity_name='Component Seed Manifest',
    instance=ComponentSeedManifest(
        component_seed_id='CS4',
        boundaries={'process': {'host': 'C97'},

            'code': {'imports': {'only': []}, 'exports': {
                'manifest_build_CS4__shared._COMPILER_SOURCE_DIRECTORIES': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/manifest_build_CS4/manifest_build_CS4__tests']},
                'manifest_build_CS4__shared._REVIEWED_CLAIMS': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/manifest_build_CS4/manifest_build_CS4__tests']},
                'manifest_build_CS4__shared._compiler_sha256': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/manifest_build_CS4/manifest_build_CS4__tests']},
                'manifest_build_CS4__shared.compile_generation': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/manifest_build_CS4/manifest_build_CS4__tests']},
                'manifest_build_CS4__shared': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/manifest_build_CS4/manifest_build_CS4__tests']},
                'manifest_build_CS4__shared.manifest_input_signature': {'shared': ['C69', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/manifest_build_CS4/manifest_build_CS4__tests']},
            }},
            'io': {
                'server': {'build': {
                    'transport': 'cli',
                    'runner': 'managed_python',
                    'module': 'FEATURE_PROGRAMMATIC.WORKERS_beta_C69.manifest_build_CS4.manifest_build_CS4__shared',
                    'arguments': ['--output-dir', '<empty-generation-directory>'],
                    'optional_arguments': ['--ingested-model'],
                    'input': 'pinned Project binding JSON or binding and captured Model sources on stdin',
                    'output': 'Model and Structure artifact hashes as JSON on stdout',
                }},
                'client': {'manifest_compiler': {
                    'transport': 'cli',
                    'runner': 'managed_python',
                    'module': 'FEATURE_PROGRAMMATIC.SPEC_ENGINE_C75.compile_project__pub',
                }},
            },
            'state': {'reads': ['pinned Project Manifest and active declarations'], 'writes': ['staged generation']},
        },
    ),
)
```

## Purpose

Build compatible Model and Structure artifacts for one pinned Project.

## Contract

`manifest_input_signature` returns a digest bound to the pinned Project
binding, compiler inputs, and Component topology. It returns no witness if
it cannot establish a stable observation. A watcher-guarded observation
requires the caller to maintain the guard for the observation.

C69 decides whether to reuse a compiled Manifest. This filesystem witness
is separate from the managed Model input fingerprint.

## Solution

Build and attest the artifacts in a private staging directory. Check the
Project Manifest digest before and after compilation. Publish the staged
directory only when both artifacts are complete. Leave activation to Kernel.
