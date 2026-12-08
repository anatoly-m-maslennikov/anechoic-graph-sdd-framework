---
atom_family: SPEC
atom_id: AN-S-2004
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 15
  updated_at: 2026-11-02 08:06:47 +0400
---
## Summary

Define Project.Framework Settings.Interaction

## Claim

### Prose Claim


the Interaction grouping in the Project's Framework Settings.



### Formal Claim

```CFEL
# model
Project.Settings.Interaction{::0..1}:: []{::0};

Project.Settings.Interaction.*[in (Reporting Mode)]{::1}
```

## Details

Evidence: CA-R-1628 defines reporting-mode values; CA-R-1439 limits effects to presentation; CA-R-1440 preserves mandatory information. These define the child setting and its constraints, not the parent grouping. Candidate #6 keeps concrete ANECHOIC mechanisms in Project Configuration. This grouping adds no authorization, workflow, validation or safety behavior.
