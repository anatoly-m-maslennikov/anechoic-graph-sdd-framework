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
  updated_at: '2026-12-08T18:32:22.576353+00:00'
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

The Atom Header uses `context.viewpoint` for Model Specs. Ontology/Continuant uses `ONT/CONT`. Ontology/Occurrent uses `ONT/OCCU`.

Entity Manifest groups the Node, Relation, Property, and Axis templates. Derived Property Manifest and Derived Relation Manifest specialize their corresponding templates. Property Pattern Manifest declares admissible Property names. Keep Workflow Manifest, Validation Manifest, and one detached Constraint Manifest.

| Template | Additional sections |
| --- | --- |
| Node Manifest | Meaning, Formal Manifest |
| Relation Manifest and Derived Relation Manifest | Meaning, Formal Manifest |
| Property Manifest, Derived Property Manifest, and Property Pattern Manifest | Meaning, Formal Manifest |
| Axis Manifest | Meaning, Formal Manifest |
| Workflow Manifest | Meaning, Formal Manifest |
| Validation Manifest | Formal Manifest |
| Constraint Manifest | Formal Manifest |

A detached Constraint uses the same template whether its Lean declaration checks the Model, one instance, or a population. The declaration uses the corresponding base type. Summary names the rule. Keep rules owned by one Entity in its Entity Manifest.

Derived Property Manifests declare Properties with Derived value Authority. File Name and Path each have a separate Derived Property Manifest under File. Derived Relation Manifests declare computed Relations or counterparts. Lean checks that the template matches the formal declaration's Authority.

A Validation Manifest uses the Ontology/Occurrent Viewpoint. It references the shared Lean checks, declares when they run, and declares the severity and effect of a failed check for that operation. `Error` and `Warning` are validation result severities.

The Project's effective Atom Revision Validation Manifest controls revision checks and their effects. The canonical Manifest makes a broken Header a blocking Error. It also makes a missing Summary an Error on a non-Draft save or promotion. Other broken Content yields a Warning and allows the revision to proceed, including heading and Formal code block violations.

During a formal build, check every Active Manifest in scope against the Stage 2 rules, including untouched Manifests. Skip a Manifest with any validation or compilation issue attributable to it. This includes invalid Header or Content, missing or repeated declared sections, incorrect code block count or language, and Lean errors. Two Lean blocks in a single Formal section make the Manifest ineligible even when both compile.

Report the issue as a Warning. Identify the Manifest by its exact Atom reference, or by its source path if the Header does not establish the reference. Also skip each Manifest that directly or indirectly depends on a skipped Manifest. Report a Warning that identifies the dependent Manifest and the skipped prerequisite. Continue building from the remaining Manifests.

Anechoic Runtime uses a prebuilt Anechoic Canonical Model as its default Model and as the meta-model for every Project Model.

In the Anechoic framework Project, Local Release stages the Current ontology in the delivery folder. The image build compiles the canonical Model from that staged ontology and packages it in the image.

At startup, if the prebuilt canonical Model has changed since the published Project Model was built, Engine Runtime queues a Project Model rebuild even when the Project Manifests are unchanged. The Project uses the new canonical Model while the rebuild runs.

Every resulting Project Model must pass canonical validation before publication. Publish the canonical base with the Project Manifests that passed. Report Warnings for any skipped Project Manifests.

If a valid Project Manifest declares the same qualified Model name as a canonical Manifest, the Project Manifest replaces the entire matching canonical Manifest in that Project's Model. A skipped Project Manifest leaves the matching canonical Manifest in use. If the replacement breaks a dependency of another canonical Manifest, skip the Project override and warn. The warning identifies the override and the broken dependency.

If the build skips every Active Manifest in its Project input, return a build Error. Keep the published Project Model in use if it was built against the running canonical Model. Otherwise, use the running canonical Model by itself.

If otherwise valid Active Manifests in the same Model declare the same qualified Model name, keep the first declaration in ascending Project-relative source path order. Skip each later duplicate and report a Warning that identifies both the retained and skipped Manifests.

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

Component Manifest owns the Component's identity, boundaries, and contract. Solution describes the Component's implementation. Its Formal Endpoints section gives four required fields for each Endpoint: ID, name, input parameter list, and output type. Use an empty parameter list for an Endpoint with no inputs. Take all four fields from its Endpoint Manifest. An entry may include a one-line contract summary as a comment in the Lean block.

Each Endpoint Manifest owns its formal contract and solution. It carries a formal Endpoint ID such as `EP123` in Formal Identity. The Spec Atom still has its own Atom ID and Version.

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

Always validate Project Config Manifests for admission with the prebuilt Anechoic Canonical Model supplied to Anechoic Runtime. For their Project, admitted Manifests may add Model declarations or override any canonical Model Manifest, including Validation Manifests.

The effective Project Model can change the severity and effect of a failed Header or Content check for Atom Revision. Project Config admission and final Project Model validation both use the canonical meta-model.

## Details

### Review findings

1. Inventory existing Seed IDs, boundaries, and Spec Bindings before migration. Map each retained operation to its Endpoint ID and each live reference to the Endpoint it uses. Verify that every declaration has an owner and that the reference migration is complete before retiring the Seed ID.
2. Current carriers use headings such as `Claim`, `Work`, and `Done when`. Report these as Content warnings at revision time when the applicable template omits them. A formal build skips an Active Manifest with undeclared headings, including an untouched legacy Manifest. Preserve the content when adapting a revision to its declared sections.
3. The Model source checker currently expects `Formal Validation` per Manifest. Change that requirement with the move to shared validation so the heading and source checks agree.

### Verification

Test one valid Atom for each template. For each template, verify warnings for missing, repeated, and undeclared headings, subject to the Summary rule. Check that a Draft without Summary uses a filename without the slug segment and that its identity and Version still resolve. Verify that a non-Draft save or promotion without Summary yields an Error. For each Formal section, verify one Lean block passes and a warning reports zero blocks, two blocks, or a block without the `lean` tag. Accept heading-like examples in fenced code. Check that canonical Atom Revision blocks a broken Header with an Error and permits broken Content with a Warning, subject to its Summary rule. Check that a Project Config Validation Manifest can replace Atom Revision and make a broken Header a Warning for that Project. Verify that Project Config admission still applies canonical validation. Verify canonical validation of the combined Project Model before publication, including a case where the Project Manifests pass individually and their combined Model fails. For the Anechoic framework Project, trace the canonical Model from the Current ontology through the delivery folder to the compiled Model packaged in the image. Verify that Anechoic Runtime uses the prebuilt Model for Project Config admission. Check that the build warns and omits a Manifest with a Header, Content, or Lean issue, including a Formal section containing two blocks that compile successfully. Check that the first Stage 2 build warns and skips an untouched Active Manifest with legacy headings. Check that it warns and omits direct and indirect dependents and still compiles an independent valid Manifest. In a partial build, verify publication of the Anechoic Canonical Model with the valid Project declarations and Warnings for the skipped Manifests. Verify that a valid Project override replaces the entire matching canonical Manifest and that other canonical Manifests remain available. Verify that a skipped override leaves the canonical Manifest in use. Check an override that compiles on its own but removes a declaration used by another canonical Manifest. Verify that the build warns, skips the override, and retains the canonical dependency and its dependent. When every Active Manifest in the Project input is skipped, verify a build Error and continued use of the published Model. Repeat without a published Project Model and verify use of the Anechoic Canonical Model with the same build Error. Start with a different packaged canonical Model and unchanged Project Manifests. Verify that Runtime uses the new canonical Model, queues the Project Model rebuild, and uses a new Project Model only after publication against that canonical Model. Reverse the discovery order of two valid Active Manifests that share a qualified Model name. Verify that the same first path wins and that each Warning identifies the retained and skipped Manifests. Check Project Config admission of a Model branch Workflow Manifest and a Header error for a Project branch Component Manifest. Check that Task and Issue labels and navigation numbers leave the same body rule in effect at each depth. Check a Seed with multiple retained operations. Each operation must have its own Endpoint ID. Verify every live reference reaches its intended Endpoint before the Seed ID is retired. Verify that every entry in a Solution's Formal Endpoints supplies an ID, name, input parameter list, and output type that match its Endpoint Manifest. Include an Endpoint with no input parameters and controls for a missing or mismatched field. Check that Endpoint identity, Atom identity, and exact Spec Binding each resolve to the intended record.
