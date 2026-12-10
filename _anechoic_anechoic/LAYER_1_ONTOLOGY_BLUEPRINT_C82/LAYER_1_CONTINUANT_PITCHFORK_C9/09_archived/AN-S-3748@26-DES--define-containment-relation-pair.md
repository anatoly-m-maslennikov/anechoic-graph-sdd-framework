---
atom_family: SPEC
atom_id: AN-S-3748
container:
  component: C9
tier: 1
context:
  viewpoint: DES
state:
  status: archived
  version: 26
  updated_at: 2026-10-29 09:50:47 +0400
---
## Summary

Define Containment Relation Pair

## Claim scope

The `CONTAINS` and `IS_CONTAINED_BY` Relation Type instances, and direct
containment links that use that pair.

## Claim

`CONTAINS` **IS_DERIVED_RELATION_OF** `IS_CONTAINED_BY` between Relation Type
instances.

the Containment Relation Pair **means** direct relation `IS_CONTAINED_BY` from a
contained entity to its containing entity **and** inverse-derived relation
`CONTAINS` from the containing entity to the contained entity.

### Formal claim

```text
Entity/Graph Syntax > Relation//IS_CONTAINED_BY
Entity/Graph Syntax > Relation//CONTAINS
```

## Details

IS_CONTAINED_BY is the direct child-to-parent direction; CONTAINS is its derived
inverse and is not independently authored. For this pair, the derived CONTAINS
link reverses the endpoints of the stored IS_CONTAINED_BY link.

Endpoint permissions are separate constraints, not part of this definition. Existing Scope Unit capability is described by CA-R-1757; CA-R-1656, CA-R-1756 and CA-R-1660 govern parent cardinality, immediate ownership and structural-parent direction. Atom containment capability and its default are governed by CA-R-1945, with the existing Plan, Workflow and Step permissions in CA-R-1990, CA-R-1991 and CA-R-1992. Containment does not make a contained Atom part of the containing Atom's Claim or change its owning Scope Unit. This definition does not implement or require a construction graph projection.


## Notation for subject

```text
>
```

