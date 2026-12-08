---
atom_family: TKT
atom_id: AN-T-4226
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
relations:
  IS_REPLACEMENT_FOR:
  - AN-T-4226@1
state:
  status: canceled
  version: 2
  updated_at: '2026-12-03T01:28:11.489113+00:00'
---
## Summary

Reconcile the C111 Current uniqueness rule with the governing Specs

## Finding

Active AN-S-1604@41 and AN-S-1846@7 explicitly allow a Ready SPEC revision to coexist with an Active revision of the same ID. The Operator's C111 rule requires the promotion into Ready to archive that predecessor. AN-S-4914@6 groups terminal Ticket outcomes under Current for the Model. The C111 uniqueness rule uses In Queue and Active. Bind the two scopes explicitly before publishing the revised C111 pair.

## Done when

Use the exact accepted target and resolve the conflict in the governing lifecycle declarations. The C111 promotion rule and the Model must agree on the first transition into Current, exact replacement targets, and one Current revision per ID. Keep the reporting groups for terminal Ticket outcomes outside the C111 uniqueness predicate. Verify the exact AN-S-5250 and AN-S-5254 binding with Lean and the admitted declarations.

Preserve the Stage 2 order and its named Current C116 entries and selected C45 completion path. Recheck after the applicable accepted retirement receipt. Do not use C111 Draft publication to remove an admitted route or grant.

## Reconciliation evidence

AN-S-1604@42 and AN-S-1846@8 are Ready on amm/dev-primary. Active AN-S-3289@9 also describes replacement as completing on SPEC activation. Remove that obsolete timing paragraph in the governing successor and leave the relation's formal declaration unchanged. The isolated AN-S-3289@10-draft contains that change. Publish the same lifecycle rules for Project and installed Framework authority as part of the accepted transition.

AN-S-3014@5 defines the C111 package binding as an IMPLEMENTS assertion. Add the exact Solution pin only after accepted evidence establishes that the realized package satisfies that Solution. Check the accepted Current authority and selected completion path before changing their declarations.
