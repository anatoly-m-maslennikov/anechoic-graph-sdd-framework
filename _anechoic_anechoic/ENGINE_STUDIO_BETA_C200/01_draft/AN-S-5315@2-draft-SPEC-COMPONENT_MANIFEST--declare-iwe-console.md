---
atom_family: SPEC
atom_id: AN-S-5315
container:
  component: C200
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---

## Summary

Declare IWE Console

## Purpose

Provide the standalone browser Workspace.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C208"
  parent := "C200"
  name := "IWE Console"
  viewpoint_whitelist := ["SPEC"]
  ordered := true
  layer := some 2
```

## Formal Contract

```lean
import Manifest
import CompleteInventory

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .iweConsole).contract.access

def componentAPI := componentInventory .iweConsole
```
