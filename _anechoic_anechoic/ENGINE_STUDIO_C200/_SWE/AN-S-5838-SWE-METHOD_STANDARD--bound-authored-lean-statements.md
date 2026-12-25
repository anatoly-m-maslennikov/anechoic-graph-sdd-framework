---
atom_family: SPEC
atom_id: AN-S-5838
container:
  component: C200
tier: 2
context:
  template: method_standard
  viewpoint: SWE
state:
  status: active
  version: 2
  updated_at: '2026-12-25T08:02:27Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5838@1
---

## Summary

Bound authored Lean statements

## Purpose

Keep each formal Lean Module or extracted Spec unit at 25 authored
statements or fewer. Use the Lean parser and the existing StatementLimit
counting rules. Apply the same check to the formal Specs of descendant
Components.

## Formal Standard

```lean
import MethodStandards

open Anechoic.Programmatic

#guard method_standards.contains ⟨.studio, .formal_statement_limit⟩
#guard formal_statement_limit == 25
```
