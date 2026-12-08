---
atom_family: SPEC
atom_id: AN-S-1732
container:
  component: C9
tier: 3
context:
  viewpoint: QA
state:
  status: "archived"
  version: 24
  updated_at: "2026-11-25T22:00:01.729633+00:00"
---
## Summary

Validate Workflow Steps and Runs

## Claim

### Prose Claim


Workflow Steps **and** Runs.


the Evaluation **must** check Workflow Steps **and** Runs.

## Details

### Cases

- define **`=2`** distinct leaf Steps referencing the same Action with different input bindings; follow an admitted Conditional Step route whose result selects exactly one nested Step alternative.
- execute a containing Step and its nested Steps: record a distinct Step Run for the containing Step and for each executed nested Step; the containing Step Run launches no Action or Workflow, while each executed leaf Step Run for an Action-running Step executes its **`=1`** referenced Action through its **`=1`** corresponding Action Run.
- execute a leaf Step with exactly one Workflow target.
- revisit a Step under an accepted retry allowance within **`=1`** Workflow Run.
- introduce a Step with neither one Action nor one Workflow nor one or more nested Steps, more than one RUNS target in total across Action and Workflow, an unresolved selected target, **or** an unresolved required input binding; or give a containing Step an own Action or Workflow launch.
- introduce an untyped edge, an edge whose endpoint is an Action rather than a Step, **or** a next-Step reference missing from that Workflow.
- record a failed Step Run; separately reference a reusable Workflow definition **without** recording an execution.

### Acceptance

- the valid shared Action retains **`=1`** definition; Step bindings remain distinct, and the containing Step does not duplicate Action behavior.
- every executed Step, including a containing Step, has its own distinct Step Run; the containing Step Run groups actual nested Step Runs and launches no Action or Workflow, while each leaf Step Run for an Action-running Step executes its **`=1`** referenced Action through its **`=1`** corresponding Action Run.
- a Conditional Step selects exactly one declared nested Step alternative from its definition; no additional Branch, Fork, or Decision Atom is required.
- **every** actual revisit creates a distinct Step Run within the same Workflow Run **without** resetting its retry allowance.
- invalid Step target cardinality, invalid containing-Step launch, unresolved inputs, invalid endpoints, **and** untyped transitions fail the check.
- failed **or** absent execution evidence **must not** become successful completion, a new Workflow definition, **or** another historical source.

report the exact failing source, case, **and** condition; do **not** change source authority **to** make the check pass.
