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
  updated_at: '2026-12-10T06:54:16Z'
---

## Summary

Define Atom Revision lifecycles

## Scope

Define Specification, Ticket, and Project Config Lifecycle Manifests under Ontology/Occurrent (`ONT/OCCU`) in Ontology Beta. The shared edit rule applies to every Atom family.

## Proposal

### Lifecycle Manifest

Use `Meaning` and one `Formal Manifest` section. Give the shared Lean declaration fields for the applicable Atom family, initial Status, permitted transitions, edit rules, and transition checks. Reference the family's Status declarations for group membership and reuse the compiled Atom validator for Draft exit. Declare population rules in separate Constraint Manifests.

### Editing

All Atom revisions can be edited in Draft. Assets can also be edited in Current. An Archived revision cannot be edited, including an Archived Asset.

A permitted Status change also updates the derived filename. Preserve `updated_at` on a Status-only change.
Apply formal and schema validation to the destination revision on every transition from Draft.
Check the resulting population on every transition, after applying any replacement archival.

### Replacement archival

Transitions with replacement archival archive every other non-Archived revision of the same Atom ID and every non-Archived revision named by an `IS_REPLACEMENT_FOR` link from the revision changing status. This includes completed or canceled Tickets and incomplete Drafts. Keep existing links. Add an exact Atom ID and Version link for each archived revision that is not yet linked.

### Spec Atom Revision

- Create each new revision in `draft`.
- `active` is Current. `ready` is Future.
- Permit Draft to Ready or Active and Ready to Active. Draft, Ready, and Active can each move directly to Archived. A transition must change the Status. Replacement archival of a separate Draft revision does not apply the source revision's Draft exit check.
- Apply the replacement rule to `draft → ready`, `ready → active`, and `draft → active`.
- Across the population, require unique Atom IDs among Active Specs and independently among Ready Specs.

### Ticket Atom Revision

Within the Ticket family, the filename code is `T` for Task, `A` for Asset, and `I` for Issue. The Template branch determines the code. An Epic is a Task label. The code is separate from the Atom ID and Version.

- Create every new Ticket revision in `draft`.
- When a Ticket moves from Draft to Current, use `in_queue` if the caller omits the destination. The caller can explicitly choose any Current Status applicable to the revision.
- Apply the replacement rule when a Ticket enters Current from Draft. Moving between Current statuses changes the existing revision's Status.
- Use `in_queue` and `in_work` as the working statuses. `in_work` is the new name for the former Ticket `active` status.
- Tasks and Assets use In Queue, In Work, Done, and Canceled as Current statuses. Issues use In Queue, In Work, Resolved, and Canceled. Done, Resolved, and Canceled form the applicable Complete subgroup. A revision can move between distinct Current statuses that apply to its role.
- A Ticket can be archived directly from Draft or any applicable Current Status. For every parent Task, regardless of label, each live descendant Task must be Done or Canceled.
- Check the complete descendant tree. An empty tree permits direct Archive of a leaf Task. An unavailable tree returns an error.
- Across the whole Ticket Current group, allow at most one revision per Atom ID, including revisions in `done`, `resolved`, or `canceled`.

### Global identity

Keep the existing separate global `Atom ID + Version` uniqueness rule across all Atom families and statuses. Each family-specific uniqueness rule applies in addition to that rule.

### Project Config

Project Config uses the Specification lifecycle, including Draft as its initial Status.

Use the Anechoic Canonical Model to validate Project Config Manifests for admission and to validate the combined compiled Project Model. An admitted Project Config Manifest can replace any canonical Manifest for that Project, including a Lifecycle or Validation Manifest. The Project's Validation Manifest governs its effective Model after publication. Admission and combined Model validation use the canonical rules.

When the effective Project Model adds a Ticket Status to Current and retains the canonical lifecycle and uniqueness rules, apply both rules to that Status as part of the Current group.

## Details

### Review

- Beta now places Spec Ready in Future. The population constraint still checks Ready and Active Spec IDs independently.
- Before adoption, inventory older Ticket `active`, `complete`, custom statuses, and Asset carriers against the new Status declarations.
- Direct Ticket Archive and preservation of `updated_at` carry forward from AN-T-4172. Apply the descendant check to every parent Task on direct Archive.

### Verification

Check every declared Spec edge and refusal of reverse edges and exits from Archived. Refuse a Draft transition when a mandatory Property is missing. For each transition with replacement archival, check archival and exact replacement links for both same-ID and explicitly linked revisions, including an incomplete Draft. Include an unlinked revision of a different ID and an already Archived revision. Check the Derived filename change, rejection of authored edits outside Draft, and duplicate population keys. Check Ticket moves across applicable Current statuses and reject duplicate IDs across them. Reject duplicate Atom ID and Version pairs even across families or statuses.

Check that each new Ticket revision starts in Draft. Refuse direct creation in a Current Status. Check that the default destination from Draft is In Queue and that any applicable Current Status can be selected. Refuse Resolved for a Task or Asset and Done for an Issue. Verify exact replacement over Done, Resolved, or Canceled revisions.

Check that Draft revisions can be edited, that Current Assets can be edited, and that other Current revisions and all Archived revisions refuse edits. Check that a permitted Status change can rename the file while preserving authored content and `updated_at`.

Check direct Ticket Archive without a successor. An unfinished child or grandchild must block direct Archive for Tasks with or without a navigation label. Check a leaf, terminal descendants, an unavailable tree, and a separate transition with replacement archival.

Check that a Project-defined Current Status is accepted as a destination from Draft, participates in Current-to-Current transitions, and shares the Current Atom ID uniqueness constraint. Verify that an admitted Project Validation override applies only after the canonical build checks pass.
