---
atom_family: TKT
atom_id: AN-T-4133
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

Isolate the Workers Beta Runtime

## Work

Isolate C69 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Preserve jobs and lifecycle results through their process interfaces.
Keep the existing Realization Graph implementation for this Checkpoint.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Runtime boundary

AN-S-3334@43 declares C69 as Layer 4, peer-closed. Its three process
entry modules serve Atom capture and staged generation, cold
lifecycle, and warm Ticket delta and indexed lifecycle. C69 owns
private snapshots, staging, and receipts. C31 performs Atom writes.

C61 owns the existing Python Graph builder and beta analysis in
AN-S-3082@38. C69 calls the enriched builder and its input witness
through named CLI contracts. C61 also retains the base builder
used by the Kernel. C61 captures and analyzes one source view.

C69 uses C30 adapters and C15 shared types. Compiler and schema
files remain read-only cache evidence. AN-T-4141 verifies the
upward call from C69 to the Graph service under C43.

## Verification

Four C69 entry modules loaded with foreign Runtime implementation
imports blocked. All 19 focused Worker cases passed. The graph
build, reuse, and failure checks ran in temporary Projects with
real processes, including Lean-backed refresh after a source edit.

All 41 focused C61 Graph cases and 23 subtests passed. On one
frozen Python and TypeScript fixture, old and new graph commands
produced identical JSON rows.

For this Local Release, AN-S-3037@25 restores the default enabled
Import Graph. Keep AN-S-3037@24 as the archived predecessor.

## Local Release

C63 run `stage1-4133-main` qualified
`5eb49e33b8adefeb715e6cf986a0ad47ed9be1b7`. Preflight, Static,
Dev E2E, and packaged smoke passed on that source. Static required
Import Ownership and Manifest Code Access. All 123 browser cases
passed on the first attempt, including the enabled Graph rebuild.
Packaged smoke reused the Dev E2E database.

The pinned target Manifest SHA-256 was
`63c51090ac1c213a9591cabe327a44e7a57868ca10e84db6b0aa94bb7105dd4b`.
Image
`sha256:ba7af602ca35aba474ca903c838a55918c3fc86b88f1f9249ec62643dac64942`
replaced the previous runtime on port `7777`. MCP reached Ready at
`2026-11-30T10:09:05.192+00:00`.

Workbench SQL confirmed 56,049 Atoms, including 50,322 Archived,
with zero ingestion issues. The live Graph had 3,353 rows in
`import_nodes`, 14,627 in `module_imports`, and 41,904 in
`import_edges`. Workbench admitted AN-S-3037@25, AN-S-3082@38,
and AN-S-3334@43 as Current.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4133-main.md`
records the gates and running container. C63 reported
`completed_with_cleanup_pending` for retained test images and a
container with unproven Project ownership.
