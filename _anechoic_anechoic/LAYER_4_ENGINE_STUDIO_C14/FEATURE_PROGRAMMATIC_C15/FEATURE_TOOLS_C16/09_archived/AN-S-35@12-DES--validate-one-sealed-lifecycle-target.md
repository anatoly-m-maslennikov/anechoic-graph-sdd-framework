---
atom_family: SPEC
atom_id: AN-S-35
container:
  component: C16
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 12
  updated_at: 2026-10-26 05:59:45 +0400
---
## Summary

Validate one sealed lifecycle target

# Summary

Validate one sealed lifecycle target

## Scope

Single-target/predecessor validation and Relation diagnostics before a selected lifecycle operation is delegated.

## Claim

The dispatcher **must** accept exactly one resolved target and, for Replace, exactly one resolved active predecessor and the complete native successor Carrier set. It seals identity, path, filename, expected Version/digest, requested operation/result, and applicable status-model revision before delegation. It preserves the native Create/Update/Replace Carrier and successor-set guards. It checks active inbound and outgoing Relations whose targets would become invalid, unresolved, or semantically inconsistent after the proposed result; it returns every detected broken active inbound/outgoing reference as a diagnostic and does not silently retarget or repair it.

Preview is the default and writes no Carrier, history, or effect. Mutation requires an explicitly authorized Project-local MCP request with the sealed target and delegation envelope; a stale seal, missing authorization, invalid target/predecessor, or failed structural/currentness check prevents mutation. A model-admitted authorized Change Status, including Archive, remains dispatchable when its resulting active references are broken: it performs the admitted status transition and reports those broken references and active referrers for the separate authorized repair Workflow; diagnostics are not automatic retargeting or a blanket lifecycle veto.

## Details

Bulk targeting, generalized relation repair, and arbitrary destructive changes are outside this one-target slice.
