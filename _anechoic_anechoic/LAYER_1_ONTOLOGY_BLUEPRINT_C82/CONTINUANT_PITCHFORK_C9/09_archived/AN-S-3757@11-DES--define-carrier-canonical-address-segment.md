---
atom_family: SPEC
atom_id: AN-S-3757
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 11
  updated_at: 2026-10-29 09:34:45 +0400
---
## Summary

Define Carrier.Canonical Address.Segment

## Claim scope

Carriers whose canonical address format has component segments.

## Claim

A Canonical Address Segment **means** one component of a Carrier's Canonical Address under its applicable address format.

### Formal claim

```text
Carrier.Canonical Address.Segment[string]{1}
```

## Details

CA-D-301 governs project-owned address segments; CA-D-352 treats status subdirectories as placement components. Filesystem separators and portable-name restrictions are not imposed on every database address by this definition.

Active CA-R-1342 currently assigns Carrier definitions and classification to Delivery. That conflict remains for the later content migration; this draft does not change or supersede active rules.
