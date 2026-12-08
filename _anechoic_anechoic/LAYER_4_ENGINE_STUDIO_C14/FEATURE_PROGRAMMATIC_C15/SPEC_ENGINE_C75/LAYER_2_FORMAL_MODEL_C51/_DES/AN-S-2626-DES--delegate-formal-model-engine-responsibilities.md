---
atom_family: SPEC
atom_id: AN-S-2626
concern:
  subject: "Model"
  path: "ANECHOIC"
  relation: "is_contained_by"
container:
  component: C51
tier: 3
context:
  viewpoint: DES
state:
  status: active
  version: 5
  updated_at: "2026-11-27T16:16:01.404965+00:00"
---
## Summary

Delegate formal Model engine responsibilities

## Claim

### Prose Claim

The receiving Scope Unit is FORMAL_MODEL_GENERATOR. Its admitted Main Subject is the declared instance `ANECHOIC_STRUCTURE <+ Scope Unit//FORMAL_MODEL_GENERATOR`.

Read the Python Formal Claims in the selected ANECHOIC_MODEL Declarations. Check their syntax and references and validate the complete Model, including inheritance and Relation contracts. Generate the Python classes and objects in GENERATED_MODEL. Resolve NARROWER_THAN as Python class inheritance.

MODEL_VALIDATION owns instance validation at runtime.
