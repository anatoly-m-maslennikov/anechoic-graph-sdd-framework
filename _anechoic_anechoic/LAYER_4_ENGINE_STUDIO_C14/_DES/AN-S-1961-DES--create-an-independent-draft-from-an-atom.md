---
atom_family: SPEC
atom_id: AN-S-1961
container:
  component: C14
tier: 3
context:
  lens: DES
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1961@3
state:
  status: active
  version: 4
  updated_at: '2026-12-01T17:43:10+00:00'
---
## Summary

Create an independent Draft from an Atom

## Claim

### Prose Claim

Create Update Atom can copy an existing Atom into an independent
Draft. The selector can resolve a source in any Status under AN-S-5255.

Give the copy a new Atom ID and Version 1 at creation. Copy the source and its authored Relations, then apply only the supplied changes. Validate the Relations for the new Atom under the admitted Model. Copying adds no replacement Relation to the source and leaves it
intact. Inherited Relations retain their meaning under AN-S-3289 and
are evaluated on later publication under AN-S-1846. AN-S-5254 governs
Create, Revise, Copy, and Edit.
