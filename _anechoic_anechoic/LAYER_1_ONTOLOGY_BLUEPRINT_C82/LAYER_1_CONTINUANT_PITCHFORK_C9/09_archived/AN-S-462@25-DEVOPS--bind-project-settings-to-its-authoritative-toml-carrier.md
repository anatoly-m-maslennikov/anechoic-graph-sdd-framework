---
atom_family: SPEC
atom_id: AN-S-462
container:
  component: C9
tier: 5
context:
  viewpoint: DevOps
state:
  status: archived
  version: 25
  updated_at: 2026-10-27 19:59:24 +0400
---
## Summary

Bind Project Settings **to** its authoritative TOML Carrier

# Summary

Bind Project Settings **to** its authoritative TOML Carrier

## Scope

the authoritative TOML File Carrier for Project Settings of a Project named `<project_name>`.

## Claim

the Project Settings Artifact for a Project named `<project_name>` **must** use `anechoic_project_settings.toml` directly inside that selected Project's `.anechoic_<project_name>/` control root as its **`=1`** authoritative TOML File Carrier.

## Details
