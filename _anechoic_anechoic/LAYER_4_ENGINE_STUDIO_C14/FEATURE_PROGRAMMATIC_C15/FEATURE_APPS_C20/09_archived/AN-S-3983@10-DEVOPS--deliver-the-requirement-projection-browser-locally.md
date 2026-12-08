---
atom_family: SPEC
atom_id: AN-S-3983
container:
  component: C20
tier: 2
context:
  viewpoint: DevOps
state:
  status: archived
  version: 10
  updated_at: 2026-10-24 02:04:43 +0400
---
## Summary

Deliver the Requirement Projection browser locally

# Deliver the Requirement Projection browser locally

the optional GRAPH_UI Requirement Projection browser **must** be delivered as exactly one project-local, non-authoritative `.anechoic/mrt_atoms.html` file with embedded JavaScript, backed by strictly read-only `GRAPH_SERVER` access **to** the current per-structural-unit Requirement STG files **and** actual Atom Markdown; this Delivery creates no sibling web assets, is not required for headless service, **and** does **not** publish, host, **or** distribute the MRT outside the project.
