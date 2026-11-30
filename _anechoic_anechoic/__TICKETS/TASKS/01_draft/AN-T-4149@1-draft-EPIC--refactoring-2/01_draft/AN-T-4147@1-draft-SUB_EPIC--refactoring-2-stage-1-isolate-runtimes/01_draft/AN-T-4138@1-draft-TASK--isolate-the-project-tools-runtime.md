---
atom_family: TKT
atom_id: AN-T-4138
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

Isolate the Project Tools Runtime

## Work

Isolate C19 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Preserve the Project Test Suite entry points and use declared
interfaces for Studio and MCP test operations.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Implementation

AN-S-3055@42 declares C19 as Layer 6, peer-open. The Test Suite
owns test execution, reports, functional history, and disposable
test Projects. C19 uses declared process calls for source analysis,
Project admission, MCP, and formal verification.

The Manifest test fixture uses its local strict dataclass and Tier
check. The revision removes its direct C75 import and the matching
import allowance. C19 test fixtures retain the test-only watcher
patch in consumers' test processes.

## Verification

All 54 C19 Python source files compiled on the sealed candidate.
Both Test Suite launch forms and the Manifest fixture acceptance
and refusal checks passed with peer implementation imports blocked.

All 50 selection, lifecycle, and MCP fixture caller tests passed.
The 16 focused Project Tools tests passed. A separate check
blocked peer imports in C19 and used a real C75 subprocess to
resolve the Project's Component folders.

## Local Release

C63 run `stage1-4138-main` qualified
`d4a06f68c50fed44bd330d214c88c527d6cd4852`.
Preflight, Static, Dev E2E, and packaged smoke passed on that
revision. Static passed 69 tests with both import checks
required. All 123 browser cases passed on the first run.
Packaged smoke reused the Dev E2E database.

The pinned target Manifest SHA-256 was
`63c51090ac1c213a9591cabe327a44e7a57868ca10e84db6b0aa94bb7105dd4b`.
Image
`sha256:feb397fe7bb4fcabb864ef43a3819c074055dfb50ad34beb865d98bbf8ae4f93`
replaced the previous runtime on port `7777`. MCP reached Ready
at `2026-11-30T15:22:10.642+00:00`, 995.209 seconds after release
start. The replacement container has a 3 GiB RAM limit.

Workbench returned 56,084 Atoms, including 50,339 Archived, with
zero ingestion issues. Import Graph returned 3,357 `import_nodes`,
14,650 `module_imports`, and 41,942 `import_edges`. Workbench
admitted AN-S-3055@42 as Current.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4138-main.md`
records the exact image and gates. C63 reported
`completed_with_cleanup_pending` for older resources.
