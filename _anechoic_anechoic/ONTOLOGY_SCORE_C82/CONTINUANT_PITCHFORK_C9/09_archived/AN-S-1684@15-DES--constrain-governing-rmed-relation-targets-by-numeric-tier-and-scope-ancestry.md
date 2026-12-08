---
atom_family: SPEC
atom_id: AN-S-1684
container:
  component: C9
tier: 1
context:
  viewpoint: DES
state:
  status: "archived"
  version: 15
  updated_at: "2026-11-25T19:43:55.235287+00:00"
---
## Summary

Constrain Governing RMED Relation Targets by Numeric Tier and Scope Ancestry

## Claim

### Prose Claim


Stored governing Requirement, Method, Evaluation and Delivery relation occurrences selected under CA-R-2148@10, and any independently admitted Operations-source relation within the narrow Tier 0 exception.


Each stored governing RMED relation must target an Atom in the same ordering Scope Unit at a strictly lower numeric Tier or satisfy the narrow Tier 0 exception below, an Atom in a strict ancestor ordering Scope Unit, or the Core Meta-model prerequisite of Project Configuration explicitly declared by CA-R-1218@31. The prerequisite exception is one-way and non-transitive. Other descendant and sibling targets are forbidden. Unresolved membership, endpoint, Tier or Scope evidence does not pass. An Atom of Form Goal whose active Subject resolves to the Project Scope Unit root uses that Project as its ordering context for this check under CA-R-2132.

As a narrow exception, within the same Local Scope Unit, a Tier `0` Method, Evaluation, Delivery or Operations source may target a Tier `0` Requirement only through a stored typed governing relation already admitted for those endpoints by its defining declaration. Equal Tier `0` does not otherwise pass: it does not admit Requirement-to-Requirement, Requirement-to-M/E/D/O, or M/E/D/O-to-M/E/D/O links. This exception creates no Relation Kind or Operations relation admission and does not establish an automatic conflict winner.

These constraints apply to the source-declared Selection “Stored Governing RMED Relation Occurrences”, not to arbitrary context or history links. There is no automatic conflict winner based on Tier, timestamp or these ordering rules.

## Semantics

An Atom of Form Goal whose active Subject resolves to the Project Scope Unit root uses that Project as its ordering context; ordinary endpoints use their Local Scope Unit. Apart from the explicitly stated equal-Tier-0 exception, the numeric comparison and strict-ancestor rule are unchanged. The exact Project Configuration → Core Meta-Model prerequisite alternative is the logical-role declaration in CA-R-1218@31; it does not authorize the reverse, another source-role pair, a transitive edge, or a relation from a containing Project or Methodology Sources Scope Unit.
