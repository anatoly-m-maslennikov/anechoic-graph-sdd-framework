---
atom_family: TKT
atom_id: AN-T-4135
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T15:01:28+00:00'
---

## Summary

Isolate the API Mixer Beta Runtime

## Work

Isolate C91 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Preserve query, Tool and job endpoints. Call Orchestrator Beta
and the Database Server through their declared interfaces.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Runtime boundary

AN-S-4809@13 declares C91 as Layer 5, peer-open. C91 owns API
readiness and routes requests to C68 jobs and the shared peer
owner, and to C71 for database operations. Its direct and shared API
entry points use private Unix sockets.

C15 owns the Current Tool HTTP path, request model, and descriptor
adapter. AN-S-3045@38 records the approved symbol and Package
grants. C21 AN-S-3044@79 and C45 AN-S-3059@70 bind their callers to
that contract. C91 keeps the Beta `/tools` interface.

## Verification

All 23 production files compiled. The direct API, shared API, and
export tools loaded with other Runtime implementation imports
blocked. All 52 C91 tests passed, including live watcher recovery,
lifecycle, and query operations over real process boundaries.

Current and Beta OpenAPI output matched the previous bytes. The
generated query contract passed its freshness check. The packaged
Current OpenAPI also matched the previous export byte for byte.

The two C91 test imports from ancestor `__shared` entries now use
the exporter CLI. The resolved scan found zero in C91. C63 Static
reported 505 across the checkout, including 268 in earlier Stage 1
Runtimes tracked in AN-T-4147.

## Local Release

C63 run `stage1-4135-main` qualified
`c70aa6a45bf48175b36098a70902f7a6a25af268`. Preflight, Static,
Dev E2E, and packaged smoke passed on that source. Static required
Import Ownership and Manifest Code Access.

Three attempts stopped because the live Project inventory changed
during qualification. The coordinated attempt passed 122 of 123
browser cases. C63 retained those results and reran only
`edited_run`, which passed. Packaged smoke reused the Dev E2E
database and the prepared image.

The pinned target Manifest SHA-256 was
`63c51090ac1c213a9591cabe327a44e7a57868ca10e84db6b0aa94bb7105dd4b`.
Image
`sha256:79570803293f831f8af849720655f2de9670ce5370a57e5b13504b072b2efebe`
replaced the previous runtime on port `7777`.
MCP reached Ready at `2026-11-30T12:03:13.356+00:00`.

Workbench SQL returned 56,059 Atoms, including 50,330 Archived,
with zero ingestion issues. The enabled Import Graph returned
3,355 `import_nodes`, 14,627 `module_imports`, and 41,892
`import_edges`. Workbench admitted AN-S-3045@38 and AN-S-4809@13
as Current.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4135-main.md`
records the exact container and gates. C63 reported
`completed_with_cleanup_pending` for older resources.
