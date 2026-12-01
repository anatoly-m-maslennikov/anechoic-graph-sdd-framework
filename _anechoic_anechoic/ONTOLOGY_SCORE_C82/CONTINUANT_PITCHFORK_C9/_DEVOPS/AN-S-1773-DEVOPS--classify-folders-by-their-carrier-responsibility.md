---
atom_family: SPEC
atom_id: AN-S-1773
container:
  component: C9
tier: 3
context:
  lens: DevOps
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1773@22
state:
  status: "active"
  version: 23
  updated_at: '2026-12-01T17:43:50+00:00'
---
## Summary

Classify folders by their Carrier responsibility

## Claim

### Prose Claim


filesystem folders that carry or place Project artifacts.


a filesystem folder **must** be classified as a Directory Carrier **only** **when** it carries a Structural Entity under CA-D-263.

- a folder's visibility **in** a graph **or** its containment of files does **not** itself establish that binding.
- administrative Content Role directories **and** Status subdirectories provide Carrier placement, **not** separate Structural Entities **or** Directory Carriers. Native Atom Status placement follows AN-S-5255. CA-D-295 and AN-S-454@26 describe historical placement.
