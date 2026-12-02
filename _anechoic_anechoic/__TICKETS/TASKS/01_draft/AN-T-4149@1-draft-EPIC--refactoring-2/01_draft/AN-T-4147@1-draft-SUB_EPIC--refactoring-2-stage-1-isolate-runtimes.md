---
atom_family: TKT
atom_id: AN-T-4147
container:
  atom: AN-T-4149
priority: 2
context:
  template: task
  label: Sub-epic
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:23:52.137908+00:00'
---
## Summary

Refactoring 2 stage 1 - isolate runtimes

## Objective

Move Studio's Programmatic Components under C15 and isolate their
Runtime implementations. AN-T-4180 tracks the unfinished work and
keeps the original Task Refs and release criteria.

## Task order

1. Move the existing Programmatic Components and remove
   cross-Runtime implementation imports.
   - AN-T-4150 · Move all Programmatic Components under C15
   - AN-T-4152 · Isolate the Kernel Mixer Runtime
   - AN-T-4123 · Isolate the Kernel Mixer Beta Runtime
   - AN-T-4124 · Isolate the Connector Tools Runtime
   - AN-T-4125 · Isolate the Codex Hook Runtime
   - AN-T-4126 · Isolate the Architecture Analysis Runtime
   - AN-T-4127 · Isolate the Single Actions Runtime
   - AN-T-4128 · Isolate the Schedulers Runtime
   - AN-T-4129 · Isolate the Workflows Runtime
   - AN-T-4130 · Isolate the Action Engine Runtime
   - AN-T-4131 · Isolate the Tool Workflows Runtime
   - AN-T-4132 · Isolate the Spec Engine Runtime
   - AN-T-4133 · Isolate the Workers Beta Runtime
   - AN-T-4134 · Isolate the Orchestrator Beta Runtime
   - AN-T-4135 · Isolate the API Mixer Beta Runtime
   - AN-T-4136 · Isolate the IWE Console Runtime
   - AN-T-4137 · Isolate the MCP Runtime
   - AN-T-4138 · Isolate the Project Tools Runtime
2. Continue Model and Manifest migration, the Rust load paths, and
   Runtime call fixes under AN-T-4180 in their original order.

Define the purpose, entry point, state ownership, and named call
contracts of each Runtime before isolating its implementation.
Use working process calls during the import cleanup. Use the Call
Graph in the last step to correct call direction and peer access.

Complete C63 Local Release for each Task before starting the next
Task. Record the exact candidate identity and Local Release receipt
in each Task.

## Reuse during Stage 1

Use the evaluations in AN-T-4202 and its Spec Draft AN-S-5255@1-draft.
Admit a scoped library adoption and rewrite only for a remaining Stage 1
isolation requirement. Identify the existing Task, the owning Component,
and the custom code that the change will delete.

Compare the rewrite with the smallest repair on the same candidate
scope. Use evidence to estimate elapsed time through migration, caller
changes, packaging, parity tests, and successful C63 Local Release,
including gate retries and rework. Require a shorter supported path
through release.

Verify behavior at the actual call and state boundaries, including
Project isolation and failure recovery. Preserve ownership and the
existing acceptance criteria. Use the Component Spec workflow and the
existing per-Task release gate. AN2 owns C63.

### AN-T-4202 review at this update

No candidate has evidence for Stage 1 admission. Keep the unfinished
work and its existing Task Refs under AN-T-4180.

- **AN-T-4203 (C71).** Quack could replace SQL transport. The parallel
  Beta proposal AN-T-4214 still needs packaged DuckPGQ, Project and
  generation isolation, read-only query limits, and retained result
  parity. AN-T-4190 owns C115 and its separate RO/RW, publication,
  Workbench SQL, full-path profiling, and C63 checks.
- **AN-T-4204 (C91).** AN-T-4135 already qualified generated OpenAPI and
  query types. AN-T-4187 moves useful routes, tests and the exporter to
  the supported Backend before retiring C91. Evaluate further client
  generation against that Backend and live Tool admission there.
- **AN-T-4205 (C21).** Keep the existing Python MCP SDK used on the
  AN-T-4137 path. A Rust gateway has no measured deletion or release
  advantage. Preserve live per-Project Tool admission through the
  Backend contract in AN-T-4187.
- **AN-T-4206 (C68).** A server swap must preserve socket access,
  request limits, shutdown, worker recovery and generation admission.
  AN-T-4134 qualified the current path. The review has no evidence that
  a swap beats the remaining AN-T-4168 cleanup through C63.
- **AN-T-4207 (C30).** AN-T-4200 already qualified shared Rust watcher
  delivery. The debouncer review must identify removable code and show
  rename, batching and missed-event parity across Projects.
- **AN-T-4208 (C61).** AN-T-4201 already qualified shared watcher routing.
  Further capture or staging reuse needs full and incremental parity.
  AN-T-4186 owns independent Graph building and verifies SQL parity
  with the separate C61 and C73 responsibilities.

## Programmatic structure

Each executable Component directly under C15 owns one Runtime. C16
Tools groups Runtimes. Each direct non-adapter Tool runs as a separate
worker. Its child Components belong to that worker. C30 Adapters has
no separate Runtime. Declare the owner of each adapter implementation.
C17, C20, and C60 reserve Component positions until they have
implementations.

Keep the initial Runtime split small. Consolidate Components into an
existing Runtime where state, entry points, and release lifecycle fit.
Record the host before moving an implementation. Keep the Tool workers
separate.

`PC` means peer-closed and `PO` means peer-open. Rank is local to each
parent. Declare Runtime call and Component import policies separately.

```md
- C15 PROGRAMMATIC [RUNTIMES_L1]
  - C59 Kernel Mixer [RUNTIME_PC_L1]
    - C62 Manifest Runtime [PO_L0]
    - C66 Orchestrator [PO_L0]
  - C67 Kernel Mixer Beta [RUNTIME_PC_L1]
    - C71 Database Server Beta [PC_L0]
  - C17 CONNECTOR_TOOLS [PO_L2, reserved]
  - C20 APPS [PO_L2, reserved]
  - C49 CODEX_HOOK [RUNTIME_PC_L2]
  - C60 Backend Deck [PO_L2, reserved]
  - C16 TOOLS [RUNTIMES_PO_L3]
    - C30 ADAPTERS [PC_L1]
    - C31 SINGLE_ACTIONS [RUNTIME_PC_L2]
      - C35 ATOM_ACTIONS [PO_L0]
      - C36 SCOPE_UNIT_ACTIONS [PO_L0]
      - C37 PROJECTION_ACTIONS [PO_L0]
      - C38 JOURNAL_ACTIONS [PO_L0]
      - C39 PROJECT_ACTIONS [PO_L0]
      - C40 QUEUE_ACTIONS [PO_L0]
    - C32 SCHEDULERS [PC_L2, reserved]
      - C41 BATCH_SCHEDULER [PO_L0]
      - C42 WORKFLOW_SCHEDULER [PO_L0]
    - C33 WORKFLOWS [PC_L2, reserved]
    - C34 ACTION_ENGINE [PC_L2, reserved]
  - C18 TOOL_WORKFLOWS [PO_L3, reserved]
  - C73 Architecture Analysis [RUNTIME_PO_L3]
    - C74 Implementation Verification [PO_L0]
    - C76 Code and Spec Metrics [PO_L0]
  - C75 SPEC_ENGINE [RUNTIME_PO_L3]
    - C95 Source Adapters [PC_L1]
    - C51 FORMAL_MODEL [PC_L2]
      - C50 FORMAL_MODEL_GENERATOR [PO_L0]
      - C52 GENERATED_MODEL [PO_L0]
      - C53 MODEL_VALIDATION [PO_L0]
    - C93 PROJECT_STRUCTURE [PC_L2]
    - C94 FORMAL_SPECIFICATION [PC_L2]
      - C90 Diagnostics [PC_L1]
      - C83 Spec Reading [PC_L2]
        - C85 Specification Model [PC_L2]
      - C84 Lean Translator [PC_L3]
      - C87 Mermaid Renderer [PC_L3]
      - C92 Test Generation [PC_L3]
      - C86 Translation Validator [PC_L4]
      - C88 Spec Comparison [PC_L4]
        - C89 Delegation Verification [PC_L4]
  - C69 Workers Beta [RUNTIME_PC_L4]
  - C68 Orchestrator Beta [RUNTIME_PC_L5]
  - C91 API Mixer Beta [RUNTIME_PO_L5]
  - C43 IWE_CONSOLE [RUNTIME_PC_L6]
    - C45 IWE_CONSOLE_BACKEND [PO_L0]
      - C910647071 WORKBENCH_BURST_500_RENAMED [PO_L0]
    - C46 IWE_CONSOLE_FRONTEND [PO_L0]
    - C48 CODEX_EXTENSION [PO_L0]
    - C61 IMPORT_GRAPH [PO_L0]
  - C21 MCP [RUNTIME_PO_L6]
  - C19 PROJECT_TOOLS [RUNTIME_PO_L6]
```

C91 calls C68 at L5. C21 uses the IWE Console Backend under C43 at L6.
C19 uses test interfaces from both. Those calls require peer-open
policy on the callers and their declared interfaces.

Resolve the existing C59 imports of C30 as part of the Kernel Task.
Use the declared adapter ownership to place each implementation.

## Child-to-ancestor imports

Include the child-to-ancestor `__shared` import report in C63 Static.
The report counts resolved import statements by depth in implementation
and Test Packages.

AN-T-4135 removes the occurrences in C91. Continue the cleanup in the
already-qualified Runtimes C59, C67, C31, C73, C75, C69, and C68. Verify
that each affected Runtime has zero remaining occurrences and record
the change and release evidence in its Task. The scan found zero in C49.

The first scan found 88 production and 180 test occurrences in those
earlier Runtimes. Move dependencies to their defining Packages or use
the existing process contracts. Preserve behavior and verify each
changed boundary.

## Acceptance

- **Zero cross-Runtime imports.** Source and package dependency
  checks pass. Each Runtime builds and starts with its own
  implementation, declared external dependencies, and local
  contract clients.
- **Peer policies enforced.** A peer-closed caller at rank N reaches
  sibling ranks `< N` on the applicable import or call boundary. A
  same-layer call requires a peer-open caller and a declared contract.
  Component imports also satisfy their Code Access declarations.
- **Manifests migrated.** The admitted Model identifies Component and
  Runtime ownership, local ranks, and separate import and call rules.
- **Rust paths active.** Studio uses Rust for Atom loading and for
  Realization Graph analysis. Verify both through Workbench SQL.
- **Call violations resolved.** The Call Graph provides caller, target,
  contract, and source evidence. Dynamic or ambiguous calls keep their
  unresolved status.
- **Behavior verified across processes.** Test cold startup,
  watcher-triggered refresh, a lifecycle write, and queries through
  IWE Web and MCP on the same Project. Record foreground Ready and
  Archive completion separately.
- **Local Release verified for each Runtime.** Each Task
  has a successful Local Release receipt for its exact candidate.

A successful publication makes the generation and its checkpoint
visible together. A failed publication leaves the previous generation
queryable.

## Related work

Spec Proposal AN-T-4148 describes the runtime contracts and later
architecture. AN-T-4153 covers the Studio Atom capture handoff.
AN-T-4143 covers the Realization Graph hot path. AN-T-4142 covers
Rust to Lean.

## Current integration

The worktree's Refactoring 2 and Rust Tickets use Refs allocated
against the Current carrier inventory. Check both inventories
again before integration to detect subsequent allocations.

AN-T-4150 passed the shorter C63 gate plan. Run
`stage1-4150-short-r5` installed `0.4.4.78` and verified MCP
Ready. AN-T-4150 records the exact source, image, receipt, and
cleanup status.

AN-T-4152 passed the same C63 gate plan. Run `stage1-4152-main`
installed source `b1c99b0b79d6a83fc6e1730915dcd8bccc68551d` on
the primary Project port `7777`. MCP reported Ready and Workbench
SQL returned 55,979 Atoms, including 50,254 Archived Atoms.
AN-T-4152 records the receipt and pending cleanup.

AN-T-4123 passed the C63 gates with Import Ownership and Manifest
Code Access enabled. Run `stage1-4123-main` installed source
`63084163df9555db66fa9d9edbb9129f2007c4d4` on port `7777`.
MCP reached Ready. Workbench SQL confirmed 55,998 Atoms, including
50,272 Archived, with zero ingestion issues.

AN-T-4123 records the exact image, receipt, and pending cleanup.

AN-T-4124 verified that C17 is reserved. Run `stage1-4124-main`
qualified and installed source `7756676d1a915529d86e9c46a4c03626e872c256`
on port `7777`. MCP reached Ready. Workbench SQL confirmed
55,999 Atoms, including 50,273 Archived, with zero ingestion issues.
AN-T-4124 records the exact image, receipt, and pending cleanup.

AN-T-4125 verified C49 as a standalone Hook Runtime. Run
`stage1-4125-main` qualified and installed source
`bb7271d2a25301c7da6311a8b13ce3ea0ed9633d` on port `7777`.
MCP reached Ready. Workbench SQL confirmed 56,000 Atoms,
including 50,274 Archived, with zero ingestion issues.
AN-T-4125 records the exact image, receipt, and pending cleanup.

AN-T-4126 isolates C73 at Layer 3, peer-open. C69 calls C73 for
analysis. C73 calls its Layer 3 peer C75 for formal verification.
C63 run `stage1-4126-main` qualified
`1dbc70a197366ad76ca1d6a5c844df1351e845c9` with both import checks enabled.
The new image is healthy on port `7777`. Workbench SQL returned
56,014 Atoms, including 50,288 Archived, with zero ingestion issues.
AN-T-4126 records the image, receipt, and pending cleanup.

AN-T-4127 isolates C31 at Layer 2, peer-closed. C69 calls its
named lifecycle process for cold and warm requests. C31 calls
C53 for admitted Model data.

C63 run `stage1-4127-main` qualified
`4dd678029e92935512a9dfde07d8abd0ad25f4be` with both import checks enabled.
The new image is healthy on port `7777`. Workbench SQL returned
56,029 Atoms, including 50,302 Archived, with zero ingestion issues.
AN-T-4127 records the image, receipt, and pending cleanup.

AN-T-4128 verified C32 as reserved and qualified AN-S-3070@6.
C63 run `stage1-4128-main` qualified and installed
`a26ed61487d2f3d3d156f1bf24327087fd86554b` on port `7777`.
Workbench SQL returned 56,030 Atoms, including 50,303 Archived.
Studio reported zero ingestion issues. AN-T-4128 records the
exact image, receipt, browser retry, and pending cleanup.

AN-T-4129 verified C33 as reserved and exercised the existing
Atom Lifecycle interface through the C31 process. C63 run
`stage1-4129-main` qualified and installed
`49ac071c2f8c361a13f661c9527d0b06c1efeb34` on port `7777`.
Workbench SQL returned 56,031 Atoms, including 50,304 Archived.
Studio reported zero ingestion issues. AN-T-4129 records the
exact image, receipt, browser retry, and pending cleanup.

AN-T-4130 verified C34 as reserved and exercised an indexed Task
Draft action through the C31 process. C63 run `stage1-4130-main`
qualified and installed `ea05017fbf82a73d11fd4664334c9ba361294d2b`
on port `7777`. Workbench SQL returned 56,032 Atoms, including
50,305 Archived. Studio reported zero ingestion issues. AN-T-4130
records the exact image, receipt, and pending cleanup.

AN-T-4131 verified C18 as a reserved Workflow policy component.
C63 run `stage1-4131-main` qualified and installed
`262b3f063780bb070567e502feda448d1a1a41a4` on port `7777`.
Workbench SQL returned 56,033 Atoms, including 50,306 Archived.
Studio reported zero ingestion issues. AN-T-4131 records the
exact image, receipt, and pending cleanup.

AN-T-4132 isolates C75 at Layer 3, peer-open. Console and Project
Tools call its named processes. The standalone Model generator
calls the legacy selection and output process through C16.
C63 run `stage1-4132-main` qualified and installed
`288249bc817aaedb296b78177c29bc6307da4aa8` on port `7777`.
Workbench SQL returned 56,045 Atoms, including 50,318 Archived.
Studio reported zero ingestion issues. AN-T-4132 records the
exact image, receipt, and pending cleanup.

AN-T-4133 isolates C69 at Layer 4, peer-closed. C61 serves the
existing Python beta Graph build and input witness. C63 run
`stage1-4133-main` qualified and installed
`5eb49e33b8adefeb715e6cf986a0ad47ed9be1b7` on port `7777`.
AN-S-3037@25 enables the Import Graph. Workbench SQL returned
56,049 Atoms, including 50,322 Archived, and 41,904 import edges.
AN-T-4133 records the exact image, receipt, and pending cleanup.

AN-T-4134 verified C68 as Layer 5, peer-closed, with standalone
and shared peer owners and jobs over a private Unix socket.
AN-S-3337@42 names its C69, C71, and C53 process contracts.
The C68 suite passed all 159 cases.

C63 run `stage1-4134-main` qualified and installed
`145b5276ee6d5fe0001d1b15a7836ca9a393c531` on port `7777`.
Workbench SQL returned 56,052 Atoms, including 50,324 Archived,
with zero ingestion issues. The enabled Import Graph returned
41,904 edges. AN-T-4134 records the image, continuation, and receipt.

AN-T-4135 verified C91 as Layer 5, peer-open. Both API entry
points use the declared C68 and C71 process contracts. The C15
Current Tool HTTP contract preserves generated OpenAPI and query
types. All 52 C91 tests passed.

C63 run `stage1-4135-main` qualified and installed
`c70aa6a45bf48175b36098a70902f7a6a25af268` on port `7777`.
The Static report counted 505 child-to-ancestor imports across the
checkout, with zero in C91. Workbench returned 56,059 Atoms and
41,892 import edges with zero ingestion issues. AN-T-4135 records
the exact image, retry evidence, and receipt.

AN-T-4136 verified C43 as Layer 6, peer-closed. C45 and C61 load
independently and use C15 contracts for Kernel HTTP and source
classification. All 21 focused tests and 23 host integration
tests passed. AN-T-4141 tracks IWE Web's same-layer calls to C21.

C63 run `stage1-4136-main` qualified and installed
`265c1ec027e232ff8f7afaec59420785129c34ac` on port `7777`.
All 123 browser cases passed. Workbench returned 56,067 Atoms
and 41,888 import edges with zero ingestion issues. AN-T-4136
records the exact image, active Manifests, and receipt.

AN-T-4137 verified C21 as Layer 6, peer-open. AN-S-3044@80 names
the actual MCP entries and C53 admission call. C21 uses C45
process contracts for both direct and shared Tool traffic.
All 39 focused tests passed.

C63 run `stage1-4137-main` qualified and installed
`d774bf2cacc161c10cc5d0601e427e698c6a0315` on port `7777`.
All 123 browser cases passed. Workbench returned 56,083 Atoms
and 41,946 import edges with zero ingestion issues. AN-T-4137
records the exact image, active Manifest, and receipt.

AN-T-4138 verified C19 as Layer 6, peer-open. AN-S-3055@42
declares the Test Suite entry and state. The Manifest fixture
validates locally. Both Suite launch forms work independently.
All 50 fixture caller and 16 Project Tools tests passed.

C63 run `stage1-4138-main` qualified and installed
`d4a06f68c50fed44bd330d214c88c527d6cd4852` on port `7777`.
All 123 browser cases passed. Workbench returned 56,084 Atoms
and 41,942 import edges with zero ingestion issues. AN-T-4138
records the exact image, active Manifest, and receipt.

AN-T-4162 reduced C59 implementation findings from 28 to zero.
All 100 focused tests passed. Four Test Package findings remain
in AN 3's cleanup scope. AN-S-3047@39 records the approved
private selectors.

C63 run `stage1-4162-main` qualified and installed
`ccff9c3b16382aba1037b4c9a236f68805494696` on port `7777`.
C63 continued after the Dev E2E timeout fix. All 72 Static tests
and 123 browser cases passed. Workbench returned 56,095 Atoms
and 42,002 import edges with zero ingestion issues.

AN-T-4169 removed all 29 C43 implementation occurrences. C63
run `stage1-4169-main` qualified commit `779e8bcc5b`. The image
replaced the prior runtime on port `7777`. Studio reached Ready
with 56,108 Atoms and zero ingestion issues. AN-T-4169 records
the exact receipt and 16 remaining Test Package occurrences.

AN-T-4166 removed all 15 C75 implementation occurrences. C63
run `stage1-4166-main` qualified commit `89512464f4`. Studio
reached Ready on port `7777` with 56,122 Atoms and zero ingestion
issues. AN-T-4166 records the exact receipt and 57 remaining
Test Package occurrences.

AN-T-4165 removed all 45 C31 implementation occurrences.
Across Tools (C16), implementation occurrences fell from 56 to zero.
C63 run `stage1-4165-main` qualified commit `1d9353441c`. Studio
reached Ready on port `7777` with 56,128 Atoms and zero ingestion
issues. AN-T-4165 records the exact receipt and the remaining Test
Package occurrences.

The remaining child-to-ancestor import cleanup is tracked under
AN-T-4180 with the existing C59, C67, C73, C31, C75, C69, C68 and
C43 Task Refs. Their prior implementation receipts remain evidence
in those Tasks.
