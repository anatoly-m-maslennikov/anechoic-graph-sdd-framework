---
atom_family: SPEC
atom_id: AN-S-3322
concern:
  subject: CONTRIBUTES_TO
  path: Model/Graph/Relation
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_relation
  viewpoint: DOM/CONT
state:
  status: "active"
  version: 11
  updated_at: '2026-11-28T19:42:40.433917+00:00'
---

## Summary

Declare CONTRIBUTES_TO

## Claim

### Prose Claim

A Specification contributes by adding guidance, design detail, evidence, or
a rule for a narrower case that supports a specific claim in the target. In the Contract chain,
a Tier 2 or higher-numbered SPEC Atom contributes to a Tier 1 SPEC Atom
by supporting its design or decision. The authored Relation points from
the contributor to the supported Atom. Derive HAS_CONTRIBUTION for the
same direct pair. The tier rule for this chain is an authoring rule.

## Semantics

Contribution identifies support for a claim. Verification establishes whether the claim is satisfied.

## Formal Manifest

```python anechoic-edsl
from anechoic.model import SpecAtom

relation(
    name=CONTRIBUTES_TO,
    inverse_alias="HAS_CONTRIBUTION",
    source_endpoint={"level": "instances", "entity_paths": (SpecAtom,)},
    target_endpoint={"level": "instances", "entity_paths": (SpecAtom,)},
)
```
