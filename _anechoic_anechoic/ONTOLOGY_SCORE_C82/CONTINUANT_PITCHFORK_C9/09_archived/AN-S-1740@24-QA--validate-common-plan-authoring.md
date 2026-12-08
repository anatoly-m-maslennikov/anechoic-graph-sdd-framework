---
atom_family: SPEC
atom_id: AN-S-1740
container:
  component: C9
tier: 4
context:
  viewpoint: QA
state:
  status: archived
  version: 24
  updated_at: 2026-10-27 06:04:45 +0400
---
## Summary

Validate common Plan authoring

# Summary

Validate common Plan authoring

## Scope

Plan authoring under the common model.

## Claim

the Plan authoring Evaluation **must** reject **any** Plan that violates the common model.

## Details

### cases

- accept a standalone file-backed Plan, a file-backed Hub with contained work **and** an optional directory, **and** a Plan with both own work **and** contained children. reject a folder-only Plan.
- reject a Summary-only Plan with no own work **and** no contained Plan; do **not** treat an empty containment set as completion.
- require **`=1`** intended work **or** outcome Claim **in** Objective **and** **=1** effective Author; require **`=1`** effective Assignee for own work, but **not** for a Plan with no own work and contained children.
- require **`=1`** observable, decidable Definition of Done under `### Definition of Done` inside Details **in** **every** Plan Markdown file, including a Plan with contained children. reject its absence.
- accept an atomic **or** explicitly grouped composite falsification expression; reject ambiguity **or** Details that introduce independent work **or** another completion claim.
- for a containing Plan Atom, admit Status Done **or** Canceled only **when** every directly contained Plan is Done **or** Canceled; mixed terminal statuses are allowed, and a child Status need not match the parent. Preserve the separate own-work and Definition-of-Done conditions for Done; do **not** treat Archived contained Plan work as a valid terminal child.
- change **only** the Label among Version, Objective, Epic, Task, **and** Subtask: authoring admission **and** completion **must** remain unchanged. reject treating those Labels as authoring Subtypes.
- select the owning Scope Unit as the default Claim Target Scope Unit during authoring regardless of Plan containment, **and** require the resolved value inside the Atom; preserve a permitted different target **and** narrower Claim restrictions. reject an ancestor target **or** **any** Hub substituted as a Scope Unit target.
- accept inherited confidence values **without** copied overrides; reject an unresolved effective value **before** autonomous execution.

report the exact Plan identity **and** failed rule; a Label **must not** waive the failure.
