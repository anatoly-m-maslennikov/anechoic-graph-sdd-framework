---
atom_family: TKT
atom_id: AN-T-4101
container:
  atom: AN-T-4100
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-28T17:33:06+00:00'
---
## Summary

Specify the Model and eDSL Manifest forms

## Acceptance

Define Node Manifest for primary entities and properties and Relation Manifest for edges and endpoints. Keep each property in its own Atom with an explicit bearer. Place the optional Formal Claim Explanation after the formal block. Remove Prose Claim from the Node Manifest format.

The Formal Claim of the `primary_entity` eDSL class defines the allowed contents of a Primary Entity Manifest's formal block. It declares the type and its parent, when present, and references the stable ID and any property paths needed to reach it. For Atom, those references are `header` and `header.atom_id`. Property Manifests define the properties and their bearers. Keep Atom Content in its own Property Manifest.

Use eDSL Manifests to expose every supported base class and function. Each function declaration states its signature and meaning. The declaration functions are `primary_entity`, `property`, `relation`, `axis`, and `set_axis_branch`. They take keyword arguments only.
