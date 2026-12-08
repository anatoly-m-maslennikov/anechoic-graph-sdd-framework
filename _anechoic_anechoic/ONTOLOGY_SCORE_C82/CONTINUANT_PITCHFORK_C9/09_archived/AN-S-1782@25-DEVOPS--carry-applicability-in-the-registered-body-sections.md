---
atom_family: SPEC
atom_id: AN-S-1782
container:
  component: C9
tier: 1
context:
  viewpoint: DevOps
state:
  status: "archived"
  version: 25
  updated_at: "2026-11-25T22:33:48.948532+00:00"
---
## Summary

Carry applicability in the registered body sections

## Claim scope

Applicability restrictions carried by Markdown Atoms.

## Claim

### Prose Claim

For RMED, carry any separate applicability boundary once in atom.content.claim_scope under ## Claim scope, before ## Claim. Its count is zero or one; require it when the full-applicability omission condition does not hold. Claim, Semantics and Details are read within that boundary. Do not repeat the same boundary as an independently maintained frontmatter, Claim or Details value.

## Details

For a formal model Definition any formal applicability expression remains in the optional formal_claim child of that one Claim, with complementary prose in the parent section. Optional prose Claim scope may clarify its boundary without copying or overriding the operative selector or condition. No extra prose scope is required solely because the Claim is formal. Local Scope Unit and Target Scope Unit remain structural references, not replacements for applicability. Other Content Roles retain their registered applicability arrangements. CA-D-479 supplies the exact headings and order.

R-only scope refinement (CA-A-1244): the optional ### Formal claim / content.claim.formal_claim is admitted only for Requirement Atoms for now. Method, Evaluation and Delivery have prose Claims with no operative formal child; code examples remain examples. Any earlier generic optional-formal wording in this Draft is limited by that Role condition. The complete one-Claim contract and optional supporting sections remain unchanged.
