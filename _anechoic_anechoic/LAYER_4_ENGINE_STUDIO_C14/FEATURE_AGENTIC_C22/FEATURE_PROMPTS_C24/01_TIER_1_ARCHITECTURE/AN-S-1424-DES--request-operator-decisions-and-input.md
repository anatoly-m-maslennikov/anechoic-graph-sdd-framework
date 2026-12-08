---
atom_family: SPEC
atom_id: AN-S-1424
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
  - AN-S-1424@16
---
## Summary

Request Operator Decisions and Input

## Claim

### Prose Claim

OPERATOR_PROMPTS **must** own user-facing prompts that request an Operator decision, authorization, clarification, **or** input. Do **not** treat these prompts as executable Action implementations or as substitutes for the Operator's response.
