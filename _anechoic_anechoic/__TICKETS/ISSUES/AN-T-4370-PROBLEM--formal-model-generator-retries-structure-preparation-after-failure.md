---
atom_family: TKT
atom_id: AN-T-4370
concern:
- subject: C50
  path: Project Structure.components
  relation: affects
container:
  component: C50
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:26:11.463423+00:00'
---

## Summary

Formal Model generator retries Structure preparation after failure

## Claim

### Prose Claim

model_ingestion.py:239-263 catches a failed _structure, calls _stage with fallback and repeats _structure; :130-167 diagnoses, deletes staged children and restores accepted_model. A later success returns structure and diagnostics instead of failing the invocation. AN-S-5015 currently describes the fallback path.

Source `LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/LAYER_2_FORMAL_MODEL_C51/FEATURE_FORMAL_MODEL_GENERATOR/manifest_compiler_CS1/ingestion/model_ingestion.py:262`.

## Resolution criteria

Reconcile the Formal Solution with the Epic failure rules. Inject Structure preparation failure and verify one explicit failure, one attempt, and a readable prior accepted Model.
