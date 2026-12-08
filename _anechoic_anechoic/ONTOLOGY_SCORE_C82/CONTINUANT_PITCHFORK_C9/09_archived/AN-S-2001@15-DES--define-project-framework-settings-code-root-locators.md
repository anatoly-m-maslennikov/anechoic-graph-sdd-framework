---
atom_family: SPEC
atom_id: AN-S-2001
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

Define Project.Framework Settings.Code-Root Locators

## Claim

### Prose Claim


the code-root references in the Project's Framework Settings.



### Formal Claim

```CFEL
# model
Project.Settings.Code-Root Locators{::0..1}:: [string]{::1+};

Project.Settings.Code-Root Locators.*[]{::0}
```

## Details

Evidence: CA-D-371 requires code-root locators in Framework Settings. Candidate #6 keeps concrete ANECHOIC mechanisms in Project Configuration. This definition adds no discovery procedure, new root or locator count.
