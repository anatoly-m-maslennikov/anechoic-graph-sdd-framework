---
atom_family: TKT
atom_id: AN-T-4110
container:
  component: C00
priority: 2
context:
  template: spec_proposal
state:
  status: in_queue
  version: 1
  updated_at: '2026-11-29T08:31:48.375245+00:00'
---

## Summary

Declare scoped Model invariants for Atom identity and Lens scopes

## Proposed Spec

Use the existing Formal Model eDSL to declare invariants over a named
scope. Extend `population_unique` for Project scope and status-group
filters. Declare the Lens check as a pairwise set predicate.

- In each Project, `(Atom ID, Version)` is unique across Draft, Ready,
  Current, and Archived revisions. In the Model's Current group, Atom ID
  alone is unique. Keep the existing Ready uniqueness rule.
- In each Component Manifest, expand each whitelist entry to atomic
  Lenses in the canonical tree after resolving Project groups. Two sets
  may be disjoint, equal, or nested. Reject partial overlap.

## Verification

Compile the declarations into DuckDB checks over the candidate Project
generation. Keep original paths and whitelist entries for diagnostics.
Use revision keys from the archive inventory when available. Missing
archive keys leave the full-project check incomplete.

Review the Drafts before changing code. Consolidate the approved Lens
rule with the existing Component Manifest constraints and whitelist
definition so they share one formal rule.

Drafts for Formal Model Refinement AN-T-4100 are AN-S-5209@1-draft, AN-S-3147@10-draft, and AN-S-3008@1-draft.
