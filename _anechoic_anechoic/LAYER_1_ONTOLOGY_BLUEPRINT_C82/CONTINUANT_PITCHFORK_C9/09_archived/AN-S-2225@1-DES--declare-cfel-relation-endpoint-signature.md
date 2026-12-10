---
atom_family: SPEC
atom_id: AN-S-2225
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 1
  updated_at: 2026-11-02 08:06:47 +0400
---

## Summary

Declare CFEL Relation endpoint signature

## Claim

### Formal Claim

```CFEL
# model
Operator//RelationEndpointSignature == "$host ((RELATION)) $target"
```

## Semantics

Within a Relation Declaration Formal Claim only, `$host` and `$target`
range over declared model entities or instances, including Carrier and CFEL,
and exclude literals. The signature creates neither a Relation fact nor
instance data. Known endpoint kinds remain typed selectors; this does not extend
untyped variables to other CFEL contexts.
