---
atom_family: SPEC
atom_id: AN-S-3279
container:
  component: C00
tier: 4
context:
  viewpoint: SWD
state:
  status: archived
  version: 33
  updated_at: 2026-11-02 08:06:47 +0400
---
## Summary

Author Claim Value Sets

## Claim

### Prose Claim


Claim Value Set authoring.


**to** author one Claim Value Set, the Author **must**:

1. identify **`=1`** Property X within **`=1`** Claim;
2. write its finite allowed-value set as `X: (A, B, C)`;
3. include **`>=1`** unique canonical values **and** treat their order as non-authoritative;
4. retain the complete set as **`=1`** Claim **only** **if** **all** values **must** be accepted, replaced, **and** retired together;
5. interpret `:` as Claim Value-Set syntax inside that Claim **and** as one allowed-value qualification inside a Subject Expression; neither use creates a graph Relation or assigns an instance value.
