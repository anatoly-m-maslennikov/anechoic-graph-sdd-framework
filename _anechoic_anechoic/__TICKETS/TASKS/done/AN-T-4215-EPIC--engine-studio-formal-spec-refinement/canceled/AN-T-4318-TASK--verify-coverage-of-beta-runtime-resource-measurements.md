---
atom_family: TKT
atom_id: AN-T-4318
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: canceled
  version: 1
  updated_at: '2026-12-04T20:09:54.512260+00:00'
---
## Summary

Verify coverage of Beta Runtime resource measurements

## Work

Affected Components are Engine Runtime.

Bind measured RAM, disk, and CPU to the exact admitted Runtime instance, startup settings, and membership of its accounting scope.

The AN-T-4215 full Programmatic Beta review of Draft seal
`0f5adef0a763ce5c62f665b3ecc0d9e1fd35cfc169de6289a1c459b1d648bc5b`
records the exact declaration references under AN-T-4318.

## Done when

Lean refuses incomplete or foreign same-label measurements. Resource limits continue to come only from the global Runtime settings admitted at startup.
