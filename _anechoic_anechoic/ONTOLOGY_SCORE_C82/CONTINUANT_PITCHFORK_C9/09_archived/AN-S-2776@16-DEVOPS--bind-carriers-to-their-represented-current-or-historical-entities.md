---
atom_family: SPEC
atom_id: AN-S-2776
container:
  component: C9
tier: 1
context:
  viewpoint: DevOps
state:
  status: "archived"
  version: 16
  updated_at: "2026-11-25T20:21:09.771118+00:00"
---
## Summary

Bind Carriers to their represented current or historical Entities

## Claim

### Prose Claim


Carrier bindings of non-ephemeral Entities.


a Carrier binding **must** identify the Entity actually represented by that Carrier. a current Entity's Carrier binds that current Entity; a preserved historical version's Carrier binds that archived Atom version or the historical record actually represented, not a separate Revision entity. citing a current Entity's Version **must not** reclassify the current Entity as an archived version.

## Details

Use the separately defined CARRIES meaning. Its IS_CARRIED_BY inverse exposes the same binding with the endpoints reversed; neither direction substitutes an archived version for the Current Entity actually represented. The applicable Carrier policy determines the representation. General representation rules may carry dependent properties inside one File Carrier; this policy does not require a separately registered binding for each field or section. It creates no additional Carrier, snapshot, Journal record or history gate.
