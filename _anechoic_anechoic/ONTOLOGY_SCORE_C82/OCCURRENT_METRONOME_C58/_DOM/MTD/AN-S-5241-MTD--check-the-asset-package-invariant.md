---
atom_family: SPEC
atom_id: AN-S-5241
container:
  component: C58
tier: 3
context:
  viewpoint: DOM/MTD
state:
  status: active
  version: 1
  updated_at: '2026-11-28T19:11:16.918Z'
---

## Summary

Check the Asset Package invariant

## Claim

### Prose Claim

Check the Project source inventory against AN-S-4917 and AN-S-4916.
Report a violation for each folder whose name ends in `__assets` or
`__agentic` when an executable file exists in the folder or a descendant.
Report the marked folder and the Project-relative path of a file that
shows the violation.
