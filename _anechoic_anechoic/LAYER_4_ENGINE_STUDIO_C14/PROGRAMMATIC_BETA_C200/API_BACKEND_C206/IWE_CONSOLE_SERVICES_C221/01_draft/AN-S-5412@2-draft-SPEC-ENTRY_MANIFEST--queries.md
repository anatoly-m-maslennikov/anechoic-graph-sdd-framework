---
atom_family: SPEC
atom_id: AN-S-5412
container:
  component: C221
tier: 2
context:
  template: entry_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 2
  updated_at: '2026-12-05T10:44:36.186734+00:00'
---
## Summary

queries

## Identity

```lean
import CompleteInventory

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

def entryIdentity : EntryIdentity := ⟨.workbench, "queries", .apiGroup⟩
```

## Purpose

Run and inspect SQL and its Results.

## Contract declaration

```lean
def entryContract := (apiGroup "queries" "Run and inspect SQL and its Results." consoleQueryEntries).members
```

## Solution declaration

```lean
def entrySolution := (apiGroup "queries" "Run and inspect SQL and its Results." consoleQueryEntries).solution
```

## Exact member refs

- [AN-S-5382@2-draft](AN-S-5382@2-draft-SPEC-ENTRY_MANIFEST--query-run.md) · query_run
- [AN-S-5383@2-draft](AN-S-5383@2-draft-SPEC-ENTRY_MANIFEST--query-run-saved.md) · query_run_saved
- [AN-S-5384@2-draft](AN-S-5384@2-draft-SPEC-ENTRY_MANIFEST--query-page.md) · query_page
- [AN-S-5385@2-draft](AN-S-5385@2-draft-SPEC-ENTRY_MANIFEST--query-check.md) · query_check
- [AN-S-5386@2-draft](AN-S-5386@2-draft-SPEC-ENTRY_MANIFEST--query-schema.md) · query_schema
- [AN-S-5387@2-draft](AN-S-5387@2-draft-SPEC-ENTRY_MANIFEST--query-rebuild.md) · query_rebuild
- [AN-S-5388@2-draft](AN-S-5388@2-draft-SPEC-ENTRY_MANIFEST--workbench-status.md) · workbench_status
- [AN-S-5389@2-draft](AN-S-5389@2-draft-SPEC-ENTRY_MANIFEST--iwe-console-status.md) · iwe_console_status
- [AN-S-5390@2-draft](AN-S-5390@2-draft-SPEC-ENTRY_MANIFEST--iwe-console-atom-document.md) · iwe_console_atom_document
- [AN-S-5391@2-draft](AN-S-5391@2-draft-SPEC-ENTRY_MANIFEST--view-check.md) · view_check
- [AN-S-5392@2-draft](AN-S-5392@2-draft-SPEC-ENTRY_MANIFEST--view-fetch.md) · view_fetch
- [AN-S-5393@2-draft](AN-S-5393@2-draft-SPEC-ENTRY_MANIFEST--view-run.md) · view_run
- [AN-S-5394@2-draft](AN-S-5394@2-draft-SPEC-ENTRY_MANIFEST--view-run-saved.md) · view_run_saved
