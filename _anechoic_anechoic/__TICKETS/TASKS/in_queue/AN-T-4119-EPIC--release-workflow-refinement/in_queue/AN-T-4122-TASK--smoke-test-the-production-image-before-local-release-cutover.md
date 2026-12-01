---
atom_family: TKT
atom_id: AN-T-4122
container:
  atom: AN-T-4119
priority: 2
context:
  template: task
  label: Task
state:
  status: "in_queue"
  version: 1
  updated_at: "2026-11-29T14:54:09.193723+00:00"
---

## Summary

Smoke test the production image before Local Release cutover

## Work

Give Local Release the default sequence Preflight, Static, full Dev E2E, production image, packaged smoke, promotion. Use one production image with no test-only tools or profilers. In a disposable target copy, check Docker health, MCP, database creation and expected Atom revisions including Archive completion. Launch the exact tested image on the production port only after the gate passes. Align Release documentation and Spec.
