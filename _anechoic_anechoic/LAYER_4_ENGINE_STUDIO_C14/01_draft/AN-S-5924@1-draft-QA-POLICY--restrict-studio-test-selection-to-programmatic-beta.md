---
atom_family: SPEC
atom_id: AN-S-5924
container:
  component: C14
tier: 1
context:
  template: POLICY
  viewpoint: QA
state:
  status: draft
  version: 1
  updated_at: '2026-12-24T14:11:56Z'
---

## Summary

Restrict Studio test selection to Programmatic Beta

## Claim

### Prose Claim

Select only explicitly registered Programmatic Beta checks in Studio QA.
Do not dispatch Current Studio tests or canaries through an automatic gate,
manual Studio selector, or release candidate check. Legacy test files may
remain for historical reference; they are not a test roster. This policy
does not disable QA for other products. Beta may exercise shared code
through its own supported boundary.

Validate the selected roster before dispatch. For a missing, empty or invalid
required Beta roster, refuse the phase or report it unverified. Do not fall
back to Current, automatically discover an unregistered suite, or report
an unrun gate as passed. Affected selection requires evidence of parity with
the full Beta roster. When its coverage is unknown, select the full registered
Beta roster.
