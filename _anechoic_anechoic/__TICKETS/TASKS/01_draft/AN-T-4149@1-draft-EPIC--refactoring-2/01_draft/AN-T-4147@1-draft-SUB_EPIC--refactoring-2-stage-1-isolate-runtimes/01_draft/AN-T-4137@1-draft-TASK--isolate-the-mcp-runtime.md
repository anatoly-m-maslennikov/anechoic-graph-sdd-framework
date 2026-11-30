---
atom_family: TKT
atom_id: AN-T-4137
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

Isolate the MCP Runtime

## Work

Isolate C21 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep the MCP catalog, Tool calls and query results available. Use
the Backend call contract and exercise a real MCP request.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Implementation

AN-S-3044@80 declares C21 as Layer 6, peer-open. It names the
actual stdio, local HTTP, and shared HTTP entries and corrects
the image CLI path. The import and export grants match v79.

C53 admits the Project over a socketpair. C21 uses private Unix
sockets to call C45 Tool and Workbench endpoints. C21 retains
MCP transport state and request routing. C45 owns validation
and Tool execution.

No production cross-Runtime imports were found in either
direction. The Console asset path and the launcher commands
remain declared dependencies for the Call Graph. AN-T-4141
verifies the realized calls.

## Verification

All 67 C21 production Python files compiled on the sealed
candidate. Five CLI entries and three import surfaces loaded
with other Runtime implementation imports blocked.

Three test fixtures now resolve source paths under C15.
All 39 focused tests passed, including real stdio and shared
HTTP processes, catalog parity, paged SQL results, caller
context, Project isolation, and refresh.

## Local Release

C63 run `stage1-4137-main` qualified
`d774bf2cacc161c10cc5d0601e427e698c6a0315`.
Preflight, Static, Dev E2E, and packaged smoke passed on that
revision. Static passed 69 tests with both import checks
required. All 123 browser cases passed on the first run.
Packaged smoke reused the Dev E2E database.

The pinned target Manifest SHA-256 was
`63c51090ac1c213a9591cabe327a44e7a57868ca10e84db6b0aa94bb7105dd4b`.
Image
`sha256:2bbd4fb46b08072a84049fdb347e542d6cf57fd92932f27e4620c304b142e6d2`
replaced the previous runtime on port `7777`. MCP reached Ready
at `2026-11-30T14:55:26.972+00:00`, 1404.658 seconds after
release start. The replacement container has a 3 GiB RAM limit.

Workbench returned 56,083 Atoms, including 50,338 Archived, with
zero ingestion issues. Import Graph returned 3,357 `import_nodes`,
14,651 `module_imports`, and 41,946 `import_edges`. Workbench
admitted AN-S-3044@80 as Current.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4137-main.md`
records the exact image and gates. C63 reported
`completed_with_cleanup_pending` for older resources.
