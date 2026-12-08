---
atom_family: TKT
atom_id: AN-T-4110
container:
  component: C00
priority: 2
context:
  template: spec_proposal
state:
  status: active
  version: 1
  updated_at: '2026-11-29T08:31:48.375245+00:00'
---

## Summary

Declare scoped Model invariants for Atom identity and Viewpoint scopes

## Proposed Spec

Use the existing Formal Model eDSL to declare invariants over a named
scope. Extend `population_unique` for Project scope and status-group
filters. Use a Set Constraint for the Viewpoint check.

- In each Project, `(Atom ID, Version)` is unique across Draft, Ready,
  Current, and Archived revisions. In the Model's Current group, Atom ID
  alone is unique. Keep the existing Ready uniqueness rule.
- For the Viewpoint Set Constraint, the object is one Component instance and
  the subject is its own Manifest's Viewpoint whitelist. Expand each entry to
  atomic Viewpoints in the canonical tree after resolving Project groups.
  Accept disjoint, equal, or nested sets. Reject partial overlap.

## Verification

Compile the declarations into DuckDB checks over the candidate Project
generation. Keep original paths and whitelist entries for diagnostics.
Use revision keys from the archive inventory when available. Missing
archive keys leave the full-project check incomplete.

Review the Drafts before changing code. Consolidate the approved Viewpoint
rule with the existing Component Manifest constraints and whitelist
definition so they share one formal rule.

Drafts for Formal Model Refinement AN-T-4100 are AN-S-5209@1-draft, AN-S-3147@10-draft, and AN-S-3008@1-draft.
