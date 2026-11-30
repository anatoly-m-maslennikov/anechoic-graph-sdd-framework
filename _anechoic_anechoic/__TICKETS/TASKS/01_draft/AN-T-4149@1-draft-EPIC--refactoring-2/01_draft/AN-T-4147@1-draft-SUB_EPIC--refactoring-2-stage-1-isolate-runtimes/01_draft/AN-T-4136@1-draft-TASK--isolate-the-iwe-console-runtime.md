---
atom_family: TKT
atom_id: AN-T-4136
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

Isolate the IWE Console Runtime

## Work

Isolate C43 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep IWE Web and its Backend available through the current public
query and lifecycle paths. Exercise the real client boundary.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Implementation

C43 runs at Layer 6, peer-closed, under AN-S-3046@11. C45 uses
the C15 Kernel HTTP contract and calls C59 database operations and
C66 worker runs across processes. C61 shares the source-language
classifier through C15 with C19. AN-S-3045@39 names the approved
Package grants. AN-S-3059@71, AN-S-3047@38, AN-S-3082@39,
and AN-S-3055@41 declare the callers' contracts.

IWE Web calls C21 for Tool and Workbench HTTP operations.
AN-T-4141 tracks those same-layer calls.

## Verification

117 C43 production Python files compiled. C45 process and
admission entries and the C61 graph entry loaded with other
Runtime implementation imports blocked. All 21 focused tests
and 23 host integration tests passed, including the real Backend
and MCP sockets. Manifest Code Access reported zero violations.

C63 Static passed 69 tests with Import Ownership and Manifest
Code Access required. Static reported 505 child-to-ancestor
imports across the checkout. Their cleanup remains in the Epic.

## Local Release

C63 run `stage1-4136-main` qualified
`265c1ec027e232ff8f7afaec59420785129c34ac`.
Preflight, Static, Dev E2E, and packaged smoke passed on that
revision. All 123 browser cases passed. Packaged smoke reused
the Dev E2E database.

The pinned target Manifest SHA-256 was
`63c51090ac1c213a9591cabe327a44e7a57868ca10e84db6b0aa94bb7105dd4b`.
Image
`sha256:cb05be173faee55cbcd917338056f42cf5d772ccfbc9f2d2dcdfc788b4cc871c`
replaced the previous runtime on port `7777`. MCP reached Ready at
`2026-11-30T13:15:04.798+00:00`, 1081.263 seconds after release start.
The replacement container has a 3 GiB RAM limit.

Workbench returned 56,067 Atoms, including 50,337 Archived, with
zero ingestion issues. Import Graph returned 3,356 `import_nodes`,
14,627 `module_imports`, and 41,888 `import_edges`. All six
Manifest versions above were active in Workbench.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4136-main.md`
records the exact container and gates. C63 reported
`completed_with_cleanup_pending` for older resources.
