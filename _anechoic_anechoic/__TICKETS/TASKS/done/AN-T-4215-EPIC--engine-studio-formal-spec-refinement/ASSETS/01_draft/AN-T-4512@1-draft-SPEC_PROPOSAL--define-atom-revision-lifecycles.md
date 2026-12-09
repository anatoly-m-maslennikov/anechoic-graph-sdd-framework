---
atom_family: TKT
atom_id: AN-T-4512
container:
  atom: AN-T-4215
context:
  template: spec_proposal
state:
  status: draft
  version: 1
  updated_at: '2026-12-09T22:01:27Z'
---

## Summary

Define Atom Revision lifecycles

## Scope

Add a Lifecycle Manifest for Spec Atom Revisions and one for Ticket Atom Revisions in Ontology Beta, under Ontology/Occurrent (`ONT/OCCU`). Project Config is outside this change.

## Proposal

### Lifecycle Manifest

Use `Meaning` and one `Formal Manifest` section. Give the shared Lean declaration fields for the applicable Atom family, initial Status, permitted transitions, edit rules, and transition checks. Reference the family's Status declarations for group membership and reuse the compiled Atom validator for Draft exit. Declare population rules in separate Constraint Manifests.

### Spec Atom Revision

- Create each new revision in `draft`. Only a Draft revision may be edited. An edit is a change other than Status or its Derived filename. Lifecycle transitions can change Status and the resulting Derived filename while preserving the other revision data.
- `active` is Current. `ready` is Future. An Active revision and a Ready revision of the same Atom ID can coexist.
- Permit `draft → ready → active → archived`, `draft → active`, and `draft → archived`. Status moves forward and Archived is final. A Draft can leave Draft only if the revision is valid, including having every mandatory Property filled.
- When a revision becomes `active`, archive the previous Active revision of the same Atom ID as part of the promotion. The promoted revision becomes the sole Active revision for that ID.
- Across the population, require unique Atom IDs among Active Specs and independently among Ready Specs.

### Ticket Atom Revision

- Use `in_queue` and `in_work` as the working statuses. `in_work` is the new name for the former Ticket `active` status.
- Current includes `in_queue`, `in_work`, `done` for Tasks, `resolved` for Issues, and `canceled`. A revision can move between the Current statuses that apply to it.
- Across the whole Ticket Current group, allow at most one revision per Atom ID, including revisions in `done`, `resolved`, or `canceled`.

### Global identity

Keep the existing separate global `Atom ID + Version` uniqueness rule across all Atom families and statuses. Each family-specific uniqueness rule applies in addition to that rule.

## Details

### Review

- The current Spec Status Values Manifest places `ready` in Draft. Move it to Future. The current population constraint already checks Ready and Active Spec IDs independently. Retain that behavior and update its description.
- The current Ticket Status Values Manifest uses `active` and also includes `complete`. The current uniqueness check covers `in_queue` and `active` only. The new rule must cover the full Current group. Before adoption, inventory Ticket `active`, `complete`, custom statuses, and Asset carriers against the new Status declarations.
- Confirm what happens when a Spec enters Ready and another revision of the same Atom ID is already Ready. Specify the Ticket predecessor rule and its creation, edit, Draft entry or exit, and archival rules separately from its Current-to-Current transitions.
- Define the comparison of revision data at the lifecycle boundary, including whether tool-maintained State timestamps can change during a status-only operation. The Derived filename must not count as a content change.

### Verification

Check every declared Spec edge, rejection of reverse edges and exits from Archived, and rejection when a Draft exit lacks a mandatory Property. Check a valid status-only move with a new Derived filename and reject an authored edit outside Draft. Test one Active plus one Ready revision of the same Atom ID, and reject duplicates within either Status. Check that promotion from Draft or Ready to Active archives the previous Active revision and leaves exactly one Active revision for the ID. Check Ticket moves across applicable Current statuses and duplicate IDs across distinct Current statuses. Reject duplicate Atom ID and Version pairs even across families or statuses.
