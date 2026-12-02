---
atom_family: SPEC
atom_id: AN-S-5260
container:
  component: C115
tier: 0
context:
  template: component_contract
  lens: SPEC
relations:
  ANSWERS:
  - AN-S-5259@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T23:08:39+00:00'
---
## Summary

Serve one Project database

## Guarantee

Non-frontend Components can use RO and RW through their corresponding DB
adapter libraries. Admit each call against the calling Component, its
declared interface, its Project instance, and its operation grant. Enforce
the caller and grant checks at the server. Verify use of the adapters in
the code and call graph. Reject requests that lack a valid binding.

Admit neither MCP nor the IWE Console frontend to either interface. Give
them no DB adapter import permission, client declarations, or DB grants.
The API Backend owns their mediated operations. Its own database calls
are subject to the same admission rules as other non-frontend callers.

RO admits read-only SQL and gives independent readers a complete committed
snapshot per request. RW serializes authorized writes and publishes each
bounded batch in one transaction. The Workbench operation route uses RW
because it can create or change Results and saved state. Its operation
grants remain separate from arbitrary SQL writes. If a batch or publication fails, roll
back its projection and Result changes and return an error receipt.

C115 has zero cross-Component code imports and exports and zero outbound
Component calls. Each adapter is a library in the caller's process. RO
imports no Programmatic Component. RW may import only RO.

C111 reads its catalog through RO under its own principal. Its Project file
validation and write guard apply independently. Its source receipt remains
separate from projection publication. Current remains the default.
