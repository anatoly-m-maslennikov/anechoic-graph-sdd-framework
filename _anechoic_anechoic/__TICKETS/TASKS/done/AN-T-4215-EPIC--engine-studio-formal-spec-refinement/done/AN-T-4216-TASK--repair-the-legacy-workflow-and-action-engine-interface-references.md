---
atom_family: TKT
atom_id: AN-T-4216
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: done
  version: 1
  updated_at: '2026-12-02T22:29:37+00:00'
---
## Summary

Repair the legacy workflow and action engine interface references

## Finding

AN-S-3068@8 (C34) and AN-S-3072@7 (C33) point to archived AN-S-3056@73 for an interface now explicitly declared by C31 in AN-S-3071@7.

## Resolution

AN-S-3068@9 and AN-S-3072@8 cite the exact C31 interface and its admitted request types. They preserve the two reservations and add no entry points.
