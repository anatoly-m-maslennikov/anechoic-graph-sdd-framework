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

Use one DuckDB database per Project. Each schema belongs to one Component, which owns writes to its tables. A table prefix identifies its role.

- `stg_` holds loader output. `stg_ops_` holds loader ingestion issues.
- `int_` holds intermediate data used inside the owning Component.
- `mrt_` publishes data ready for users or downstream Components.
- `ops_` holds operational records.
- `biz_` is reserved for derived business statistics. This proposal defines no `biz_` tables.

| Owning Component | Tables and views |
| --- | --- |
| ANECHOIC Loader | `stg_atoms`, `stg_ops_ingestion_issues_atoms` |
| Implementation Loader | `stg_realization`, `stg_ops_ingestion_issues_realization` |
| Atom Processor | `int_parsed_atoms`, `int_parsed_atom_relations`, `ops_parse_atom_issues`, `mrt_atoms`, `mrt_current_hashes` (view) |
| Canon Processor | `mrt_model`, `mrt_resolved_templates`, `mrt_project`, `mrt_components`, `mrt_endpoints`, `mrt_formal_spec`, `ops_canon_applied`, `ops_canon_attempts`, `ops_canon_compile_issues` |
| Realization Processor | `int_realization_nodes`, `int_realization_edges`, `int_realization_import_sites`, `int_realization_import_occurrences`, `int_realization_call_sites`, `int_realization_call_occurrences`, `mrt_realization` |
| Spec-Code Validator | `mrt_spec_vs_real_conformance` |

### Atom data

`stg_atoms` has a closed column list: `filename`, `filepath`, `header` (JSON), and `content`. Each issue table also has a closed column list. Table DDL manifests define the column contracts.

The Atom Processor combines parsed Atoms and their relations in `mrt_atoms`. It publishes one row per Atom revision, with relations and other calculated fields. The table has required columns and permits Model-derived columns. The exact required column list still needs a decision.

### Canon data and build records

`mrt_project` has one row for the Project in this database. `mrt_formal_spec` publishes boundaries, contracts, and solutions.

Engine Runtime compares live formal-section hashes from `mrt_current_hashes` with `ops_canon_applied`. The Canon Processor records last-applied hashes in the same transaction that publishes a successful build. `ops_canon_attempts` records one row per invocation. `ops_canon_compile_issues` records warnings and errors for Model, Structure, and Formal Spec builds. Each diagnostic refers to its attempt.

### Realization and conformance

`mrt_realization` publishes one row per node with its outgoing relations. The node and edge intermediate tables remain in the Realization Processor schema.

`mrt_spec_vs_real_conformance` records one row per Spec check and Realization subject, with the verdict and evidence. It includes passing and failing checks. A check that could not run has a separate verdict and a reason.

### Console and MCP

Console and MCP share the existing native DuckDB query logging. This schema defines no application query-log or Workspace table.

This proposal revises the Beta physical layout described under AN-T-3463 and AN-T-4179.
