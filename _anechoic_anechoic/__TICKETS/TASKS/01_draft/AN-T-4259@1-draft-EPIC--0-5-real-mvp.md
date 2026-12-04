---
atom_family: TKT
atom_id: AN-T-4259
container:
  component: C00
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: '2026-12-04T22:52:14.072878+00:00'
---

## Summary

0_5 real MVP

## Objective

Run a real Project through the existing Studio application path. Select
DB Kernel Beta (C115) explicitly and use the direct Atom lifecycle Tools.
Reuse the existing gateway, tool dispatcher, Python source owner, Database
Adapter, and query service. Keep Current as the default.

## Source and wiring

- Use local accepted `amm/dev` at `9f4ac148d060720a6681d4756c8e02be5905ba15`
  as the source baseline.
- The MCP stdio entry point runs through Studio Ingress (C117, AN-S-5302),
  API Backend (C116, AN-S-5301), and the C45 Backend. C45 admits the Project,
  invokes the direct Atom lifecycle Tools, and routes queries through the
  Database Adapter (C112).
- AN-T-4173 and AN-T-4178 identify the direct Atom lifecycle Tools. Use
  `atom_lifecycle_create_draft` for the first real write. The Tool reads
  the admitted lifecycle catalog with the C111 grant. It writes a carrier
  through the existing Python file owner.
- In the accepted implementation, the Python Loader and Transformer own
  source capture and projection. The Python owner publishes a closed
  generation. C115 opens it read-only and serves the selected queries.
  Keep the Project, caller, and operation bindings through this path.

## Component structure

Engine Studio (C14, AN-S-3039) has PROGRAMMATIC (C15, AN-S-3045).
Keep PROGRAMMATIC_BETA as its intended sibling under C14. Move DB Kernel
Beta under PROGRAMMATIC_BETA when the new Component is declared.
Preserve C115 and keep the Python Loader and Transformer in PROGRAMMATIC.

Update declaration placement, bindings, callers, and build and package
inputs when the Component moves. Assign its ID through the declaration
workflow. AN-S-5259@1-draft provides the current C115 declaration baseline.

## First end-to-end path

1. Start a disposable Project through the existing MCP stdio entry point
   with explicit C115 selection. Use the normal launcher and backend.
   Admit the canonical C9 Model so C75 can validate the Task Template.
2. Create a Draft through the advertised lifecycle Tool. Verify the
   returned reference and the carrier at the returned path.
3. Read the new Draft from C115 with `query_run` through the same session.
   Verify the exact reference and Summary. Record the source commit,
   native binary, Tool receipt, query result, and process settlement.

Keep the retention lock separate from the engine's query log file. DuckDB
locks that file while writing it. The lifecycle and query path must start
with both the history owner and the secured reader enabled.

## Database ownership

AN-S-5260@1-draft and AN-S-5261@1-draft describe a target with one live
C115-owned database per Project and separate read-only and read-write
grants. The provisioning owner controls file creation and admission.
The Python owner retains loading, transformation, and rebuild logic.

The first path uses the accepted generation protocol. The live database
handoff and built-in history view need separate evidence. Its acceptance
must show that C115 alone opens the live file and that public queries and
the C111 catalog grant remain read-only.
