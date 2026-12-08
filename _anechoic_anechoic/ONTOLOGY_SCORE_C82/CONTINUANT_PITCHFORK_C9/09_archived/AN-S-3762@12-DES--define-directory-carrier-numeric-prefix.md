---
atom_family: SPEC
atom_id: AN-S-3762
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 12
  updated_at: 2026-10-29 09:34:45 +0400
---
## Summary

Define Directory Carrier.Numeric Prefix

## Claim scope

Directory Carrier names whose applicable naming convention uses a numeric prefix.

## Claim

A Directory Carrier's Numeric Prefix **means** the leading numeric part of its Name when the applicable naming convention uses one.

### Formal claim

```text
Directory.Numeric Prefix[int]{0..1}
```

## Details

CA-D-445 allows explicit native bindings. CA-D-651 governs any registered Atom numeric-Tier filename token grammar; this definition does not require a prefix for every directory or admit a Structural Level component.

Active CA-R-1342 currently assigns Carrier definitions and classification to Delivery. That conflict remains for the later content migration; this draft does not change or supersede active rules.
