---
atom_family: SPEC
atom_id: AN-S-1829
container:
  component: C58
tier: 3
context:
  template: action
  lens: DOM/MTD
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1829@5
state:
  status: "active"
  version: 6
  updated_at: '2026-12-01T17:43:10+00:00'
---
## Summary

Create one Atom Draft

## Claim scope

One Draft materialization under its applicable Model. For native
SPEC and TKT use Create Update Atom under AN-S-5254 and the Carrier
rules in AN-S-5255. The procedure below applies to the legacy Action.

## Claim

Create a Draft from `newAtom` properties or from a selected existing Atom and supplied property changes. For an existing Atom read its full properties and content, merge supplied properties, and carry all others forward. Derive Draft metadata, filename and path from the resulting properties and model; the caller does not provide a filename or path. The declared Scope Unit determines placement. For a Current source with unchanged Summary and Content Role, assign the same-ID Draft Version one above the greatest occupied Version for that Atom ID; promotion retains it without another increment. If Summary or Content Role changes, the result is a new identity promoted at Version 1. Initialize Updated At when creating a Draft. Editing an existing Draft in place preserves its Version and sets Updated At to the edit time. Check formats and allowed values without a semantic gate. On missing or invalid input provide a short explanation and request an additional input dictionary; wait for it. Report an effect failure explicitly. Journal business observations are independent and nonblocking.

### Outputs

`savedDraft`, a request for additional input, or an explicit failure; any Journal warning is separate.
