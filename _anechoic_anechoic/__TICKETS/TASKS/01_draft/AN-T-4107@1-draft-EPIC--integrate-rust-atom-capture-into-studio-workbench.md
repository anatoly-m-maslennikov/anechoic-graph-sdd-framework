---
atom_family: TKT
atom_id: AN-T-4107
container:
  component: C30
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-11-28T19:33:42.462Z'
---

## Summary

Integrate Rust Atom capture into Studio Workbench

## Objective

Use Rust for file reads, hashing, and carrier parsing on the live Studio
Atom load path. C59 calls the C30 `capture_native` boundary, applies the
admitted Project Model, and publishes Atoms and Relations to DuckDB.
IWE Console and MCP query that projection.

## Work

1. Extend the existing C30 boundary to give Studio parsed carrier values
   and source evidence from Rust. Reuse the selected file inventory and
   the parsed metadata and body. Eliminate a second filesystem scan and a
   second YAML parse.
2. Keep Model admission, cross-Atom validation, and source-error reporting
   in their existing owners. Let C59 publish the complete Atom and Relation
   generation in its existing transaction.
3. Compare the Python and Rust paths on the same frozen full Project with
   the same admitted Model. Compare exact Ref and source-path inventories,
   Status, Summary, admitted Relation edges, and source errors.
4. Exercise cold startup, an unchanged restart, offline add, edit, and
   delete, and a watcher update. Use the same Workbench SQL endpoint
   for both lanes and disable the Realization Graph in both.
5. Measure elapsed time from launch or the triggering change through the
   first complete SQL result. Report foreground Ready and Archive
   completion separately. Use a disposable Workbench instance on an
   isolated port.

## Starting evidence

AN-T-4099 delivered Rust staging. AN-T-4102 compares Rust staging
readiness with Python Workbench readiness. The new comparison uses the
same published Workbench projection in both lanes.

The current Rust helper stages raw `header_yaml` and `body` in
`parsed_files` and capture failures in `failed_files`. The C30 integration
must define the parsed values and source evidence it passes to Studio.

AN-T-4087 owns v0.5.0 qualification on Current. That qualification
uses the existing Atom load path with the Realization Graph disabled.

## Done when

Studio loads Atoms through the C30 Rust capture path in a disposable
packaged Workbench. All parity checks match, and both paths return the
expected foreground and Archive counts through the same Workbench SQL
endpoint. Record the readiness measurements and any remaining differences.
