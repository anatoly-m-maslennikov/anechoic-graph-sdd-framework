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

## Import declaration

```lean
import ImportManifest

open FormalSpec

namespace MainImports.codemirror_sql

def manifest : ImportManifest where
  registry := .npm
  package := "@codemirror/lang-sql"
  moduleName := "@codemirror/lang-sql"
  exports := ["sql", "schemaCompletionSource"]

end MainImports.codemirror_sql
```
