---
atom_family: SPEC
atom_id: AN-S-5328
container:
  component: C206
tier: 1
context:
  template: component_declaration
  viewpoint: SWE
state:
  status: active
  version: 5
  updated_at: '2026-12-25T08:02:27Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5328@4
---

## Summary

Declare inline SQL service for Beta MVP

## Purpose

C221 owns only `query_run` for this release. Admit calls through C206 with
an explicit verified Project binding, and use the issued read-only C209/C202
access. Return correlated inline rows. Do not save SQL or Results, paginate,
export, expose the Console, or take any database write or file authority.
The broader Workbench capability remains Draft.

## Formal Identity

```lean
import StudioComponentIdentity

open Anechoic.Programmatic

def componentIdentity : AuthoredComponentIdentity where
  component_id := "C221"
  parent := "C206"
  name := "IWE Console Services"
  ordered := true
  layer := some 3
  viewpoint_whitelist := ["SWE"]
  order_number := some 1
  execution := some "In-Process"
```

## Formal Access

```lean
import C221

open FormalSpec Anechoic.Programmatic.Endpoint.ReleaseQuery

def access : Api.Access := c221Access
```

## Formal Contract

```lean
open FormalSpec Anechoic.Programmatic.Endpoint.ReleaseQuery

def releaseEndpoints : List (Api.ApcContract access) := [queryOwner]
```
