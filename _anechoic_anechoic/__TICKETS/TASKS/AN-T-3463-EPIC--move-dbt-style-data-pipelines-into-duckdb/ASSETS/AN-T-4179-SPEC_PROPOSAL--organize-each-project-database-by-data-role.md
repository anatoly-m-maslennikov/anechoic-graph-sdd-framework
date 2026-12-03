---
atom_family: TKT
atom_id: AN-T-4179
container:
  atom: AN-T-3463
priority: 2
context:
  template: spec_proposal
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-01T00:37:27.100282+00:00'
---
## Summary

Organize each Project database by data role

## Proposed Spec

Use one DuckDB database per Project. A shared runtime selects the database for
the requested Project. Each database holds its own applicable Model, source
and staging rows, published data, and issue records. The applicable Model
combines the canonical ontology with admitted Project Config. The optional
shared Framework catalog remains read-only.

Use SQL schemas for the data roles described by AN-S-3401. The catalog below
replaces the preliminary physical layout in AN-T-3463 if the proposal is
adopted. Keep observed carrier fields separate from normalized and resolved
fields. Use stable join keys to attach source evidence to published rows.

| Schema | Tables | Views |
| --- | --- | --- |
| ontology | `applicable_model` | |
| src | `atom_carriers`, `realization_sources` | |
| stg | `atoms`, `packages`, `realization_files` | |
| int | `archive_role_max`, `archive_version_max`, `atom_reference_lookup`, `realization_nodes`, `realization_import_sites`, `realization_import_occurrences`, `realization_edges`, `spec_bind_entries`, `package_audit`, `code_access_findings`, `state_effect_findings` | `atom_version_max` |
| mrt | `atoms`, `project_structure`, `components`, `component_seeds`, `boundary_declarations`, `issues_atoms` | `tickets`, `atom_references`, `atom_graph_relations`, `packages`, `realization_edges`, `issues_packages`, `issues_realization` |
| biz | `component_metrics` | |
| ops | `ingestion_issues_atoms`, `ingestion_issues_realization`, `work_journal`, `change_log`, `query_log_records`, `live_runs`, `runtime_diagnostics`, `atom_projection_checkpoint`, `realization_scan_cache_version` | `query_log` |
| workbench_results | `query_*` | |

Treat `main.scope_units` as legacy. The published Project Structure uses
`mrt.project_structure`, `mrt.components`, and `mrt.component_seeds`. Check
saved SQL and application callers before retiring the legacy table.

Normalize parsed candidates in `stg`. Resolve imports, tests, and Spec
bindings in `int`. Publish one row per admitted Package in `mrt.packages`.
Expose typed graph edges through `mrt.realization_edges`. Give each import
occurrence a stable key and retain its source location. Preserve distinct
occurrences between the same endpoints. Keep the evidence and DuckPGQ
backing tables separate from the public graph schema.

### Issue names and routing

- Use `ops.ingestion_issues_<subject>` for input failures. The Atom and
  realization tables each cover discovery, read, parse, and validation.
  Record the relative path, failed stage, rule or error code, and
  diagnostic even when no Atom, Package, or graph edge exists.
- Use `mrt.issues_<subject>` for findings on admitted data.
  `mrt.issues_atoms` includes duplicate revisions. The
  `mrt.issues_realization` exposes realization findings.
  `mrt.issues_packages` is its subset with an admitted Package owner.
  Assign a forbidden import to the importing Package. Assign a missing
  test or a missing Spec target in a valid binding to the Package subject
  to that rule. A finding without an admitted Package owner stays visible
  in `mrt.issues_realization`.
- Route unreadable Atom folders and files, malformed Atom carriers, and
  invalid Atom values to `ops.ingestion_issues_atoms`. During migration,
  preserve Current behavior for disallowed Relation types. Keep an
  otherwise valid Atom, omit the disallowed edge, and record an ingestion
  issue. Apply this rule to existing and newly detected cases. A stricter
  rule for Atom admission requires a separate decision.
- Route unreadable realization folders and files, binary content in a
  Python source file, and malformed `spec_bind` inputs to
  `ops.ingestion_issues_realization`.

### Publication and recovery

Use Current admission rules to determine whether an input failure permits
publication or aborts the refresh. When a refresh succeeds, commit the
applicable Model, affected projections, graph data, published findings,
and changes to ingestion issues in one Project transaction. A query sees
one admitted generation.

When a refresh aborts, roll back the candidate. Keep the last admitted
generation queryable if one exists. Record input failures in the appropriate
Project `ops.ingestion_issues_*` table in a separate transaction. Record
runtime failures in `ops.runtime_diagnostics`.

The ingestion tables hold active issues. Repeated detection of the same
issue updates its record. Clear an issue after a successful refresh if
its input passes the failed check, or if a complete scan of the relevant
scope confirms the input left scope. Keep issues for inputs that the scan
could not inspect.

### Migration and verification

- Map each Current table and view to a target or retirement. Preserve
  Workbench result identities and Work Journal durability. Provide
  compatibility views in `main` while existing callers and saved SQL
  need them. Verify that Console SQL discovery exposes the new public
  views and that saved SQL returns equivalent results through required
  aliases. Inventory `main.scope_units` callers and migrate them before
  retiring the legacy table. Verify the legacy `implementation_objects`
  inventory before retiring it or replacing it with a view.
- Compare full rebuilds with incremental refreshes. Verify Atom rows,
  Package rows, graph edges, and issue routing. Include existing and
  newly detected disallowed Relations. Check that repeated imports keep
  separate occurrences and Package findings identify the correct owner.
  Check DuckPGQ registration and traversal before consolidating its backing.
- Use two Projects with overlapping Atom identities and different applicable
  Models. In one Project, verify that a successful refresh publishes an
  otherwise valid Atom and its ingestion issue together and omits the
  disallowed edge. Then force an input failure that aborts a refresh. Verify
  that the prior Model and matching projections remain queryable and that
  the failed attempt records its issue only in the affected Project.
- Retry without changing the failed input and check that its issue appears
  once. Check that a successful recheck clears a resolved issue and a complete
  scan clears the issue for a removed or moved input. Check that an incomplete
  scan retains earlier issues for uninspected paths. Verify that the other
  Project's state stays the same throughout.
