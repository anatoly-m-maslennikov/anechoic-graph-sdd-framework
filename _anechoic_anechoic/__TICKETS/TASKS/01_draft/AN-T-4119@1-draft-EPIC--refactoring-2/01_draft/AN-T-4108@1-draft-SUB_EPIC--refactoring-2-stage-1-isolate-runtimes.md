---
atom_family: TKT
atom_id: AN-T-4108
container:
  atom: AN-T-4119
priority: 2
context:
  template: task
  label: Sub-epic
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T12:06:03+00:00'
---

## Summary

Refactoring 2 stage 1 - isolate runtimes

## Objective

Isolate every Programmatic Runtime in Studio. Reach zero imports from
one Runtime implementation into another, including Runtimes written in
the same language. Start with the current Components and implementations.

## Work

Group the existing Programmatic Components under C15 first. Promote
the Rust Atom Loader to the main Studio load path second. Keep the
Realization Graph flow in Python during Stage 1.

Isolate each remaining Runtime in its own Task. Define its purpose,
entry point, owned state, call contracts and peer policy. Check the
actual import and call graph before enforcing the layer order.

Use the current implementations for this stage. Replace all
cross-Runtime implementation imports with named calls, versioned
contracts or structured job inputs and results. Build and start each
Runtime in isolation in CI.

Complete C63 Local Release for each Task before starting the next Task.
Record the candidate identity and release receipt in its Definition of
Done.

## Task order

1. AN-T-4120 · Move all Programmatic Components under C15
2. AN-T-4121 · Promote the Rust Atom Loader to the main Studio load path
3. AN-T-4122 · Isolate the Kernel Mixer Runtime
4. AN-T-4123 · Isolate the Database Server Beta Runtime
5. AN-T-4124 · Isolate the Connector Tools Runtime
6. AN-T-4125 · Isolate the Codex Hook Runtime
7. AN-T-4126 · Isolate the Architecture Analysis Runtime
8. AN-T-4127 · Isolate the Single Actions Runtime
9. AN-T-4128 · Isolate the Schedulers Runtime
10. AN-T-4129 · Isolate the Workflows Runtime
11. AN-T-4130 · Isolate the Action Engine Runtime
12. AN-T-4131 · Isolate the Tool Workflows Runtime
13. AN-T-4132 · Isolate the Spec Engine Runtime
14. AN-T-4133 · Isolate the Workers Beta Runtime
15. AN-T-4134 · Isolate the Orchestrator Beta Runtime
16. AN-T-4135 · Isolate the API Mixer Beta Runtime
17. AN-T-4136 · Isolate the IWE Console Runtime
18. AN-T-4137 · Isolate the MCP Runtime
19. AN-T-4138 · Isolate the Project Tools Runtime

## Programmatic structure

This order uses the existing Components. `PC` means peer-closed and
`PO` means peer-open. Rank is local to each parent. The Runtime call and
Component import policies are declared separately.

```md
- C15 PROGRAMMATIC [RUNTIMES_L1]
  - C59 Kernel Mixer [RUNTIME_PC_L1]
    - C62 Manifest Runtime [PO_L0]
    - C66 Orchestrator [PO_L0]
  - C67 Kernel Mixer Beta [RUNTIMES_PC_L1]
    - C71 Database Server Beta [RUNTIME_PC_L0]
  - C17 CONNECTOR_TOOLS [RUNTIME_PO_L2]
  - C20 APPS [PO_L2]
  - C49 CODEX_HOOK [RUNTIME_PC_L2]
  - C60 Backend Deck [PO_L2]
  - C73 Architecture Analysis [RUNTIME_PO_L2]
    - C74 Implementation Verification [PO_L0]
    - C76 Code and Spec Metrics [PO_L0]
  - C16 TOOLS [RUNTIMES_PO_L3]
    - C30 ADAPTERS [PC_L1]
    - C31 SINGLE_ACTIONS [RUNTIME_PC_L2]
      - C35 ATOM_ACTIONS [PO_L0]
      - C36 SCOPE_UNIT_ACTIONS [PO_L0]
      - C37 PROJECTION_ACTIONS [PO_L0]
      - C38 JOURNAL_ACTIONS [PO_L0]
      - C39 PROJECT_ACTIONS [PO_L0]
      - C40 QUEUE_ACTIONS [PO_L0]
    - C32 SCHEDULERS [RUNTIME_PC_L2]
      - C41 BATCH_SCHEDULER [PO_L0]
      - C42 WORKFLOW_SCHEDULER [PO_L0]
    - C33 WORKFLOWS [RUNTIME_PC_L2]
    - C34 ACTION_ENGINE [RUNTIME_PC_L2]
  - C18 TOOL_WORKFLOWS [RUNTIME_PO_L3]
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

C59 currently imports C30 inside Tools. Resolve that cross-Runtime
dependency before enforcing the order.

## Acceptance

- **Zero cross-Runtime imports.** Source and package dependency
  checks pass. Each Runtime builds and starts with its own
  implementation, declared external dependencies, and local
  contract clients.
- **Peer policies enforced.** A peer-closed caller at rank N reaches
  sibling ranks `< N` on the applicable import or call boundary. A
  same-layer call requires a peer-open caller and a declared contract.
  Component imports also satisfy their Code Access declarations.
- **Behavior verified across processes.** Test cold startup,
  watcher-triggered refresh, a lifecycle write, and queries through
  IWE Web and MCP on the same Project. Record foreground Ready and
  Archive completion separately.
- **Local Release verified for each Runtime.** Each isolation step
  has a successful Local Release receipt for its exact candidate.

A successful publication makes the generation and its checkpoint
visible together. A failed publication leaves the previous generation
queryable.

## Related work

Spec Proposal AN-T-4109 describes the runtime contracts and later
architecture. AN-T-4107 covers the Studio Atom capture handoff.
AN-T-4101 covers the Realization Graph hot path. AN-T-4100 covers
Rust to Lean.
