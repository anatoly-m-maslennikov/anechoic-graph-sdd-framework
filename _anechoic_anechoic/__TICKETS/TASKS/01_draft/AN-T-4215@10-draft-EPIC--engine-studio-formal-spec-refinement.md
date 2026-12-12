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
  - AN-T-4215@9
state:
  status: draft
  version: 10
  updated_at: '2026-12-10T16:13:49.338853+00:00'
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


## Model to Lean stage 2

Use AN-T-4320 to update the Lean Model in this order.

1. Update the Model, Template declarations, and canonical and Project Model rules.
2. Implement the shared validators. Check accepted and refused Model declarations and Atoms with randomly generated cases. Compare existing per-Manifest checks before retiring them.
3. Migrate the Manifests after validation passes. Preserve authored content and exact references. Inventory each Seed operation and update its live references to its Endpoint before retiring the Seed ID.
4. Rebuild the Model tree. Fix invalid roots, missing parents, duplicates, and other confirmed findings. Require exactly two roots, `Anechoic Canonical Model` and `<Project name> Structure`. Permit one additional root, `<Project name> Model`, when the Project declares a Model.

Record the validation results, migration coverage, and rebuilt tree in the Epic worklog.

### Ontology Beta Manifest refinements

- Use a Derived Property Manifest for a computed Property and a Derived Relation Manifest for a computed Relation, including a counterpart. Reuse the Property and Relation declarations. Check that each template matches its declaration's Authority.
- Keep rules that concern the Model itself or one entity in its owning Manifest. Declare File Name and Path under their direct owner. Keep Atom revision uniqueness in a Population Constraint Manifest.
- Give every Ontology Manifest a formal direct parent. Import the parent module and open the parent namespace. The Canonical Model root imports only the Lean eDSL. Validate the resolved parent and any additional imports across the ontology.
- Select each Model validator from the verified Manifest template and its elaborated Lean declaration. Remove the duplicate filename registry. Refuse wrong declaration types and missing validators. Verify that the same Manifests pass and the compiled Model tree stays the same.

## Done when

The complete set is authored, its expected Components and Entries each have an owner and exact references, and the linked Lean Specs compile. Record the inventory, MVP wiring, reuse and removals, review results, and open findings in the worklog.

The Model to Lean stage 2 work includes local Model validation, Manifest migration, and rebuilding the Model tree. Runtime adoption, runtime qualification, promotion, and release remain separate.


## Ontology Blueprint Beta and Lean Ontology Engine migration

Migrate the existing Beta root C222 under its name Ontology Blueprint Beta, with Lean Ontology Engine as its compiler and validator. Inventory the beta Manifests and their source references. Map Model declarations, Properties, Relations, Axes, Constraints and templates to the Lean Model. Record missing and conflicting definitions.

Migrate the beta ontology and its Lean engine in bounded increments. Automate repeatable inventory, source-reference checks and validation. Preserve C222 and the meaning of existing Model declarations. Generate artifacts from their authoritative sources.

Verify the Lean suite, generated Model tree, and accepted and refused cases on the same candidate. Record uncovered cases and source differences. This scope does not include migration of the active Project Model, other Studio components, production deployment or release.

### Ontology verification coverage

- Require a valid instance for each concrete Template in the compiled Model. Check inherited Properties and Instance Constraints.
- Change one rule at a time in test inputs. Run the same decision cases against the original and changed Models. Report the rule, the case that detects the change, and any change that preserves all case results.
- Keep accepted and refused cases with expectations from Operator decisions. Cover required Properties, Relation endpoint domains, and lifecycle transitions. Keep Population Constraints separate.
- Run the coverage checks with Lean and retain the report in the Epic worklog. Report unchecked rule families and any undetected changes.
