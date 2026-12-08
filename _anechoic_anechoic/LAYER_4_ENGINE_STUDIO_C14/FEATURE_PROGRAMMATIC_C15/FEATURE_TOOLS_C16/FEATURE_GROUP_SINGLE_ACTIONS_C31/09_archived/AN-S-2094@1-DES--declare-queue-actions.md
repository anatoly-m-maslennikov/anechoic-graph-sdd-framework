---
atom_family: SPEC
atom_id: AN-S-2094
container:
  component: C31
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 1
  updated_at: 2026-11-02 19:07:49 +0400
---
## Summary

Declare QUEUE_ACTIONS

## Claim

### Formal Claim

```CFEL
# instances
Scope Unit//QUEUE_ACTIONS.ID == "CA-SU-40";

Scope Unit//QUEUE_ACTIONS.Name == "QUEUE_ACTIONS";

Scope Unit//QUEUE_ACTIONS.Label == "FEATURE_GROUP";

Scope Unit//QUEUE_ACTIONS.order.ordered == false;

Scope Unit//QUEUE_ACTIONS ((IS_CONTAINED_BY)) Scope Unit//SINGLE_ACTIONS
```

