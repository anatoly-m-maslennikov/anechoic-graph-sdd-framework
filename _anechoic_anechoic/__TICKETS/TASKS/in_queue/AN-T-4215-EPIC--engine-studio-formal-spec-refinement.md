---
atom_family: TKT
atom_id: AN-T-4215
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
relations:
  IS_REPLACEMENT_FOR:
  - AN-T-4215@1
  - AN-T-4215@2
  - AN-T-4215@3
  - AN-T-4215@4
  - AN-T-4215@5
  - AN-T-4215@6
  - AN-T-4215@7
  - AN-T-4215@8
state:
  status: in_queue
  version: 9
  updated_at: '2026-12-04T08:51:20.438301+00:00'
---
## Summary

Engine Studio formal spec refinement

## Objective

Create the complete formal Spec set for Programmatic Beta.
Specify the first working MVP that wires the new DB Kernel and Atom
Lifecycle Tools into the existing framework with the smallest changes
to its code and caller interfaces.

## Scope

- Cover every Programmatic Beta root Component, subcomponent, API Endpoint, and Component Seed. Include the shared Lean Model declarations these Specs use.
- Give every Component a short Purpose and formal Identity, Boundaries, API Contract, and Solution. Declare ownership, access, dependencies, Runtime scope, and resource limits in Boundaries.
- Give each API Endpoint and Seed an Entry Manifest with formal Identity, Contract declaration, and Solution declaration, plus a short Purpose. Declare the inputs, outcomes, and access rules for each admitted operation. Group related endpoints under their owning subcomponents. Target 10 endpoints per Component and cap at 15.
- Limit the DB Server to creating a database, opening a database, and executing SQL. Source Loaders own the source capture, parsing, and staging work removed from the DB Server. Processors own validation, transformations, and derived data.
- Compare the proposed Specs with the existing Specs and code. Remove capabilities from the Beta Spec when the MVP has no approved need for them. Check callers and dependencies before removing a capability. Record the evidence for each removal.
- Author formal declarations in Lean. Target 20 authored statements per Atom and cap at 25. Keep Semantics short and use it to explain the declarations.

## MVP wiring

- Use the Rust DB Kernel through one DB Adapter with explicit RO and RW access. Specify create, open, and SQL execution as the complete Kernel API. Require SQL reads and scoped writes, including atomic transactions, against the same admitted Project database.
- Use the new Atom Lifecycle Tools through the existing Backend and Runtime callers. Preserve the admitted MCP and IWE Console paths through Backend HTTP. Use one File Adapter with explicit RO and RW access.
- Reuse the existing watcher, source capture and parsing, Processor rules, Runtime, Backend, MCP, and IWE Console wherever they satisfy the MVP contracts. Specify the smallest changes needed at their boundaries.
- Map source work removed from the old Kernel to the appropriate Source Loader. Map validation and derived-data work to Processors. Remove unused capabilities from the MVP after checking their callers.
- Record one build and verification path through the real callers, with source references for reused code and the exact changes needed to close each gap.

## Review

Review top down from root Components through subcomponents and Seeds. Check the root Components against each other. On each pass, review the Specs, check them with Lean, compare them with the approved proposal, Operator decisions, and relevant existing Specs and code, then fix confirmed findings. Stop at zero findings or after 10 passes. Record unresolved findings with exact Spec references and ask one focused question at a time when Operator input is needed.

## Done when

The complete set is authored, its expected Components and Entries each have an owner and exact references, and the linked Lean Specs compile. Record the inventory, MVP wiring, reuse and removals, review results, and open findings in the worklog.

Implementation, adoption, compiler and template integration, runtime qualification, promotion, and release are outside this Epic's scope.
