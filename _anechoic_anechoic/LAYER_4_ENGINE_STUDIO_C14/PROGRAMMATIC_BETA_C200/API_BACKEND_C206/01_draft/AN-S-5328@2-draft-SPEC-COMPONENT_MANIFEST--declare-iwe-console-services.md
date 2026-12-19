---
atom_family: SPEC
atom_id: AN-S-5328
container:
  component: C206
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

Declare IWE Console Services

## Purpose

Support the Console's SQL workflow with session Workspaces, query Results, and reusable Bookmarks.

## Formal Identity

```lean
import BetaComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C221"
  parent := "C206"
  name := "IWE Console Services"
  viewpoint_whitelist := ["SPEC"]
  ordered := true
  layer := some 3
```

## Formal Contract

```lean
import C221

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .workbench).contract.access

def componentAPI := admittedComponentInventory .workbench

def session_closes (project session : String) (before after : List ConsoleSessionWorkspace) : Prop :=
  after = endConsoleSession project session before
```
