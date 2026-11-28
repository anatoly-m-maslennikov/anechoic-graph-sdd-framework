---
atom_family: SPEC
atom_id: AN-S-3159
container:
  component: C9
tier: 3
context:
  lens: DES
state:
  status: "active"
  version: 5
  updated_at: '2026-11-28T18:59:22.996535+00:00'
---

## Summary

Identify local Packages in the Realization Graph

## Claim

### Prose Claim

Give each admitted local folder one Package node across languages. Determine its kind from its name and contents using AN-S-2596, AN-S-5240, AN-S-4837, AN-S-4838, AN-S-4917, and AN-S-4916.

Count executable files throughout the folder tree. A Test Package can target a Package or a Component.
