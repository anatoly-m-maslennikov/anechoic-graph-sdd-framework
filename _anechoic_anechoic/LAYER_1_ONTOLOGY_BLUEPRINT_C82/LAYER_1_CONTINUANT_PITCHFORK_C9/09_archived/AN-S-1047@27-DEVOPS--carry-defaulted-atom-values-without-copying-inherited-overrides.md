---
atom_family: SPEC
atom_id: AN-S-1047
container:
  component: C9
tier: 3
context:
  viewpoint: DevOps
state:
  status: "archived"
  version: 27
  updated_at: "2026-11-25T22:55:49.184880+00:00"
---
## Summary

Carry defaulted Atom values without copying inherited overrides

## Claim

### Prose Claim


defaulted Atom values and inherited external settings.


a writer **must** preserve the distinction between a defaulted Atom Property **and** an inherited external setting:

- a required Atom value selected by applying a default is still carried at its canonical internal location; equality **to** that default does **not** permit omitting the value.
- an unselected optional override remains absent; do **not** copy an inherited effective setting into a locally selected override.
- retain an explicit override even **when** it currently equals the inherited value, because later upstream changes **must not** change that selection.
