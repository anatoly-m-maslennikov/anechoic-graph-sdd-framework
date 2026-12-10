---
atom_family: SPEC
atom_id: AN-S-1772
container:
  component: C9
tier: 3
context:
  viewpoint: DevOps
state:
  status: archived
  version: 21
  updated_at: 2026-10-24 12:35:51 +0400
---
## Summary

Serialize the implementation retry-limit setting

# Summary

Serialize the implementation retry-limit setting

## Scope

explicitly selected Implementation Retry Limits.

## Claim

an explicitly selected Implementation Retry Limit **must** use the integer field assigned **to** its owning source Carrier:

- Framework Instance Settings TOML: `implementation.retry_limit`.
- Default Settings TOML: the same field under CA-D-408-CORE_META_MODEL-DELIVERY--reuse-framework-parameter-fields-in-default-settings.
- a Plan Atom's own File Carrier frontmatter: `implementation_retry_limit`, including a Hub's mandatory Markdown File Carrier.

## Details

### inheritance and ownership

- allowed values follow CA-R-1488-CORE_META_MODEL-DEFINITION--define-implementation-retry-limit; the default value is owned **only** by Default Settings.
- omitted instance values resolve under CA-M-279-CORE_META_MODEL-IMPLEMENTATION_METHOD--resolve-missing-framework-parameters-from-default-settings; omitted Plan fields inherit under CA-M-295-CORE_META_MODEL-METHOD--resolve-implementation-retry-limits-by-source-precedence@7 **without** copied values. preserve explicit **=0**.
- a Hub override belongs **to** that same Plan identity, **not** a separate Objective **or** settings file; do **not** use `epic_overrides`.
- **every** Plan has its own Markdown file **and** DoD under CA-D-460-CORE_META_MODEL-CORE-DELIVERY--serialize-plan-atom-carrier-bundles **and** CA-D-470-CORE_META_MODEL-DELIVERY--serialize-plan-file-sections; its existence does **not** require a selected retry override.
