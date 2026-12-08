---
atom_family: SPEC
atom_id: AN-S-140
container:
  component: C16
tier: 3
context:
  viewpoint: DevOps
state:
  status: active
  version: 36
  updated_at: '2026-12-03T21:36:27+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-140@35
---
## Summary

Deliver the Tool installer

# Deliver the Tool installer

Realize the existing `INSTALL_TOOLS` Tool through `LAYER_2_FRAMEWORK_ENGINE/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/INSTALL_TOOLS/install_tools.py` and its shared non-executable `framework_installation.py` library. The Tool exposes machine-readable `describe`, read-only `status`, dry-run `run`, and explicit `run --apply` interfaces.

This ordinary managed-Tool installer is not the retired separate Framework-package initialization or native runtime-installation API.

Apply AN-S-101 to canonical source inventory, staged release verification and publication. Keep the verified bytes, manifest, launchers and current Tool selection below `.anechoic_runtime/tools/` and stages below `.anechoic_tmp/install_tools/`.

Existing source/currentness, path, byte and mode checks and installed inventory/status remain required. The retired reusable Framework package, package/target selectors, state-generation and Full Gate contracts do not govern this ordinary Tool installation.

Persistent configuration and operational state outside the managed Tool surface remain protected. Selected host integrations, recognized legacy migration and failure handling remain governed by CA-R-856 and CA-M-103. The `--without-hooks` option leaves host Hook integrations unchanged.

This retirement alignment grants no new Hook, Git-configuration, user-Carrier or cleanup authority and does not waive those existing preservation/restoration obligations.

Apply AN-S-5177 for installation outcomes and independent Journal observations.
