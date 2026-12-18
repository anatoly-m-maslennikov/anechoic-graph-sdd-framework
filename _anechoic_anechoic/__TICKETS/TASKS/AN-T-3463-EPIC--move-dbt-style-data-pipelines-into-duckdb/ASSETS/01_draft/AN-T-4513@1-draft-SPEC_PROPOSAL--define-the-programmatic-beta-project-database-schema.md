---
atom_family: TKT
atom_id: AN-T-4513
container:
  atom: AN-T-3463
priority: 2
context:
  template: spec_proposal
state:
  status: draft
  version: 1
  updated_at: '2026-12-14T16:59:03.700Z'
---
## Summary

Define the Programmatic Beta Project database schema

## Proposed Spec

Use one DuckDB database per Project. Each schema belongs to one Component, which owns writes to its tables. Database Maintenance installs the fixed catalog from the owners' Table DDL Manifests. The Atom Processor installs its generated table and Current formal hash view during projection. A table prefix identifies its role.

- `stg_` holds loader output. `stg_ops_` holds loader ingestion issues.
- `int_` holds intermediate data used inside the owning Component.
- `mrt_` publishes data ready for users or downstream Components.
- `ops_` holds operational records.
- `biz_` is reserved for derived business statistics. This proposal defines no `biz_` tables.

| Owning Component | Schema | Admitted tables and views |
| --- | --- | --- |
| ANECHOIC Loader | `anechoic_loader` | `stg_atoms`, `stg_ops_ingestion_issues_atoms`, `stg_ops_load_attempts` |
| Implementation Loader | `implementation_loader` | `stg_realization`, `stg_ops_ingestion_issues_realization` |
| Atom Processor | `atom_processor` | `int_parsed_atoms`, `int_parsed_atom_relations`, `ops_parse_atom_issues`, `mrt_atoms`, `mrt_current_hashes` (view) |
| Canon Processor | `canon` | `mrt_model`, `mrt_resolved_templates`, `mrt_project`, `mrt_components`, `mrt_endpoints`, `mrt_formal_spec`, `ops_canon_applied`, `ops_canon_attempts`, `ops_canon_compile_issues` |
| Realization Processor | `realization_processor` | `int_realization_nodes`, `int_realization_edges`, `int_realization_import_sites`, `int_realization_import_occurrences`, `int_realization_call_sites`, `int_realization_call_occurrences`, `mrt_realization` |
| IWE Console Services | `iwe` | `bookmarks` |

### Stage 1 DDL

Install the ANECHOIC Loader, Atom Processor, and Canon schemas for
Stage 1. Database Maintenance creates the three schemas and applies
the fifteen fixed table definitions. The Atom Processor publishes its
generated table, rows, and Current formal hash view in one transaction.

The Atom Processor stores the Template-admitted formal section text in
`int_parsed_atoms.formal_sections`. The Current hash view joins the
parsed row to its active published revision, hashes each admitted
section's text in DuckDB, and preserves the parsed row's stored time.
C215 owns the separate formal_endpoints key in Current and Last handled.
Adding, editing, or removing an admitted Formal Endpoints section
queues the Formal Spec builder.
Stage 1 publishes the Canon structures and records under the same
owner assignments as the full catalog.

### Atom data

The STG carrier fields are filename, filepath, header JSON, and content
JSON. C211 keeps previous values only for paths whose row version
changes. Generation intervals determine which versions are visible.
C211's load attempt table binds each successful attempt to a generation
and its retention state. Each issue table has a closed column list.
The Table DDL Manifests define the column contracts.

The ANECHOIC Loader parses the carrier format. It writes one attempt row as `started` and settles it as `done` or `failed` when the outcome is known. It writes file-format failures separately. The Atom Processor owns Model validation.

The Atom Processor publishes one row per Atom revision in
`atom_processor.mrt_atoms`. The revision key is
`("Header.Identity.ID", "Header.Revision.version")`. The compiled Model
and resolved Templates determine the remaining flattened columns.
Derive the file carrier's Name and Path from staging. Publish authored
and derived Relations under their canonical names.

Use the Lean-generated DuckDB table definition. Keep row movement from
STG through INT to MRT inside DuckDB. C217's connection-local INT data
carries full projection input and the source path, including invalid
candidates that lack a revision key. Persistent INT tables retain
their existing columns. Track C211's committed path changes and
recompute affected derived Relations. C217 replaces the table on a
physical schema change. For a same-layout change, revalidate under the
new Model and write row differences. The DB Adapter submits one
guarded publication transaction.

Define future BIZ statistics as SQL over published data. A BIZ
definition may use a view or an owner-maintained table. The Model,
Structure, and Formal Spec builders continue to read their admitted
inputs and publish their outputs through the DB Adapter.

### Canon data and build records

The Structure builder publishes `mrt_project` (one row per database), `mrt_components`, and `mrt_endpoints`. Formal Spec publishes boundaries, contracts, and solutions in `mrt_formal_spec`. Derive the To-Be graph from that table when conformance is introduced.

Engine Runtime starts on the bootstrap Model and waits for the initial ANECHOIC load and Atom parsing. It compares live formal-section hashes from `mrt_current_hashes` with `ops_canon_applied`. The Canon Processor records last-applied hashes in the same transaction that publishes a successful build. `ops_canon_attempts` records one row per invocation. `ops_canon_compile_issues` records warnings and errors for Model, Structure, and Formal Spec builds. Each diagnostic refers to its attempt.

Runtime queues work from the changed formal sections. After a Model change
commits, it queues Structure and Formal Spec in order, including when their
own hashes match. The main Model Endpoint is `build_model`; any Component
can call it.

### Realization and conformance

`mrt_realization` publishes one row per node with its outgoing relations. The node and edge intermediate tables remain in the Realization Processor schema.

The deferred `mrt_spec_vs_real_conformance` table records one row per Spec check and Realization subject, with the verdict and evidence. It includes passing and failing checks. A check that could not run has a separate verdict and a reason.

### Console and MCP

Console and MCP share the existing native DuckDB query logging. Open Workspace state, including tabs, the selected tab, and unsaved SQL, resets when the Console session ends. IWE Console Services stores named SQL Bookmarks in `iwe.bookmarks`. Project IWE Settings are for later work.

This proposal revises the Beta physical layout described under AN-T-3463 and AN-T-4179.
