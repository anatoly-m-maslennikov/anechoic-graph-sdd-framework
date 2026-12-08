---
atom_family: SPEC
atom_id: AN-S-1777
container:
  component: C9
tier: 3
context:
  viewpoint: DevOps
state:
  status: archived
  version: 31
  updated_at: 2026-11-08 19:06:46 +0400
---

## Summary

Serialize Plan file sections

## Claim

### Prose Claim


Plan Markdown File Carriers and their body-section layout.

For Work Report, serialize YAML Frontmatter followed by `## Summary` and `## Details`. Details contains the actual changes, checks, results and remaining gaps. Subheadings within this Markdown value are text, not additional modeled Properties.

The following intended-work layout applies to other Plan Forms.


**every** Plan Markdown File Carrier **must** contain YAML Frontmatter followed by the Plan layout registered **in** CA-D-479-CORE_META_MODEL-ENG_DECISION--use-stable-headings-for-atom-body-properties:

1. `# Summary` carries the Summary value.
2. `## Objective` carries the intended work **or** outcome Claim, including its applicability restrictions.
3. `## Details` carries supporting information **and** **`=1`** nested `### Definition of Done` section with the Plan's falsifying Condition Expression.

the Definition of Done is the Plan's existing Property, **not** a second completion Claim **or** an optional detail. carry its value **only** **in** that nested section. **any** other supporting Details **must** stay within the Objective. use CA-D-479-CORE_META_MODEL-ENG_DECISION--use-stable-headings-for-atom-body-properties for section boundaries; do **not** duplicate these Properties **in** frontmatter **or** add a separate Scope section duplicating restrictions **in** the Objective. a Hub uses this same mandatory file, **not** an additional Objective Atom.
