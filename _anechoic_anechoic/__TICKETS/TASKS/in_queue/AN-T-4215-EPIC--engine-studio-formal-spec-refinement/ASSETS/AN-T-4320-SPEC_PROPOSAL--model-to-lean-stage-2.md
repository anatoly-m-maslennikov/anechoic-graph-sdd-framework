---
atom_family: TKT
atom_id: AN-T-4320
container:
  atom: AN-T-4215
priority: 2
context:
  template: spec_proposal
state:
  status: active
  version: 1
  updated_at: '2026-12-08T11:08:23.489318+00:00'
---
## Summary

Model to Lean stage 2

## Scope

Define the Lean template catalog, Atom body sections, and heading validation for stage 2 of the Model to Lean work. This proposal belongs to Epic AN-T-4215 and follows the native Lean Model work in AN-T-4248.

## Proposal

### Atom body

Declare `## Summary` on Atom as `Atom.Content.Summary`. A Draft may omit Summary. A non-Draft revision needs Summary before it can be saved. Derive the filename slug from the authored Summary.

When a Draft has no Summary, omit the entire `--<summary-slug>` segment before `.md`. Keep the Atom ID, Version, Draft marker, and all other applicable filename tokens. Use the authored Summary to derive the slug when it is present.

Each Template Manifest declares its exact top-level Markdown `##` headings after Summary. Every declared section must appear exactly once. A missing, repeated, or undeclared top-level `##` heading violates the Content rules. Heading-like text inside a code fence is content. Use `###` for subsections within a declared section.

Use the word `Formal` in each declared section heading that requires formal content. Each such section contains exactly one code block, fenced and tagged `lean`. Count blocks separately for each section. For example, a Solution has one Lean block in Formal Endpoints and one in Formal Solution.

The Occurrent Validation Manifest for Atom Revision declares the checks and their effects. Existing Current Atoms enter these checks when they are revised.

### Spec · Model Concern branch

Admit the Ontology, Continuant, and Occurrent Lenses. Entity Manifest groups four templates: Node Manifest, Relation Manifest, Property Manifest, and Axis Manifest. Each also has a corresponding Pattern Manifest. Keep Workflow Manifest, Validation Manifest, and one detached Constraint Manifest.

| Template | Additional sections |
| --- | --- |
| Node Manifest and Node Pattern Manifest | Meaning, Formal Manifest |
| Relation Manifest and Relation Pattern Manifest | Meaning, Formal Manifest |
| Property Manifest and Property Pattern Manifest | Meaning, Formal Manifest |
| Axis Manifest and Axis Pattern Manifest | Meaning, Formal Manifest |
| Workflow Manifest | Meaning, Formal Manifest |
| Validation Manifest | Formal Manifest |
| Constraint Manifest | Formal Manifest |

A detached Constraint uses the same template whether its Lean declaration checks the Model, one instance, or a population. The declaration uses the corresponding base type. Summary names the rule. Keep rules owned by one Entity in its Entity Manifest.

A Validation Manifest uses the Occurrent Lens. It references the shared Lean checks, declares when they run, and declares the severity and effect of a failed check for that operation. `Error` and `Warning` are validation result severities.

The Atom Revision Validation Manifest runs the checks when an Atom is revised. A broken Header yields an Error and blocks the revision. A missing Summary also yields an Error when saving a non-Draft revision or promoting a Draft. Other broken Content yields a Warning, including heading and Formal code block violations. A Content Warning allows the revision to proceed.

During a Model build, skip an Active Model Manifest whose required Lean declaration fails to compile. Report a Warning with its exact Atom reference and the Lean diagnostic. Also skip each Manifest that directly or indirectly depends on a skipped Manifest. Report a Warning that identifies the dependent Manifest and the skipped prerequisite. Continue building from the remaining Manifests.

Use shared validation for the compiled Model entity and for an Atom instance against that Model. Run population checks separately. Retire repeated per-Manifest validation sections when the shared checks cover their rules.

### Spec · Project Concern branch

| Template | Additional sections |
| --- | --- |
| Decision | Decision, Details |
| Component Manifest | Purpose, Formal Identity, Formal Boundaries, Formal Contract |
| Solution | Purpose, Formal Endpoints, Formal Solution |
| Endpoint Manifest | Purpose, Formal Identity, Formal Contract, Formal Solution |
| Policy | Policy, Details |
| Axiom | Axiom, Example |

Component Manifest owns the Component's identity, boundaries, and contract. Solution describes the Component's implementation and declares its Endpoints. The Endpoint Manifest declares its own contract and solution. It carries a formal Endpoint ID such as `EP123` in Formal Identity. The Spec Atom still has its own Atom ID and Version.

Merge Component Seed Manifest into Endpoint Manifest. Give each retained operation its own Endpoint ID. Update each live reference to the specific Endpoint it uses. Retire the Seed ID only after those references have been updated. A Spec Binding continues to identify the exact Spec Atom revision. The Component owns its boundaries. An Endpoint's input and behavior rules belong in its contract.

### Ticket

| Group | Template | Additional sections | Example navigation labels |
| --- | --- | --- | --- |
| Tasks | Task | Task, Decomposition, Definition of Done | Task, Epic, Subtask, Sub-epic |
| Issues | Issue | Issue, Details | Bug, Problem, Question, Opportunity, Risk |
| Assets | Work Report | Work log, Resolution | |
| Assets | Analysis Report | Topic, Approach, Results | |
| Assets | Spec Proposal | Scope, Proposal, Details | |

Tasks and Issues can each nest to any depth. The parent relation defines nesting. Labels are open lists and serve navigation only. Any Ticket can have a navigation number independent of Atom ID.

### Project Config

Project Config inherits only the templates in the Spec Model Concern branch, including Workflow Manifest. Inherited templates use the same required sections as their Model branch counterparts.

## Details

### Review findings

1. Inventory existing Seed IDs, boundaries, and Spec Bindings before migration. Map each retained operation to its Endpoint ID and each live reference to the Endpoint it uses. Verify that every declaration has an owner and that the reference migration is complete before retiring the Seed ID.
2. Current carriers use headings such as `Claim`, `Work`, and `Done when`. Report these as Content warnings when the applicable template omits them. Preserve the content when adapting a revision to its declared sections.
3. The Model source checker currently expects `Formal Validation` per Manifest. Change that requirement with the move to shared validation so the heading and source checks agree.
4. Define whether a Solution's Formal Endpoints lists only Endpoint IDs or also binds those IDs to the implementation. Endpoint contracts and Endpoint solutions are declared in their Endpoint Manifests.

### Verification

Test one valid Atom for each template. For each template, verify warnings for missing, repeated, and undeclared headings, subject to the Summary rule. Check that a Draft without Summary uses a filename without the slug segment and that its identity and Version still resolve. Verify that a non-Draft save or promotion without Summary yields an Error. For each Formal section, verify one Lean block passes and a warning reports zero blocks, two blocks, or a block without the `lean` tag. Accept heading-like examples in fenced code. Check that Atom Revision uses its Validation Manifest to report an Error and block on a broken Header, and report a Warning and proceed on broken Content. Check that the Model build reports a Warning and omits an Active Manifest with invalid Lean. Check that it warns and omits direct and indirect dependents and still compiles an independent valid Manifest. Check Project Config admission of a Model branch Workflow Manifest and a Header error for a Project branch Component Manifest. Check that Task and Issue labels and navigation numbers leave the same body rule in effect at each depth. Check a Seed with multiple retained operations. Each operation must have its own Endpoint ID. Verify every live reference reaches its intended Endpoint before the Seed ID is retired. Check that Endpoint identity, Atom identity, and exact Spec Binding each resolve to the intended record.
