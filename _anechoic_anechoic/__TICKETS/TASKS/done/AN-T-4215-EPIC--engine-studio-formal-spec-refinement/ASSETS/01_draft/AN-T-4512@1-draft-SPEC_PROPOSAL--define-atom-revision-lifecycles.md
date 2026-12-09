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
  updated_at: '2026-12-09T22:02:26Z'
---

## Summary

Define Atom Revision lifecycles

## Scope

Add a Lifecycle Manifest for Spec Atom Revisions and one for Ticket Atom Revisions in Ontology Beta, under Ontology/Occurrent (`ONT/OCCU`). Project Config is outside this change.

## Proposal

### Lifecycle Manifest

Use `Meaning` and one `Formal Manifest` section. Give the shared Lean declaration fields for the applicable Atom family, initial Status, permitted transitions, edit rules, and transition checks. Reference the family's Status declarations for group membership and reuse the compiled Atom validator for Draft exit. Declare population rules in separate Constraint Manifests.

### Spec Atom Revision

- Create each new revision in `draft`. Only a Draft revision may be edited. A Status change and its Derived filename change are lifecycle effects. Promotion also records the replacement links it produces. Preserve the other revision data.
- `active` is Current. `ready` is Future.
- Permit `draft → ready → active → archived`, `draft → active`, and `draft → archived`. Status moves forward and Archived is final. The Draft exit check requires a valid revision with all mandatory Properties filled. The review must resolve how this check applies to a sibling Draft that promotion archives.
- For `draft → ready`, `ready → active`, and `draft → active`, archive every other non-Archived revision of the same Atom ID as part of the promotion, regardless of its Status. Add an `IS_REPLACEMENT_FOR` link from the promoted revision to each revision archived by that promotion, using the exact Atom ID and Version.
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
- The rule archives sibling Drafts regardless of Status. The Draft exit check could refuse the promotion when a sibling Draft is incomplete. Decide whether replacement archival is exempt from the Draft exit check. Confirm separately whether promotion also archives a different Atom ID named by an authored `IS_REPLACEMENT_FOR` link.
- Specify the Ticket predecessor rule and its creation, edit, Draft entry or exit, and archival rules separately from its Current-to-Current transitions.
- Define the comparison of revision data at the lifecycle boundary, including whether tool-maintained State timestamps can change during a status-only operation. The Derived filename must not count as a content change.

### Verification

Check every declared Spec edge and refusal of reverse edges and exits from Archived. Check a Draft promotion with a missing mandatory Property. For each of the three promotions, verify that all other live revisions of the same ID become Archived and that the promoted revision links to each exact archived revision. Include unrelated IDs and already Archived revisions in the input. Check the Derived filename change, rejection of authored edits outside Draft, and duplicate population keys. Check Ticket moves across applicable Current statuses and reject duplicate IDs across them. Reject duplicate Atom ID and Version pairs even across families or statuses.
