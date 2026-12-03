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
  - AN-S-5211@3
  - AN-S-5211@4
  - AN-S-5211@5
state:
  status: draft
  version: 6
  updated_at: '2026-12-02T23:59:43.622683+00:00'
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

For folder-only startup, read only
`<mounted_folder>/.anechoic_global_runtime_settings.toml`. If the file
is absent, use the selected image's startup defaults. If it is valid,
apply its declared overrides. A retention-only file is valid in this
flow and uses the selected image's startup defaults. Omit `container.mode`
or set it to `projects`. Reject single-Project mode and invalid input.

For Release timeouts in folder-only mode, read the same canonical file
from the mounted root. Use the default timeouts if it is absent. Legacy
settings lookup is available to callers outside folder-only mode.

Validate database modes `memory` and `disk`, and Work Journal modes
`files` and `duckdb`. Local Release applies the resolved TTLs under
AN-S-4733. Project selection is independent of retention.

Expose named durations and deadline calculations through the Seed
library. Use at most ten duration settings, with five as the target.
The `timeouts.enabled` switch defaults to enabled. Workers share the
same mounted configuration. This switch also governs tests, fixtures, test
helpers and development tools. When disabled, they do not impose elapsed-time
limits. Polling cadence and explicit cancellation remain available.

The defaults in seconds are build 600, work 120, I/O 300, lifecycle 300,
lifecycle wait 610, analysis 60, request 30, drain 15, shutdown 5, and
probe 0.5. Shared values replace local worker, subprocess, and HTTP
defaults. Studio readiness waits track process exit without a deadline.
