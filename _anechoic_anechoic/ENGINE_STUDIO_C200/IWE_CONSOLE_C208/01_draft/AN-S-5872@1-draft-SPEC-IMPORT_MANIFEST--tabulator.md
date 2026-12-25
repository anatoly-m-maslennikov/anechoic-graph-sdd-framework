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

## Formal Identity

```lean
import ImportManifest

open FormalSpec

namespace MainImports.tabulator

def identity : ImportIdentity where
  registry := .npm
  package := "tabulator-tables"
  moduleName := "tabulator-tables"

end MainImports.tabulator
```

## Formal Contract

```lean
namespace MainImports.tabulator

def manifest : ImportManifest := ⟨identity, ["TabulatorFull"]⟩

end MainImports.tabulator
```

## Formal Solution

```lean
namespace MainImports.tabulator

def solution : ImportBinding manifest := ⟨identity.moduleName, manifest.exports, rfl, rfl⟩

end MainImports.tabulator
```
