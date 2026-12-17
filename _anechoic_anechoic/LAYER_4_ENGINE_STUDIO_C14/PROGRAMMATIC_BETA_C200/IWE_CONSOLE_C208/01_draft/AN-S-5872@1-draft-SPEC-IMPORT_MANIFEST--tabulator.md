---
atom_family: SPEC
atom_id: AN-S-5872
container:
  component: C208
tier: 2
context:
  template: import_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 1
---

## Summary

Tabulator Import Manifest

## Purpose

Render the IWE Console results table.

[Upstream API](https://tabulator.info/docs/6.3/install)

## Import declaration

```lean
import ImportManifest

open FormalSpec

namespace MainImports.tabulator

def manifest : ImportManifest where
  registry := .npm
  package := "tabulator-tables"
  moduleName := "tabulator-tables"
  exports := ["TabulatorFull"]

end MainImports.tabulator
```
