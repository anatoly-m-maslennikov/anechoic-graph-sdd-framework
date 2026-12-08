---
atom_family: SPEC
atom_id: AN-S-1561
container:
  component: C24
tier: 1
context:
  viewpoint: DES
state:
  status: archived
  version: 11
  updated_at: 2026-10-25 17:32:27 +0400
---
## Summary

Implement Actions as Agent Instructions

# Implement Actions as Agent Instructions

ACTION_PROMPTS **must** own self-contained agent-facing prompt implementations of methodology Actions. An ACTION_PROMPT supplies executable instructions **and** invocation context but does **not** own the Action meaning, Workflow state, Step transition, **or** Operator authority.
