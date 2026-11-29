---
atom_family: TKT
atom_id: AN-T-4153
container:
  component: C30
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T15:05:04+00:00'
---

## Summary

Integrate Rust Atom capture into Studio Workbench

## Objective

Use Rust for file reads, hashing, and carrier parsing on the live Studio
Atom load path. Pass typed staging data through the C30 `capture_native`
boundary. Use DuckDB for bulk admission, projection, and operational
state updates. IWE Console and MCP query the admitted projection.

## Component structure

- C30 Adapters owns source capture. The Rust helper writes `stg` with
  typed carriers, source evidence, and capture failures.
- The existing Python Structure and Model build reads the relevant
  Manifest and declaration rows from `stg`. C75 Spec Engine, through
  C51 Formal Model, supplies the effective Model rules. Python refreshes
  the private admission inputs from the admitted Structure and Model.
- The Kernel owns DuckDB admission and publication. C59 is the
  `capture_native` caller in the Studio handoff. C71 Database Server,
  under C67 Kernel Mixer Beta, contains the existing typed admission,
  delta, and `ops` SQL that this work can reuse.
- C43 IWE Console and C21 MCP read the published Workbench projection.

Use set-based DuckDB SQL for admission and operational updates. Add
Rust to this stage only when DuckDB cannot express the required
operation or a benchmark shows that the SQL path misses the performance
target. Keep the admitted Project Model as the source of the rules.

## DuckDB admission inputs

Rust writes typed carrier rows and capture failures to `stg`. The Python
components that prepare the Structure and Model read the relevant parsed
Manifest and Model declaration rows from those tables. C30 and the Model
compiler use the staged metadata, body, and source evidence from the same
capture. Python loads the admitted Component rows and effective Model
rules into the private admission tables.

| Table | Input |
| --- | --- |
| `int_admission_components` | Component IDs, parent IDs, paths, and Manifest references |
| `int_admission_relations` | Allowed Relation types, endpoint rules, cardinalities, and inverse types |
| `int_admission_templates` | Template IDs, applicable Atom types, and template rules |
| `int_admission_fields` | Effective Header and Content field paths, types, required fields, and constraints |
| `int_admission_allowed_values` | Typed allowed values by field and scope, including Status domains |

Reuse existing intake tables where they carry equivalent data. Bind
the rule inputs to the admitted Model and Structure digests. Python
refreshes the rule tables when either digest changes. File-only updates
reuse the current rules.

DuckDB joins the staged carriers to the rules and publishes admitted
Atoms and Relations to `mrt_*`. It derives `biz_*` views and aggregates
from admitted rows. It records issues, affected paths, and generation
checkpoints in `ops_*`.

## Work

1. Extend the existing C30 boundary to give Studio parsed carrier values
   and source evidence from Rust. Reuse the selected file inventory and
   the parsed metadata and body. Eliminate a second filesystem scan and a
   second YAML parse.
2. Reuse the Kernel's typed DuckDB intake for `stg → mrt`. Use SQL joins,
   grouping, and bulk writes for projection shaping, duplicate checks,
   Relation endpoint matching, and replacement of affected rows. Apply
   the admitted Project Model and preserve existing validation and
   source-error reporting semantics.
3. Reuse the DuckDB `ops` tables for ingestion issues, change sets, and
   restart checkpoints. Commit successful generation metadata with
   its Atom and Relation rows. Keep the last complete projection
   queryable if a publish fails.
4. Compare the Python and Rust paths on the same frozen full Project with
   the same admitted Model. Compare exact Ref and source-path inventories,
   Status, Summary, admitted Relation edges, and source errors.
5. Exercise cold startup, an unchanged restart, offline add, edit, and
   delete, and a watcher update. Use the same Workbench SQL endpoint
   for both lanes and disable the Realization Graph in both.
6. Measure elapsed time from launch or the triggering change through the
   first complete SQL result. Record capture, Model evaluation, and SQL
   admission time. Report foreground Ready and Archive completion
   separately. Use a disposable Workbench instance on an isolated port.

## Starting evidence

AN-T-4099 delivered Rust staging. AN-T-4144 compares Rust staging
readiness with Python Workbench readiness. The new comparison uses the
same published Workbench projection in both lanes.

The current Rust helper stages raw `header_yaml` and `body` in
`parsed_files` and capture failures in `failed_files`. The C30 integration
must define the parsed values and source evidence it passes to Studio.

C71 already stages typed rows in `int_admission_atoms` and applies delta
joins against admitted References. It stores ingestion issues and
generation checkpoints in `ops`. Extend these paths where parity and
measurement support more work in SQL.

AN-T-4087 owns v0.5.0 qualification on Current. That qualification
uses the existing Atom load path with the Realization Graph disabled.

## Done when

Studio loads Atoms through the C30 Rust capture path in a disposable
packaged Workbench. DuckDB performs bulk admission and projection writes
and records the matching operational state. All parity checks match, and
both paths return the expected foreground and Archive counts through the
same Workbench SQL endpoint. Verify that rule changes invalidate reuse
even when carrier hashes match. Verify that failed publication preserves
the last complete projection and its restart checkpoint. Record the
readiness measurements and any remaining differences.
