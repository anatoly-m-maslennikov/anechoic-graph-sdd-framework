---
atom_family: TKT
atom_id: AN-T-4226
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: archived
  version: 1
  updated_at: '2026-12-03T01:12:23.787359+00:00'
---
## Summary

Reconcile the C111 Current uniqueness rule with the governing Specs

## Finding

Active AN-S-1604@41 and AN-S-1846@7 explicitly allow a Ready SPEC revision to coexist with an Active revision of the same ID. The Operator's C111 rule requires the promotion into Ready to archive that predecessor. AN-S-4914@6 groups terminal Ticket outcomes under Current for the Model. The C111 uniqueness rule uses In Queue and Active. Bind the two scopes explicitly before publishing the revised C111 pair.

## Done when

Use the exact accepted target and resolve the conflict in the governing lifecycle declarations. The C111 promotion rule and the Model must agree on the first transition into Current, exact replacement targets, and one Current revision per ID. Keep the reporting groups for terminal Ticket outcomes outside the C111 uniqueness predicate. Verify the exact AN-S-5250 and AN-S-5254 binding with Lean and the admitted declarations.

Preserve the Stage 2 order and its named Current C116 entries and selected C45 completion path. Recheck after the applicable accepted retirement receipt. Do not use C111 Draft publication to remove an admitted route or grant.