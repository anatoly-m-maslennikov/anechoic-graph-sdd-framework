---
atom_family: SPEC
atom_id: AN-S-1333
container:
  component: C15
tier: 5
context:
  viewpoint: QA
state:
  status: archived
  version: 16
  updated_at: 2026-11-09 00:09:26 +0400
---
## Summary

Verify active native Tool frontier

# Summary

Verify active native Tool frontier

## Scope

The installed code/configuration callable ANECHOIC Tool and Workflow frontier governed by CA-M-193 for a bound Project and shared runtime. Internal CONNECTORS/adapters and PROJECT_TOOLS are excluded.

## Claim

The frontier passes only when every active native Tool is represented with a canonical structural request/result schema and the same decoded payload meaning, while inactive or blocked Tools are excluded. Transport serialization differences are allowed, except for any declared outer Project field such as project_root; no other transport-shape drift is silently introduced. Direct reads remain owned by their canonical Tool without forced workflow routing. Identical structural schemas may be unioned. A partially invalid Project Tool is quarantined and diagnosed without removing healthy Tools, and a failed replacement retains the prior valid frontier explicitly as prior, never as the current frontier.

## Details

- Inventory configured code providers and route names. Verify canonical machine-invocation contracts are exposed and delegated unchanged, with no invented endpoint or hidden composition. Registration and generic call gating must work without an Atom catalog or source-manifest enumeration; operation execution still validates its business prerequisites.
- Verify internal CONNECTORS/adapters and PROJECT_TOOLS never enter this frontier merely because their code or files exist. Preserve direct Tool reads without a mandatory Workflow wrapper.

- Build the frontier from installed code and generated configuration. Compare names, descriptions and code-defined canonical structural schemas, including definitions and required fields; compare decoded request/result meaning rather than transport bytes. Editing or removing unrelated Atoms must not change exposure or trigger a generic registration freshness scan.
- Verify a direct read Tool reaches its canonical owner and preserves the native request/result meaning, with only the declared outer Project field added.
- Present identical same-name schemas and verify one endpoint is possible; present conflicts or a partially invalid Project Tool and verify quarantine and attribution for that Tool while healthy frontier entries remain available.
- Verify inactive, disabled or blocked Tools do not enter the frontier or become callable through stale publication.
- If a replacement frontier is invalid, retain the previous valid frontier with an explicit prior status and do not label it current; mark construction unresolved when native source, Project binding or schema comparison is unavailable.
