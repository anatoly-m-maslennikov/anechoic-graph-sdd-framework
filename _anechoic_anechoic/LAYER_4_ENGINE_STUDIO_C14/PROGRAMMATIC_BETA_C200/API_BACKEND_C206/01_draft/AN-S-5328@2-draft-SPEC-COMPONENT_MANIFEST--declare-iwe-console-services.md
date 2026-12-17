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

Own session-local Workspace and View state, queries, and retained Results.
Persist SQL Bookmarks in `iwe.bookmarks`. Ending the session clears open
tabs, the selected tab, and unsaved SQL. Project IWE Settings are deferred.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C221',
    layer=3,
    name='IWE Console Services',
    viewpoint_whitelist=['SPEC'],
)
```

## Component Contract

```lean
import Manifest
import EndpointAdmission

open Anechoic.Programmatic.Endpoint

def access := (Anechoic.Programmatic.manifest .workbench).allow

def componentAPI := admittedComponentInventory .workbench
```

## Solution

```lean
import Manifest

open Anechoic.Programmatic

def componentSolution := (manifest .workbench).solution
```
