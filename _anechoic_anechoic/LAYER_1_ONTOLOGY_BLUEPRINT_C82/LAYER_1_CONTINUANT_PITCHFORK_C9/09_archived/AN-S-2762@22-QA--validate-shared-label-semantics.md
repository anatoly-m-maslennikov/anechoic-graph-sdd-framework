---
atom_family: SPEC
atom_id: AN-S-2762
container:
  component: C9
tier: 3
context:
  viewpoint: QA
state:
  status: "archived"
  version: 22
  updated_at: "2026-11-25T19:35:29.211250+00:00"
---
## Summary

Validate shared Label semantics

## Claim

### Prose Claim


a qualified use of Label under shared Label semantics.


the Label Evaluation **must** reject a qualified use of Label that changes the shared meaning under CA-R-2705.

## Details

### cases

- change **only** a Scope Unit Label among Layer, Feature, **and** Superlayer; retain its identity, declared Type, parentage, Local Order, authority, **and** Relation semantics.
- change **only** a Plan Label among Version, Objective, Epic, Task, **and** Subtask; retain its identity, Type, authoring Subtype, completion conditions, decomposition, **and** blocking.
- resolve `Entity/Object/Continuant/Structural Unit/Scope Unit.Label` **and** `Atom/(.Header.Role: Plan)/(.Header.Form: Plan).Header.Label` as distinct bearer-qualified Properties using **`=1`** shared Label definition, **not** incompatible meanings of the same Term.
- reject inferring an authoring Subtype, required workflow, Status, **or** execution dependency from Label spelling alone.
- accept a Label value that matches a Type **or** Subtype name **only** as a navigation value; any classification still requires its separately governed source.
- retain bearer-specific cardinality, defaults, **and** Carrier encoding under their own authority; the shared definition **must not** require a Label on **every** Entity **or** create a new field **in** existing Carriers.

report the bearer, Label value, **and** wrongly inferred fact **without** silently changing the source Entity.
