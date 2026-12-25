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
  IS_REPLACEMENT_FOR:
  - AN-S-5927@1
State:
  Status: active
  Version: 2
---

## Summary

Do not cap Beta Runtime resources

## Claim

Do not impose fixed CPU, RAM, or disk-space caps on the Beta Runtime or its
child processes. Do not use fixed private byte or inventory limits to cap
complete staging and projection. Use resources available to the process
rather than enforcing a separate Beta quota.

## Details

The required `beta_resource_caps` Static check covers the known quota and
private byte-limit mechanisms. Public MCP request and inline-result bounds,
protocol framing, parser rules, and transaction semantics are not resource
quotas and remain unchanged.
