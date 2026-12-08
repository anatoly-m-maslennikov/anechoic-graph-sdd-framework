---
atom_family: SPEC
atom_id: AN-S-1641
container:
  component: C9
tier: 2
context:
  viewpoint: DES
state:
  status: archived
  version: 19
  updated_at: 2026-10-27 19:59:58 +0400
---
## Summary

Keep Plan completion prerequisites acyclic

# Summary

Keep Plan completion prerequisites acyclic

## Scope

Plan execution.

## Claim

Plan execution **must not** contain a cycle of completion prerequisites, including one formed jointly by `BLOCKS` **and** the requirement **to** complete directly contained Plan work **before** its containing Plan can be Done **or** Canceled.

## Details
