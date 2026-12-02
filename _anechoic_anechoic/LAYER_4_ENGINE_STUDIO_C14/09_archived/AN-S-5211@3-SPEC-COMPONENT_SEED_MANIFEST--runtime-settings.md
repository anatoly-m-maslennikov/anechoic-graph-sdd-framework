---
atom_family: SPEC
atom_id: AN-S-5211
container:
  component: C14
tier: 2
context:
  template: component_seed_manifest
  lens: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5211@1
  - AN-S-5211@2
state:
  status: archived
  version: 3
  updated_at: '2026-12-01T16:26:42.858519+00:00'
---
# Summary

Runtime Settings

## Formal Manifest

```python
# Anechoic Python eDSL

from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentSeedManifest

declare_entity(
    entity_name='Component Seed Manifest',
    instance=ComponentSeedManifest(
        component_seed_id='CS7',
        boundaries={
            'code': {
                'imports': {'only': [
                    'ADAPTERS_C30__pub.CEILINGS',
                    'ADAPTERS_C30__pub.ReadContext',
                    'ADAPTERS_C30__pub.open_regular',
                    'settings_carrier__pub.read_settings_carrier',
                ]},
                'exports': {
                    'runtime_settings_CS7__public': 'public',
                    'runtime_settings_CS7__public.CONTAINER_SETTINGS_FILENAME': 'public',
                    'runtime_settings_CS7__public.MOUNTED_SETTINGS_NAMES': 'public',
                    'runtime_settings_CS7__public.ContainerStartupSettings': 'public',
                    'runtime_settings_CS7__public.mounted_settings_path': 'public',
                    'runtime_settings_CS7__public.parse_container_settings': 'public',
                    'runtime_settings_CS7__public.read_container_settings': 'public',
                    'runtime_settings_CS7__public.remaining_timeout': 'public',
                    'runtime_settings_CS7__public.runtime_deadline': 'public',
                    'runtime_settings_CS7__public.runtime_timeout': 'public',
                    'runtime_settings_CS7__public.runtime_timeout_values': 'public',
                    'runtime_settings_CS7__public.DEFAULT_TIMEOUTS': 'public',
                    '_timeout_settings.DEFAULT_TIMEOUTS': {'private': ['C30']},
                
                    'runtime_settings_CS7__public.atom_lifecycle_routing': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution']},
                           },
            },
            'state': {'reads': ['mounted runtime settings']},
        },
    ),
)
```

## Purpose

Give the Operator one place to configure Studio storage, runtime deadlines,
and Local Release retention.

## Contract

Supply validated database and Work Journal storage choices and resolve
named Python runtime timeouts. The Operator can disable these timeouts
with a single switch. Reject invalid settings explicitly.

Validate the optional `[retention]` table in global runtime settings.
`temporary_hours` and `release_logs_days` accept positive integers. Their
defaults are 48 hours and 30 days. Each key overrides its own default.

## Solution

Reuse the mounted settings loader for
`<mounted_folder>/.anechoic_global_runtime_settings.toml`. Validate
database modes `memory` and `disk`, and Work Journal modes `files` and
`duckdb`. Apply the existing storage defaults and startup paths.

A retention-only file uses the selected image's startup defaults. Local
Release applies the resolved TTLs under AN-S-4733. The retention table does
not contain a Project root or change Project selection.

Expose named durations and deadline calculations through the Seed
library. Use at most ten duration settings, with five as the target.
The `timeouts.enabled` switch defaults to enabled. Workers share the
same mounted configuration. Test limits remain under the Test Suite.

The defaults in seconds are build 600, work 120, I/O 300, lifecycle 300,
lifecycle wait 610, analysis 60, request 30, drain 15, shutdown 5, and
probe 0.5. Shared values replace local worker, subprocess, and HTTP
defaults. Studio readiness waits track process exit without a deadline.
