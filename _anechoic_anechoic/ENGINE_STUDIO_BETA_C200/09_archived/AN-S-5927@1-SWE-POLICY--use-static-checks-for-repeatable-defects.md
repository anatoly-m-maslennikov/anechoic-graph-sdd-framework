---
Atom Family: SPEC
Atom ID: AN-S-5927
Context:
  Template: policy
  Specification:
    Tier: 2
    Viewpoint: SWE
Relations:
  IS_CONTAINED_BY: C200
State:
  Status: archived
  Version: 1
---

## Summary

Use Static checks for repeatable defects

## Claim

When a concrete defect establishes a repeatable source rule, add one focused
failing Static check for that precedent and materially similar cases. Show
that the check passes compliant source and fails a representative violation.
That evidence closes the source-rule fix; do not require a separate manual
review or rerun unrelated suites to find more instances of the same defect.
Do not use a Static pass as evidence for behavior the check cannot observe.

## Details

The private Beta processing path does not impose fixed RAM, CPU-time, or
disk-space quotas, or fixed byte or inventory budgets on complete staging and
projection. Enforce this with the required beta_resource_caps check. The
check covers equivalent quota mechanisms and the affected private transport,
file-capture, and validation boundaries. Public MCP envelopes, bounded inline
responses, parser rules, framing, and transaction semantics are separate
contracts; this policy does not remove them or replace live release gates.
