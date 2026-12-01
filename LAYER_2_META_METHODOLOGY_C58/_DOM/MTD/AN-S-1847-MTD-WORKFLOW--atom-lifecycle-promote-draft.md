---
atom_family: SPEC
atom_id: AN-S-1847
container:
  component: C58
tier: 3
context:
  template: workflow
  lens: DOM/MTD
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1847@4
state:
  status: active
  version: 5
  updated_at: '2026-12-01T17:43:10+00:00'
---
## Summary

Atom Lifecycle_Promote Draft

## Claim scope

This is the legacy promotion Workflow. Native promotion uses Change
Atom Status under AN-S-5254, AN-S-5256, and AN-S-5257.

The invocation domain of [Promote one Atom Draft](CA-O-10005-PROJECT_CONFIGURATION-ACTION--promote-one-atom-draft.md).

## Claim

### Mermaid Scheme

```mermaid
graph TD;
    step1["Promote the selected Atom Draft"];
    click step1 "./CA-O-10018-PROJECT_CONFIGURATION-WORKFLOW--atom-lifecycle-promote-draft/CA-O-10017-PROJECT_CONFIGURATION-STEP--promote-the-selected-atom-draft.md" "Open Step";
```

### Prose Claim

This Workflow's Purpose is Runtime; its scheme follows AN-S-1709.

#### Input

An exact source revision selector and an allowed `targetStatus`.
For SPEC, use Draft to Ready, Draft to Active, or Ready to Active. An optional
`savedArchivedAtom` identifies a target already archived by a
composed Update.

The `projectContext` input port binds the Project and applicable model.

#### Output

Return the saved revision and its Status, the removed source carrier,
and completed effects. Include archived predecessors when the transition
archives them. A waiting result carries `requested_input`. A failure
carries the error and any completed effects. Return warnings separately.

#### Step handoffs

| Step | Receives | Produces |
| --- | --- | --- |
| [Promote the selected Atom Draft](./CA-O-10018-PROJECT_CONFIGURATION-WORKFLOW--atom-lifecycle-promote-draft/CA-O-10017-PROJECT_CONFIGURATION-STEP--promote-the-selected-atom-draft.md) | selected Draft, `targetStatus`, optional `savedArchivedAtom`, and `projectContext` | the Action result, including archived targets, completed effects or `requested_input` as applicable |

#### Logical switches

| Condition | Behavior |
| --- | --- |
| Entry | Run Promote the selected Atom Draft. |
| The saved revision and removed source carrier are returned | Complete successfully. |
| A failure result is returned | Stop and report the explicit failure. |

If an Action requests additional input, return its short explanation and requested input dictionary and keep the Workflow pending. Resume with the supplied dictionary; cancellation is allowed while waiting and does not interrupt an Action.
