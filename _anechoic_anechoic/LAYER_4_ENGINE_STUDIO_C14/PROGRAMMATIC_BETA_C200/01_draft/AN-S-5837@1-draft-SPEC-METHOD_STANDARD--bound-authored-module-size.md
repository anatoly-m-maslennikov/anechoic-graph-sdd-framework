---
atom_family: SPEC
atom_id: AN-S-5837
container:
  component: C200
tier: 2
context:
  template: method_standard
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:06.619589+00:00'
---

## Summary

Bound authored module size

## Purpose

Keep each authored Python, JavaScript, or TypeScript Module at 150
Statements or fewer. Count each Svelte file as one Module. Apply the
counting rules in the programmatic module size policy , including nested bodies and test Modules.

## Formal Standard

```lean
import MethodStandards

open Anechoic.Programmatic

#guard method_standards.contains ⟨.programmaticBeta, .module_statement_limit⟩
```
