---
atom_family: SPEC
atom_id: AN-S-389
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-25T23:05:46.117509+00:00"
---
## Summary

Select fenced Markdown labels

## Claim

### Prose Claim


`FENCED_LABELS(p)` selects one label per fenced code-block occurrence in one scalar Markdown value.

- Evaluate p separately for each matching bearer. Do not pool values across Atoms.
- Use the complete recursive Markdown block parse. Exclude indented code blocks.
- Preserve duplicate labels as separate occurrences. An unlabelled fence contributes an empty label.
- `FENCED_LABELS(p): [format]{:n}` requires every selected label to match the Format. The count constrains selected occurrences, including duplicates.
- The finite literal Format `[in (CFEL)]` matches only CFEL. An empty selection satisfies the Format condition but must still satisfy the count.
- Bind parsed labels through the governing Markdown Format and the existing CFEL-labelled-fence rule. No whole-info-string, token or case-normalization policy is added here.
- Missing or multiple Markdown values, incomplete parsing and unresolved or ambiguous label bindings are evaluation errors. Never replace them with an empty selection.

Selection reads Markdown value structure, not Graph Nodes or dependent Properties. CFEL body syntax is validated separately.
