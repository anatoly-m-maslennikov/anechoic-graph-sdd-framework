---
atom_family: SPEC
atom_id: AN-S-1684
container:
  component: C9
tier: 1
context:
  viewpoint: DES
state:
  status: archived
  version: 11
  updated_at: 2026-10-29 09:30:11 +0400
---
## Summary

Constrain Governing RMED Relation Targets by Numeric Tier and Scope Ancestry

## Claim scope

Stored governing Requirement, Method, Evaluation and Delivery relation occurrences.

## Claim

Each stored governing RMED relation must target an Atom in the same ordering Scope Unit at a strictly lower numeric Tier, an Atom in a strict ancestor ordering Scope Unit, or the Core Meta-model prerequisite of Project Configuration explicitly declared by CA-R-1218. The prerequisite exception is one-way and non-transitive. Other descendant and sibling targets are forbidden. Unresolved membership, endpoint, Tier or Scope evidence does not pass. A verified Project Goal uses its Target Project for this ordering check; its owner remains the Operator.

These constraints apply to the source-declared Selection “Stored Governing RMED Relation Occurrences”, not to arbitrary context or history links. There is no automatic conflict winner based on Tier, timestamp or these ordering rules.

## Semantics

A verified Project Goal uses its Target Project, while its owner remains the Operator Actor; ordinary endpoints use their Local Scope Unit. The numeric comparison and strict-ancestor rule are unchanged. The exact Project Configuration → Core Meta-Model prerequisite alternative is the logical-role declaration in CA-R-1218; it does not authorize the reverse, another source-role pair, a transitive edge, or a relation from a containing Project or Methodology Sources Scope Unit.
