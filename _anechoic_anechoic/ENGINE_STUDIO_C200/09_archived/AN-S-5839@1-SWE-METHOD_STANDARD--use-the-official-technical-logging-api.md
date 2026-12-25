---
atom_family: SPEC
atom_id: AN-S-5839
container:
  component: C200
tier: 2
context:
  template: method_standard
  viewpoint: SWE
state:
  status: archived
  version: 1
  updated_at: '2026-12-19T11:44:07Z'
---

## Summary

Use the official technical logging API

## Purpose

Emit Python technical diagnostics through the standard-library logging API
and the structured record declaration in the Studio technical log record specification . Use the owning
Component's declared logging interface in other languages. Keep protocol
replies and business records on their own channels.

## Formal Standard

```lean
import MethodStandards

open Anechoic.Programmatic

#guard method_standards.contains ⟨.programmaticBeta, .official_logging_api⟩
```
