---
atom_family: SPEC
atom_id: AN-S-5926
container:
  component: C00
tier: 1
context:
  template: POLICY
  viewpoint: DevOps
state:
  status: draft
  version: 1
  updated_at: '2026-12-24T14:43:36Z'
---

## Summary

Ignore Finder metadata at every depth

## Claim

### Prose Claim

Treat any path entry named exactly `.DS_Store` as host metadata, at the
root and at every nested depth. Exclude it from source discovery and
inventory, source snapshots, build contexts, packaged artifacts, and their
fingerprints and checksum manifests. Do not register, copy, or validate it
as a Project input. Its creation, modification, or removal must not change
an artifact identity, trigger a rebuild, or fail a build or verification.
Apply the exclusion before hashing and when comparing expected and observed
file inventories, including when inputs come from a secondary build context.

Do not delete these files from the operator's filesystem as a side effect.
This rule does not relax the inventory or checksum requirements for any
other path.
