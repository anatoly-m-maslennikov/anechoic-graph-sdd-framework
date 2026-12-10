---
atom_family: SPEC
atom_id: AN-S-2630
container:
  component: C9
tier: 1
context:
  viewpoint: DES
state:
  status: archived
  version: 27
  updated_at: 2026-10-24 01:31:19 +0400
---
## Summary

Register Evaluation targets

# Summary

Register Evaluation targets

## Scope

direct `evaluation_for` relations.

## Claim

`evaluation_for` **means** a direct relation owned by an Evaluation Atom **and** directed **to** an Atom whose Content Role is **in** (Requirement, Method, Evaluation, Delivery, Operations) **and** whose authority the Evaluation checks;

- an Evaluation Atom of Type Eval Case **must** own **`>=1`** such target relations,
- while an Evaluation Atom of Type Policy **may** state a representation-independent evaluation policy **without** an artificial list of individual targets.

**every** supplied target relation **must** retain the same checked-authority qualification regardless of the Evaluation's numeric Tier.

## Details
