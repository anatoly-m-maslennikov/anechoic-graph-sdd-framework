---
atom_family: TKT
atom_id: AN-T-4141
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T06:12:07.161017+00:00'
---

## Summary

Fix Runtime calls against the admitted Component Model

## Work

Compare realized calls with admitted Runtime hosts, ranks, peer
policies and named contracts. Correct invalid calls through the
appropriate interface or move responsibility to the declared owner.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Use the admitted Runtime Model to review resolved edges and retain source
evidence for unresolved calls. Use the cross-process and IWE Web and MCP
controls to check the actual routes. Record foreground Ready and Archive
completion separately.

## Definition of Done

- All resolved inter-Runtime calls follow the admitted direction,
  peer policy and named contracts. Record unresolved calls with
  their source evidence and validate the known Runtime entry points
  with cross-process tests.
- Cold startup, watcher refresh, lifecycle writes, and queries from
  IWE Web and MCP pass. Record foreground Ready and Archive completion.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Runtime Call Graph verification

Test Gates compiles the selected Model through C75 and checks C61's
Call Sites against the admitted Structure. C93 applies the same Runtime
host, rank, peer, and named interface rules. Static reports findings as
warnings by default. Kernel no longer owns the Static compiler call.

The frozen Rust and Python captures matched all 123,169 Call Sites.
Both resolved inter-Runtime calls were allowed. Static reported seven
allowed calls and zero denials. It recorded 110,792 unresolved sites
and 365 resolved in-process calls without a unique named interface.

Disposable cold startup reached its first SQL result at 240.96 s.
That result included 5,767 foreground and 50,448 Archived Atoms.
The probe observed both groups together. IWE Web and MCP agreed on
the cold result, the Ticket Draft → In Queue → Active lifecycle, and
the watcher change. The watcher staged one source with Rust and
published one resolved C73 IPC call and one unresolved callback.

## Local Release

C63 run `an-t-4141-runtime-calls` qualified source
`fb107943f3c0ca470ae818b93a633d495c08cc31`. Preflight, 68 Static tests,
Dev E2E with 123 browser cases, and packaged smoke passed. Packaged
smoke reused the Dev E2E database and verified the Rust Atom Loader.

OrbStack installed image
`sha256:b9e00d24be8437ccfa505e3cf3167f6d02eb8c994232b82791aecf34807c6f20`
on port 7777. The release reached Ready at 1,156.708 s. Runtime startup
took 205.528 s and reused the index. MCP reported 56,234 Atoms with zero
ingestion issues. SQL included 50,464 Archived Atoms and 56 parsed Rust
Modules.

Receipt `.anechoic_runtime/simple_local_release/reports/an-t-4141-runtime-calls.md`.

The live Call Graph still describes the prior source in the shared
Project checkout. Check its generation against the integrated source
after the Stage 2 merge. The zero-denial result above applies to the
sealed candidate audit.

Test-only follow-up `8a75fc3868` updates the exact C52 Solution filename
in two fixtures. The focused Lean/Autoform rerun passed 11 tests and six
subtests. This fixture change follows the sealed release source.
