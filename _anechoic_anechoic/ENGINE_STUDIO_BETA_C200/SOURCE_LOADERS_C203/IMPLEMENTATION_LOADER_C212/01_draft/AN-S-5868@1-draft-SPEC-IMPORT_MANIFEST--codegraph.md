---
atom_family: SPEC
atom_id: AN-S-5868
container:
  component: C212
tier: 2
context:
  template: import_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 1
---

## Summary

CodeGraph Import Manifest

## Purpose

Index admitted Project source and retrieve graph facts for the Implementation Loader.

## Formal Identity

```lean
import ImportManifest

open FormalSpec

namespace MainImports.codegraph

def identity : ImportIdentity where
  registry := .npm
  package := "@colbymchenry/codegraph"
  moduleName := "@colbymchenry/codegraph"

end MainImports.codegraph
```

## Formal Contract

```lean
namespace MainImports.codegraph

def manifest : ImportManifest := ⟨identity, ["CodeGraph.init", "CodeGraph.open", "CodeGraph.indexAll", "CodeGraph.sync",
    "CodeGraph.getNodesInFiles", "CodeGraph.getCallees", "CodeGraph.close",
    "QueryBuilder.getImportsInto"]⟩

end MainImports.codegraph
```

## Formal Solution

```lean
namespace MainImports.codegraph

def solution : ImportBinding manifest := ⟨identity.moduleName, manifest.exports, rfl, rfl⟩

end MainImports.codegraph
```
