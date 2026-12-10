---
atom_family: SPEC
atom_id: AN-S-4660
container:
  component: C9
tier: 3
context:
  template: action
  viewpoint: DevOps
state:
  status: archived
  version: 13
  updated_at: 2026-10-27 19:59:46 +0400
---
## Summary

Load the selected execution context

# Summary

Load the selected execution context

## Operation

Execution context retrieval **means** the Programmatic Action implementing the following responsibility:

- resolve exact identifiers; load the selected definition and directly related Step or Action definitions, relevant bound prompts, and applicable RMED from declared Scope Unit ancestry.
- accept the declared inputs **and** return the declared results under CA-D-514-GET_EXECUTION_CONTEXT-ENG_DECISION--encode-get-execution-context-tool-binding.
- report missing **or** ambiguous evidence as an explicit result.
- execution requires an Operator-authorized invocation; discovery **or** observation grants no mutation authority.

## Details

this Action provides the responsibility named by its Summary. a Workflow **may** invoke the Action through a Step. a direct call **may** use the same Action **without** creating a Workflow Run. observation preserves the original Run **and** evidence.
