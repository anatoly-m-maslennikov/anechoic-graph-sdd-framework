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
  version: 31
  updated_at: "2026-11-26T15:05:13.409589+00:00"
---
## Summary

Use stable headings for Atom body Properties

## Claim

### Prose Claim

Applicability: Structured Main Content of Markdown Atom carriers.

Serialize Content headings in the order declared for their Property siblings. Omit absent optional Properties. Place other admitted sibling Properties after the ordered Properties, with no required order among them. For a Step, place `### Mermaid Scheme` first within Claim when present, before Prose Claim and Formal Claim.

For ordinary RMED, Claim structure and value constraints follow [CA-R-2500](../../04_requirement/CA-R-2500-CORE_META_MODEL-DECLARATION--declare-atom-content-claim.md), [CA-R-2721](../../04_requirement/CA-R-2721-CORE_META_MODEL-DECLARATION--declare-atom-content-claim-formal-claim.md), and [CA-R-2722](../../04_requirement/CA-R-2722-CORE_META_MODEL-DECLARATION--declare-atom-content-claim-prose-claim.md).

Map declared headings to their Property paths with a code-fence-aware outline. Only headings admitted as children by an applicable declaration are Properties. Other headings within a Markdown value, including unknown `##` headings within Prose Claim, remain part of that value and do not terminate it. For declared `Workflow.Content.Claim.Mermaid Scheme` and `Step.Content.Claim.Mermaid Scheme`, the Property value ends at the matching closing fence; subsequent role-specific Claim text is direct parent Claim content. Every other recognized Property section ends at the next recognized sibling or ancestor heading, or at the end of Main Content. Heading-like text in a fence is content. Direct value counts and dependent Property counts are independent. Retrieving a Property subtree includes its selected heading and its descendants.

Normalize recognized Property heading names to lowercase, replace spaces with underscores, and strip characters other than letters, numbers, underscore and hyphen. Reject an empty normalized key or duplicate normalized key under one parent. A flattened lookup is admissible only when unambiguous; canonical paths retain their parent chain.

Legacy layouts remain readable during migration. The existing C/A/P/O primary-content headings and their own Role-specific content rules remain applicable. A Draft may be incomplete but must satisfy the applicable complete contract before promotion.

