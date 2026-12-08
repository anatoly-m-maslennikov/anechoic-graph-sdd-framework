---
atom_family: SPEC
atom_id: AN-S-3088
container:
  component: C45
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3088@28
state:
  status: active
  version: 29
  updated_at: '2026-12-01T13:02:40.088262+00:00'
---

## Summary

Declare Manifest Runtime

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C62',
    name='Manifest Runtime',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Boundaries

```python
{'code': {'exports': {'process.compile_reviewed_model': {'private': ['CS2']},
                      'MANIFEST_RUNTIME_C62__shared.compile_committed_generation': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution']},
                      'MANIFEST_RUNTIME_C62__shared.open_committed_model': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution']},
                      'MANIFEST_RUNTIME_C62__shared.run_manifest_runtime': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution']},
                      'runtime.run_manifest_runtime': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/MANIFEST_RUNTIME_C62/MANIFEST_RUNTIME_C62__tests']}},
          'imports': ['settings.selection.selection__shared.resolve_native_project',
                      'runtime.compile_committed_generation',
                      'runtime.open_committed_model',
                      'runtime.run_manifest_runtime',
                      'structure_host_CS3__shared.publish_structure',
                      'ORCHESTRATOR_C66__shared.Orchestrator',
                      'carriers.header.header__shared.ARCHIVE_DIRECTORY',
                      'carriers.header.header__shared.DRAFT_DIRECTORY',
                      'carriers.header.header__shared.READY_DIRECTORY',
                      'settings.project.project__shared.owned_temporary_root',
                      'sources.watch.watch__shared.SourceWatcher',
                      'runtime_contracts.runtime_contracts__shared.open_model_binding']},
 'io': {'server': {'run_manifest_runtime': {
                       'transport': 'in_process',
                       'entry': 'MANIFEST_RUNTIME_C62__shared.run_manifest_runtime',
                   }},
        'client': [{'component': 'C66', 'interface': 'compiler_worker'},
                   {'component': 'C50', 'interface': 'image_model_compile'},
                   {'component': 'C53', 'interface': 'model_runtime_binding'}]},
 'state': {'channels': {'PROJECT_MOUNT': 'rw'},
           'reads': ['admitted Project declarations and compiler output'],
           'writes': ['Project .anechoic_tmp/manifest_runtime generation and Structure snapshot']}}
```

## Component Contract

### Serve the compiled Model and Structure

#### Guarantee

For an admitted Project, host its Model and validated Structure in the
Backend Runtime. Give C45 the compiled Model directory,
bound Model, and Structure snapshot path after verifying that the Model
and initial Structure share one Model source fingerprint.

Run the Manifest Builder in a bounded separate process. On relevant
Manifest changes, validate each replacement Structure against the admitted
Model and publish it atomically. Keep the last accepted Structure if a
rebuild fails. Admit a changed Model on restart.

#### References

AN-S-3088, AN-S-3089, AN-S-3090, AN-S-3091, and AN-T-2947.
