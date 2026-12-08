---
atom_family: SPEC
atom_id: AN-S-1257
container:
  component: C15
tier: 3
context:
  viewpoint: SWD
state:
  status: archived
  version: 11
  updated_at: 2026-11-09 00:09:26 +0400
---
## Summary

Reuse suitable established solutions

# Summary

Reuse suitable established solutions

## Scope

New or changed PROGRAMMATIC implementation, including Tools, Apps, MCP adapters and tests.

## Claim

**To** implement declared PROGRAMMATIC behavior, prefer well-adopted, well-suited existing libraries, approaches and tools over reimplementing their mechanics; use custom mechanics **when** existing solutions cannot meet a declared requirement **or** the custom choice provides a concrete benefit.

At the real library boundary, verify the selected solution's public API, actual defaults and event behavior; do not let assumed local behavior contradict the system contract.

## Details

Candidate source: [CA-M-391@2](archive/CA-M-391-PROGRAMMATIC-CORE--reuse-suitable-established-solutions@2.md)

- Check existing Project capabilities and established solutions for actual fit, not popularity alone.
- Consider the complexity and dependency cost introduced by the choice.
- Keep custom work limited to the unmet requirement or demonstrated benefit. This Method selects no mandatory product or technology. A library default is not evidence of contract conformance: verify the real boundary for behavior such as sorting scope or popup theme and zoom, then configure or adapt it when the default conflicts with the declared behavior.

The Operator explicitly selected reuse of well-adopted and suitable libraries, approaches and tools instead of reinventing the wheel on 2026-10-15.
