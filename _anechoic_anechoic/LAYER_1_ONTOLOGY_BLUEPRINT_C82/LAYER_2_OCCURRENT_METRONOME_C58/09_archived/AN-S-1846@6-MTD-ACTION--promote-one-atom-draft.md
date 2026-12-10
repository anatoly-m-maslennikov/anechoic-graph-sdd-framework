---
atom_family: SPEC
atom_id: AN-S-1846
container:
  component: C58
tier: 3
context:
  template: action
  viewpoint: DOM/MTD
state:
  status: archived
  version: 6
  updated_at: '2026-11-28T09:21:26.937336+00:00'
---
## Summary

Promote one Atom Draft

## Claim scope

This Action advances one selected non-container Atom revision under its
applicable Model. A SPEC Draft can become Ready or Active. A Ready
revision can become Active. The Archive Action can archive a Draft.

## Claim

When finalizing a SPEC Draft as Ready, keep the Active revision. A SPEC
ID can have one Active and one Ready revision at the same time. Use the
exact Ready reference to open an edit Draft. Finalizing that Draft as
Ready archives the previous Ready revision.

At SPEC activation, resolve the Active predecessor of the same Atom ID,
if present. Resolve different predecessor Atoms by stable ID through
`IS_REPLACEMENT_FOR`. Archive each eligible Active predecessor once.
Keep links to already Archived predecessors. Report a missing or
ambiguous target before applying effects.

For other Atom families, apply the allowed Current Status and archive
eligible Current replacement targets at publication.

Draft saves retain ID and Version. At SPEC activation, a Summary that
differs from the Active predecessor's Summary requires a new Atom ID
at Version 1. Otherwise retain the selected revision's ID and Version.
Preserve archived Versions and set Updated At on Status changes. Derive
the destination from the Model and remove the consumed carrier.

On an effect failure, stop and report completed and incomplete effects.
A Journal observation of a completed replacement identifies the
predecessor and published successor. Record it separately from the
source effects.

For missing or invalid input format or allowed value, give a short explanation and request an additional input dictionary. Wait for it; the caller may cancel while waiting, without interrupting an Action.

### Outputs

The saved revision and its Status, any archived replacement targets,
and the removed source carrier. A waiting result requests additional
input. A failure identifies incomplete effects. Report any Journal
warning separately.
