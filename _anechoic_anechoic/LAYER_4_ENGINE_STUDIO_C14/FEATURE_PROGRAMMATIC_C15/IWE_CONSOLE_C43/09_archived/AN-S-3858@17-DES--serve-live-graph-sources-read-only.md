---
atom_family: SPEC
atom_id: AN-S-3858
container:
  component: C43
tier: 4
context:
  viewpoint: DES
state:
  status: archived
  version: 17
  updated_at: 2026-09-23 04:20:00 +0400
---
## Summary

Serve live graph sources read-only

# Serve live graph sources read-only

the headless `GRAPH_SERVER` unit **must** give Tools, MCP clients, **and** optional interfaces strictly read-only access **to** registered current Atoms, Journals, Projections, **and** derived graph data, including persisted `GENERATE_ENTITY_GRAPH` Projection carriers; return source kind, non-authoritative status, source-frontier lineage, raw content, canonical path, **and** current digest **where** applicable; operate without `GRAPH_UI`; **and** reject inactive **or** unregistered targets, path traversal, symlink escape, authority substitution, **and** **every** mutation.
