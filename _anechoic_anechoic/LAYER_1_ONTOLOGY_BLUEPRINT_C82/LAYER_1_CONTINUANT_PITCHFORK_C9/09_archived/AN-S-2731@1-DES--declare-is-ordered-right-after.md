---
atom_family: SPEC
atom_id: AN-S-2731
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 1
  updated_at: 2026-11-05 22:47:24 +0400
---

## Summary

Declare IS_ORDERED_RIGHT_AFTER

## Claim

### Prose Claim

The Host and Target are declared model Properties of the same immediate bearer, selected from the applicable Atom.Header or Atom.Content Property structure. The Host follows the Target immediately in the declared sibling order. Ordering is acyclic; each Property has at most one immediate predecessor and at most one immediate successor. The inverse alias IS_ORDERED_RIGHT_BEFORE reverses that reading; it denotes the same ordering fact.

`x ;> y` means x is immediately before y, in the order x; y. `x <; y` means x is immediately after y, in the order y; x. These Relations specify model Property order; they do not create runtime Property instances or copy facts.

### Formal Claim

```CFEL
# model
$host ((IS_ORDERED_RIGHT_AFTER)) $target;

Relation//IS_ORDERED_RIGHT_BEFORE ((IS_INVERSE_ALIAS_FOR)) Relation//IS_ORDERED_RIGHT_AFTER;

alias(Relation//IS_ORDERED_RIGHT_AFTER) == "<;";

alias(Relation//IS_ORDERED_RIGHT_BEFORE) == ";>"
```

## Semantics

IS_ORDERED_RIGHT_AFTER relates a model Property to its immediately preceding sibling Property.
