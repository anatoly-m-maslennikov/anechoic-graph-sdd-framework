---
atom_family: SPEC
atom_id: AN-S-2612
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 7
  updated_at: 2026-11-10 14:38:45 +0400
---

## Summary

Establish Project and non-Project Scope Unit declarations and delegations

## Claim

### Prose Claim

- Each non-Project Scope Unit within the Project has exactly one external Scope Delegation. Its active Subject identifies the receiving unit, and its Container is the unit’s one direct structural Parent. Only that direct containing Scope Unit owns the delegation; ancestors and unrelated units do not.
- Each non-Project Scope Unit within the Project has exactly one direct Parent; Project has none. Project has one root Scope Unit Declaration, may contain delegations for its direct children, and receives none.
- Scope Delegation is admitted by default in every containing Scope Unit, including Project.
- The direct Parent assigns the receiving unit its contribution through the Scope Delegation. The receiving unit retains its own realization, including shared code, tests and CI; the direct Parent retains its wider scope and accountability.
- Local Role permissions: a Requirement delegation permits all RMEDO Roles; a Method, Evaluation, Delivery or Operations delegation permits its matching Role.
- Analysis & Advisory / Code Synopsis is admitted by default in every Scope Unit, including Project, subject to its applicable Subject and Container boundaries. This permission does not require a Code Synopsis and does not admit other Analysis & Advisory Forms.
- Plan / Work Report is admitted for an already admitted Task, with the same Container and within the applicable Subject boundaries. This admits reporting for existing work and requires no report to be created automatically.
- Local Form defaults: Requirement permits Requirement and existing Declaration families; Method permits Decision; Evaluation permits Decision and Eval Case; Delivery permits Decision; Operations permits Decision, Workflow, Step and Action. Decision is limited to MEDO Roles. Solution, Direct Policy and Approach Policy are RMEDO Forms, but a local Scope Delegation must explicitly include them in its Role/Form whitelist; they are not default local Forms.
- The predefined `world` Scope Unit (`CA-SU--1`) is outside the Project Scope Unit census and receives neither a Project declaration nor a Scope Delegation. Project-level Requirement/Goal and root Axioms remain distinct.
