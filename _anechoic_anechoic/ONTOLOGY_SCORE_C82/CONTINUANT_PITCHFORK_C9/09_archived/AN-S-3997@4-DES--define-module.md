---
atom_family: SPEC
atom_id: AN-S-3997
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 4
  updated_at: 2026-10-29 07:32:39 +0400
---
## Summary

Define Module

## Claim

A Module is a file-level Implementation component executable by its corresponding language engine, compiled or interpreted as applicable. A Module can implement runtime functionality or evaluations, including tests. Each Module is carried by exactly one File.

### Formal claim

```text
Package > Module
Module > Code Unit
Module ((IS_CARRIED_BY)) File
```

## Semantics

Module identifies the logical component; File is its Carrier. A Module belongs to one Package, including the root Package for an otherwise standalone file. A Code Unit is a construct inside its Module. Logical containment is distinct from filesystem representation.

## Details

