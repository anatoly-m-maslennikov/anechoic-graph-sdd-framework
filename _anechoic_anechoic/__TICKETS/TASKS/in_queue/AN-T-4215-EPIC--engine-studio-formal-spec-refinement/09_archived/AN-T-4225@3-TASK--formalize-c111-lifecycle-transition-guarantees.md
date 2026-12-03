---
atom_family: TKT
atom_id: AN-T-4225
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
relations:
  IS_REPLACEMENT_FOR:
  - AN-T-4225@1
  - AN-T-4225@2
state:
  status: archived
  version: 3
  updated_at: '2026-12-02T23:03:46.394979+00:00'
---
## Summary

Formalize C111 lifecycle transition guarantees

## Finding

C111 needs one replacement rule for same-ID revisions and explicitly named predecessors.

## Operator decision

A SPEC is Current in Ready or Active. A Ticket is Current in In Queue or Active. Each Atom ID has at most one Current revision.

When the successor enters Current, archive the prior Current revision of the same Atom ID and any Current predecessor resolved from an authored IS_REPLACEMENT_FOR relation. Apply the same guarded operation to both. Archive each predecessor once. Advancing an already Current revision preserves the prior replacement effects.

IS_REPLACED_BY names the inverse. It describes the relationship from the predecessor’s side.

## Done when

Check same-ID and different-ID replacements for both Atom families, one archive effect when both forms name the same predecessor, and preservation of archived history when an already Current revision advances. Retain the Epic descendant guard and Archive retry bounds. State requirements in formal claims and keep Semantics explanations very short.

## Review boundary

Use specification inputs only. Confirm the exact target lineage before adopting the paired C111 Manifest and Solution Drafts.