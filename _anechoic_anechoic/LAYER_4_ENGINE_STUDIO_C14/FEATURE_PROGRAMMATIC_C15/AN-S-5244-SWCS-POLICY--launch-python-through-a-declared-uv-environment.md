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
  status: active
  version: 2
  updated_at: '2026-11-30T01:36:48+00:00'
---

## Summary

Launch Python through a declared uv environment

## Claim

### Prose Claim

Launch host Python through `uv run --project <environment> --locked python`.
Child processes can reuse the selected interpreter through `sys.executable`.

Build the image's virtual environment with `uv sync --locked`. Launch
packaged Python from that environment. Leave uv out of the shipped image.

Static rejects uv shebangs and launches that bypass the selected environment.
Report each violation with its file and line.
