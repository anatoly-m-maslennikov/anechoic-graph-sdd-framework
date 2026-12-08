---
atom_family: SPEC
atom_id: AN-S-3088
container:
  component: C59
tier: 4
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 22
  updated_at: "2026-11-26T15:54:00.838799+00:00"
---

## Summary

Declare Manifest Runtime

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C62',
        name='Manifest Runtime',
        viewpoint_whitelist=['SPEC'],
        boundaries={
            'code': {
                'imports': [
                    'MANIFEST_RUNTIME_C62__shared.run_manifest_runtime',
                    'structure_host_CS3__shared.publish_structure',
                    'FEATURE_MODEL_VALIDATION__shared.open_admitted_model',
                    'ORCHESTRATOR_C66__shared.Orchestrator',
                    'ADAPTERS_C30__shared.ARCHIVE_DIRECTORY',
                    'ADAPTERS_C30__shared.DRAFT_DIRECTORY',
                    'ADAPTERS_C30__shared.READY_DIRECTORY',
                    'ADAPTERS_C30__shared.owned_temporary_root',
                    'source_watcher__pub.SourceWatcher',
                ],
                'exports': {
                    'MANIFEST_RUNTIME_C62__shared.compile_reviewed_model': {'private': ['CS2']},
                    'MANIFEST_RUNTIME_C62__shared.run_manifest_runtime': {
                        'private': ['C59', 'LAYER_4_ENGINE_STUDIO_C14/KERNEL_MIXER_C59/MANIFEST_RUNTIME_C62/MANIFEST_RUNTIME_C62__tests'],
                    },
                },
            },
            'io': {
                'client': [
                    {'component': 'C66', 'interface': 'compiler_worker'},
                ],
            },
            'state': {
                'reads': ['pinned Project Manifest and compiler output'],
                'writes': ['admitted Model and Structure generation'],
            },
        },
    ),
)
```
