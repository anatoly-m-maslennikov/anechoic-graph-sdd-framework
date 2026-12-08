---
atom_family: SPEC
atom_id: AN-S-1143
concern:
  subject: "Artifact"
  path: "Model/Graph/Node"
  relation: "is_narrower_than"
container:
  component: C16
tier: 1
context:
  viewpoint: SWD
state:
  status: active
  version: 22
  updated_at: '2026-12-03T21:36:27+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1143@21
---
## Summary

Patch generic Artifact metadata

# Patch generic Artifact metadata

## Applicable when

Use this Method **when** a governed Tool needs to patch fields in one generic Artifact’s front matter.

## Procedure

1. resolve **=1** generic Artifact **and** seal its path, revision, digest, schema, current front matter, **and** body digest.
2. apply **only** declared add, replace, **or** remove operations **to** registered front matter fields.
3. validate the resulting complete front matter document **and** reject unknown fields, failed preconditions, **and** **all** relation-target operations.
4. produce the exact field-level dry-run while preserving the original body bytes **and** carrier identity.
5. on authorized apply, recheck the sealed preconditions, apply the Carrier change and its single revision increment in one atomic replacement. Prove that the body digest stays the same.

## Outcome

the Artifact receives one schema-valid metadata revision while its body **and** identity remain unchanged.

## Failure or stop

stop **or** roll back on stale preconditions, unknown fields, schema failure, failed body preservation, **or** **any** requested relation patch.
