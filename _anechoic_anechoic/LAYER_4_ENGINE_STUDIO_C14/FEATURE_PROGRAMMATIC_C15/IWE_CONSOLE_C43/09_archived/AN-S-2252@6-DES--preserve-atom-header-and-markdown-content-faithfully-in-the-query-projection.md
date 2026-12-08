---
atom_family: SPEC
atom_id: AN-S-2252
container:
  component: C43
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 6
  updated_at: 2026-11-08 23:52:13 +0400
---
## Summary

Preserve Atom Header and Markdown Content faithfully in the query Projection

## Claim scope

The parsed Header and Markdown Content of every valid canonical Atom carrier.

## Claim

### Prose Claim

The query Projection **must**:

- preserve the complete parsed YAML Header, including nested mappings and lists.
- preserve the difference between an absent key, null, an empty string, an empty list or mapping, a scalar, a one-item list, false, and zero.
- for display metadata, treat null, an empty string, an empty list and an empty mapping as empty; treat false and zero as values. This does not change the SQL values or counts.
- preserve the complete Markdown body unchanged, including lists, links, tables, fences, fence labels, indentation, and line breaks.
- retain every mapped Content Property's complete path, heading, heading level, position, direct Markdown value and complete section Markdown; derive its parent path from the complete path.
- expose Header SQL columns in either supported cold-start mode. Mode 1 exposes only model-declared Header Property paths; Mode 2, enabled for this Workbench, exposes every observed Header Property path found in valid source Atoms, including paths with null or empty values. Both modes use a full dotted Header-path SQL column with snake_case within each segment, such as `header.identity.atom_id` and `header.context.plan`; the name preserves every Header path level with dots between levels. Remove short Header convenience names such as `id`, `role` and `status` rather than retain aliases. Header remains the logical frontmatter root; no YAML wrapper or authored flat copy is added.
- expose declared Markdown Content Properties as dot-separated SQL paths with snake_case segments, such as `content.summary`, `content.claim.prose_claim`, `content.claim.formal_claim`, and `content.details`. Preserve the complete prose and every nested heading; a parent content column keeps its direct value and each declared nested Content Property gets a separate column. Arbitrary prose presentation headings remain inside the value and never become SQL columns.
- keep complete parsed Header and Markdown data private to the reader and graph pipeline. The public `atoms` table does not expose raw `header_json`, `content_markdown`, `content_properties_json`, or `relation_edges_json` columns.
- keep a Property's direct value separate from its descendants. A complete section includes its heading and descendants; a direct-value count does not count descendant text.
- parse YAML properties and the actual Markdown heading tree directly. The first heading may have any level; skipped levels create no synthetic Properties. Heading-like text inside code is Markdown value, not a section. Parsing does not establish Atom Form conformance or graph authority.
- reject duplicate YAML mapping keys and colliding normalized declared Content Property heading paths under one parent rather than silently merging or choosing one; repeated arbitrary prose headings are allowed.
- not interpret arbitrary CFEL or prose to establish Projection data.
