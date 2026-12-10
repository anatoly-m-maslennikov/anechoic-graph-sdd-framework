---
atom_family: SPEC
atom_id: AN-S-3618
container:
  component: C9
tier: 1
context:
  viewpoint: DES
state:
  status: archived
  version: 12
  updated_at: 2026-10-29 07:17:19 +0400
---
## Summary

Define Entity/Graph Rule

# Summary

Define Entity/Graph Rule

## Scope

Graph-model conditions in the graph model.

## Claim

a Graph Rule **means** a condition or constraint on the graph model, concerning Nodes, Relations, their properties, endpoints or cardinality.

## Details

An ordinary RMED instruction is not automatically a Graph Rule. Its fully formal YAML `claim` mapping has Graph Rule Type, Applies To, Condition and optional Default Value properties. Each rule has exactly one Graph Rule Type. CA-M-394 governs formal YAML authoring and the readable Summary; CA-D-637 declares the frontmatter Claim layout and the approved whitelist schema. This definition does not select unspecified whitelist combinations, unknown Relation Type handling, blacklist precedence, concrete defaults or override policies.
