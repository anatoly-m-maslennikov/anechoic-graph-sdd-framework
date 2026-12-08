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
state:
  status: archived
  version: 2
  updated_at: '2026-12-02T22:55:42.016320+00:00'
---
## Summary

Formalize C111 lifecycle transition guarantees

## Finding

The C111 Drafts need an exact transition rule for one Current revision per Atom ID. The earlier Ready wording allowed a second Current SPEC revision of the same ID.

## Operator decision

A SPEC is Current in Ready or Active. A Ticket is Current in In Queue or Active. There is at most one Current revision per Atom ID. When a Draft becomes Current, archive the prior Current revision of the same ID in the same guarded operation. For example, promoting `123@2` from Draft to Ready archives the previously Active `123@1`.

## Done when

Bind the Current invariant and transitions to the exact C111 Draft pair. Check both Atom families, preservation of archived history when a Current revision advances, the Epic descendant guard, and the Archive retry bounds. Put requirements in formal claims. Keep only very short explanations in Semantics.

## Review boundary

Review C111 Atom Lifecycle Tools (Beta) using specification inputs only. Confirm the target lineage before adopting AN-S-5250@2-draft and AN-S-5254@2-draft.