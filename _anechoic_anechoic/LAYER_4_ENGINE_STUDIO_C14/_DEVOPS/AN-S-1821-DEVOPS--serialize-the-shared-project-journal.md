---
atom_family: SPEC
atom_id: AN-S-1821
concern:
  subject: "Event Record"
  path: "Model/Graph/Node//Artifact//SSOT//Recorded"
  relation: "is_narrower_than"
container:
  component: C14
tier: 3
context:
  viewpoint: DevOps
state:
  status: active
  version: 33
  updated_at: "2026-11-27T16:16:01.404965+00:00"
---
## Summary

Serialize the shared Project Journal

## Claim

### Prose Claim


the shared Project-control Work Journal's serialization.


The shared Project Work Journal **must** retain its ordered event Records outside the Project Graph across restarts and Graph rebuilds.

With `runtime.journal.storage = "files"` (the default), it **must** serialize them as append-only NDJSON File Carrier segments beneath `_journal/` in the selected Project control root or its registered subdirectories.

With `runtime.journal.storage = "duckdb"`, it **must** use a durable standalone Journal table in the Project DuckDB file. Existing NDJSON history **must** be preserved.

These Carriers represent the same Journal, not separate Journals for Scope Units, Content Roles, workflows, or derived log views.

Use the Project database owner for Journal writes. Cross-process producers submit durable staged events to that owner for import in append order. All on-disk tables **must** use the same Project DuckDB file.

## Details

Encode supplied observations safely and read them as recorded. Append each supplied actual observation independently of Project conformance or prior Journal contents. Preserve historical representations and bytes. Report encoding, read, and write failures as observed. Runtime locks and staging state are separate from Journal history. Runtime logs have their own configured sinks.
