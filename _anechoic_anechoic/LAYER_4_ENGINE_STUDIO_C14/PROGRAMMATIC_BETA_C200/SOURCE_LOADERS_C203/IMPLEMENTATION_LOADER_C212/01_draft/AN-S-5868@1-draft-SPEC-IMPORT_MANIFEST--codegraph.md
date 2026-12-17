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

Index admitted Project source and retrieve graph facts in the Implementation Loader.

[Upstream API](https://github.com/colbymchenry/codegraph/blob/main/site/src/content/docs/reference/api.md)

## Identity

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

## Contract

```lean
namespace MainImports.codegraph

def manifest : ImportManifest := ⟨identity, ["CodeGraph.init", "CodeGraph.open", "CodeGraph.indexAll", "CodeGraph.sync",
    "CodeGraph.getNodesInFiles", "CodeGraph.getCallees", "CodeGraph.close",
    "QueryBuilder.getImportsInto"]⟩

end MainImports.codegraph
```

## Solution

```lean
namespace MainImports.codegraph

def solution : ImportBinding manifest := ⟨identity.moduleName, manifest.exports, rfl, rfl⟩

end MainImports.codegraph
```
