---
atom_family: SPEC
atom_id: AN-S-3342
container:
  component: C80
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: active
  version: 6
  updated_at: '2026-11-29T15:49:58.147897+00:00'
---

## Summary

Declare Environments

## Purpose

Define the requirements for the environments that run, test, release, and
install Anechoic. This layer holds the separate uv projects and locks for
Engine Studio, Release, and Setup.

## Environment names

- **Setup** provisions a Project installation. **Release** verifies and
  delivers a candidate. Each has its own locked environment.
- **Host Test** runs Studio tests and the Dev E2E Canary on the host.
- **Container Test** runs image tests and the Pre-prod Canary.
- **Host Prod** runs Studio with production dependencies on the host.
- **Container Prod** serves the installed Project from its runtime image.

Use tests and profilers in Test environments. Use the runtime dependencies
in Prod environments.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C72',
    name='Environments',
    layer=1,
    viewpoint_whitelist=['DevOps'],
)
```

## Component Boundaries

```python
{'io': {'server': {}}}
```

## Component Contract

Environments provides the three locked uv projects. Their callers own the commands.

```python group
declare_group_contract(roles={}, entry_points=())
```
