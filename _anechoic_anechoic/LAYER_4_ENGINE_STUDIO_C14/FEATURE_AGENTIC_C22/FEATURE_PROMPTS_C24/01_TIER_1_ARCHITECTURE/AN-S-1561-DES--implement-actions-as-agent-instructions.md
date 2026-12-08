---
atom_family: SPEC
atom_id: AN-S-1561
concern:
  subject: "Prompt"
  path: "Model/Graph/Node//Artifact//SSOT//Realization/Content Artifacts"
  relation: "is_contained_by"
container:
  component: C24
tier: 1
context:
  viewpoint: DES
state:
  status: active
  version: 17
  updated_at: '2026-12-03T21:36:27+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1561@16
---
## Summary

Implement Actions as Agent Instructions

## Claim

### Prose Claim

ACTION_PROMPTS **must** own self-contained agent-facing prompt implementations of methodology Actions. An ACTION_PROMPT supplies executable instructions and invocation context. It does **not** own the Action meaning, Workflow state, Step transition, or Operator authority.
