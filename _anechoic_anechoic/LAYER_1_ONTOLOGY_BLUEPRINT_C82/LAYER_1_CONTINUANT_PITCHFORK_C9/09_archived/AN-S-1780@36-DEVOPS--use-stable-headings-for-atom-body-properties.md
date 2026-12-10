---
atom_family: SPEC
atom_id: AN-S-1780
container:
  component: C9
tier: 3
context:
  viewpoint: DevOps
state:
  status: "archived"
  version: 36
  updated_at: "2026-11-26T15:05:13.401565+00:00"
---
## Summary

Use stable headings for Atom body Properties

## Claim

### Prose Claim

Applicability: Structured Main Content of Markdown Atom carriers.

Serialize Content headings in their declared sibling order. Omit absent optional Properties. Other admitted sibling Properties follow the ordered Properties, with no required order among them. For a declared Workflow Claim, Mermaid Scheme precedes Prose Claim, which precedes Formal Claim.

For ordinary RMED, carry one `## Summary` and one `## Claim` as sibling Properties, optionally followed by `## Semantics` and `## Details` in that order. Claim has no direct value and contains one or both `### Formal Claim` and `### Prose Claim`, with unique sibling names. Formal Claim contains a CFEL-labelled code fence; Prose Claim contains ordinary Markdown. Omit absent optional Properties. Do not duplicate Claim in frontmatter.

Map declared headings to their Property paths with a code-fence-aware outline. Only headings admitted as children by an applicable declaration are Properties. Other headings within a Markdown value, including unknown `##` headings within Prose Claim, remain part of that value and do not terminate it. A recognized Property section ends at the next recognized sibling or ancestor heading, or at the end of Main Content. Heading-like text in a fence is content. Direct value counts and dependent Property counts are independent. Retrieving a Property subtree includes its selected heading and its descendants.

Map each declared Content Property key to a heading by replacing underscores with spaces and capitalizing the first letter of each word. The first Property level below Content uses `##`; each dependent Property adds one `#`. Thus `atom.content.sadf_ffff` renders as `## Sadf Ffff`, and `atom.content.sadf_ffff.aaa_bbb` renders as `### Aaa Bbb`.

Read a recognized heading through that declared key-to-heading mapping. Reject an empty key, duplicate sibling key or a collision between distinct declared sibling keys and their rendered headings. Preserve the parent chain; identical leaf names under different parents remain distinct. A flattened lookup is admissible only when unambiguous.

This layout uses Markdown ATX headings, with at most six `#` characters. A deeper declared Property path is unsupported by this layout; report it rather than flattening or dropping it.

Legacy layouts remain readable during migration. The existing C/A/P/O primary-content headings and their own Role-specific content rules remain applicable. A Draft may be incomplete but must satisfy the applicable complete contract before promotion.

