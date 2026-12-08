---
atom_family: SPEC
atom_id: AN-S-5244
concern:
  subject: Module
  path: Model/Graph/Node//Artifact//SSOT//Realization/Content Artifacts
  relation: is_contained_by
container:
  component: C15
tier: 0
context:
  template: POLICY
  viewpoint: SWD/SWCS
state:
  status: archived
  version: 1
  updated_at: '2026-11-29T21:49:39.598273+00:00'
---

## Summary

Launch Python through a declared uv environment

## Claim

### Prose Claim

Run Python through an explicit `uv run` command that selects a declared,
locked environment. Invoke `python` in that command and pass the script
or module to it. This applies to runtime, tooling, and tests.

Static rejects uv shebangs and Python launch commands that bypass
explicit environment selection. Report each violation with its file
and line.
