---
atom_family: SPEC
atom_id: AN-S-3992
container:
  component: C9
tier: 1
context:
  viewpoint: DES
state:
  status: archived
  version: 8
  updated_at: 2026-10-29 10:03:18 +0400
---
## Summary

Define Atom Content Scope

## Claim scope

The applicability boundary of an Atom's role-specific content.

## Claim

Content Scope means the part of an Atom's content that states which cases, parts or conditions its primary contribution governs. For RMED its logical path is atom.content.claim_scope and its Markdown heading is ## Claim scope. It is present zero or one time and may be omitted for full applicability only when the Claim covers the whole governed thing/topic and the whole owning context under the applicable rules; otherwise its exact boundary must be explicit. Claim scope is not another Scope Unit and is not a copy of the Local or Target Scope Unit reference. Other Content Roles retain their applicable content-scope contracts.

### Formal claim

```text
Entity/Object/Continuant/Governing Objects/Atom.Content.Claim Scope[string]{0..1}
```

## Semantics

Do not invent a Local Scope Unit for the Operator-owned Project Goal. Read Claim, Semantics and Details within the stated boundary; do not maintain a second scope declaration.

## Details

This Draft registers the RMED name without restoring Substance or adding another property/text grouping layer.
