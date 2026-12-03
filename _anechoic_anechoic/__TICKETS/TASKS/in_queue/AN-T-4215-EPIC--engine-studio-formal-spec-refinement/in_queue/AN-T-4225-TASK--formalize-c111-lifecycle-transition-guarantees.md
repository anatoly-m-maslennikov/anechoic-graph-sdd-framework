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
  - AN-T-4225@3
  - AN-T-4225@4
  - AN-T-4225@5
  - AN-T-4225@6
  - AN-T-4225@7
  - AN-T-4225@8
state:
  status: in_queue
  version: 9
  updated_at: '2026-12-02T23:55:07.438816+00:00'
---
## Summary

Formalize C111 lifecycle transition guarantees

## Finding

C111 needs one replacement rule for same-ID revisions and explicitly named predecessors, and an exact rule for Archive collisions.

## Operator decisions

A SPEC is Current in Ready or Active. A Ticket is Current in In Queue or Active. Each Atom ID has at most one Current revision.

When the successor enters Current, archive the prior Current revision of the same Atom ID and any Current predecessor resolved from an authored IS_REPLACEMENT_FOR relation. Apply the same guarded operation to both. Archive each predecessor once. Advancing an already Current revision preserves the prior replacement effects.

IS_REPLACED_BY names the inverse. It describes the relationship from the predecessor’s side.

On an Archive filename collision, use the first higher Version whose exact reference and destination filename are both free. Check at most 100 Version increases after the initial attempt. Return the original and final references. If no candidate is free, fail the guarded operation without overwriting a carrier.

For direct Epic Archive, refuse before any file changes if any selected descendant Task at any depth is neither Done nor Canceled.

When an Epic moves to Done or Canceled, cancel unfinished descendant Tasks at every depth in the same guarded operation. Preserve Done and Canceled Tasks and historical revisions.

When promotion to Current replaces an Epic, the successor inherits the predecessor’s complete companion tree in the same guarded operation. This covers a revision of the same Atom ID and a successor linked by IS_REPLACEMENT_FOR. Archive the predecessor Epic revision. Transfer its Tasks and Assets with their Versions, Statuses, and history. If the Atom ID changes, update only the direct children’s Container links. Preserve nested links.

If any inherited Task or Asset would land at a path occupied by another carrier, refuse the entire promotion before changing any files. Preserve the predecessor, the successor Draft, and both child trees.

## Done when

Check same-ID and different-ID replacements for both Atom families, one archive effect when both forms name the same predecessor, and preservation of archived history when an already Current revision advances. Check the direct Epic Archive guard, descendant cancellation on Epic closure, companion-tree inheritance for same-ID and explicit Epic replacement, refusal before effects on a child destination collision, the first-free Archive choice, both occupancy checks, both returned references, and the retry bound. State requirements in formal claims and keep Semantics explanations very short.

## Review boundary

Use specification inputs only. Confirm the exact target lineage before adopting the paired C111 Manifest and Solution Drafts.