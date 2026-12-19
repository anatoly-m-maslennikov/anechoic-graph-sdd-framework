---
atom_family: SPEC
atom_id: AN-S-5871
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

CodeMirror SQL Import Manifest

## Purpose

Provide SQL language support and schema completion in the IWE Console editor.

[Upstream API](https://codemirror.net/docs/ref/#lang-sql)

## Formal Identity

```lean
import ImportManifest

open FormalSpec

namespace MainImports.codemirror_sql

def identity : ImportIdentity where
  registry := .npm
  package := "@codemirror/lang-sql"
  moduleName := "@codemirror/lang-sql"

end MainImports.codemirror_sql
```

## Formal Contract

```lean
namespace MainImports.codemirror_sql

def manifest : ImportManifest := ⟨identity, ["sql", "schemaCompletionSource"]⟩

end MainImports.codemirror_sql
```

## Formal Solution

```lean
namespace MainImports.codemirror_sql

def solution : ImportBinding manifest := ⟨identity.moduleName, manifest.exports, rfl, rfl⟩

end MainImports.codemirror_sql
```
