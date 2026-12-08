---
atom_family: SPEC
atom_id: AN-S-4702
container:
  component: C45
tier: 6
context:
  template: action
  viewpoint: DevOps
state:
  status: archived
  version: 6
  updated_at: 2026-11-04 17:55:47 +0400
---

## Summary

Reconcile the DuckDB query Projection

## Operation

### Claim scope

Current and Draft Atom carriers excluding Archived carriers, and their Project-local file-backed DuckDB query Projection.

### Claim
Reconcile the DuckDB query Projection **means** the technical background indexing Action that reads Current and Draft Atom carriers, excluding Archived carriers, into the derived database and updates its Projection without changing source Atoms. Every Current status remains included. It is not a planner, scheduler, orchestrator, query job, ticket, or background query processor.

The Action must:

- parse YAML properties and real Markdown heading paths directly, without a Declaration-to-schema compiler, generic CFEL evaluator, prose interpreter, intermediate JSON file, or third public table;
- derive the current Scope Unit inventory from Current Scope Unit Declarations only; a Draft Declaration remains queryable but does not establish a current Scope Unit;
- store each indexed object's outgoing direct and declared-derived Relations in its own row; source files keep direct Relations only;
- rebuild affected source and counterpart rows, their hashes, and DuckPGQ vertex and edge mappings when a source or relevant Declaration changes;
- refresh the registered property graph before making the new indexed state available to queries;
- refresh the existing file-backed tables and graph under the database-owner lock and finish the successful native write transaction with COMMIT;
- exclude an invalid, unreadable, or unstable source capture with its owned rows and all supported direct and derived graph facts, refresh affected counterpart rows and hashes, write its path, error, and available location to stderr, and continue with unrelated valid sources; and
- emit actual indexed, removed, and excluded-source counts to technical stderr or stdout; reserve stdio MCP stdout for its protocol.

The Action does not retain stale rows for an excluded source, treat a source-file error as deletion, repair a source, return diagnostics as query rows, or automatically resubmit a failed input. A later actual source or relevant Declaration change is new input. A failed index or graph operation writes stderr, returns no partial success, and leaves the owner unavailable until an explicit restart. It does not retry, restore retained rows, swap databases, or perform application rollback. The Action writes no business Journal record.

After a successful refresh, release successful parsed-source caches. Keep existing materialized query results unchanged until the owner closes.
