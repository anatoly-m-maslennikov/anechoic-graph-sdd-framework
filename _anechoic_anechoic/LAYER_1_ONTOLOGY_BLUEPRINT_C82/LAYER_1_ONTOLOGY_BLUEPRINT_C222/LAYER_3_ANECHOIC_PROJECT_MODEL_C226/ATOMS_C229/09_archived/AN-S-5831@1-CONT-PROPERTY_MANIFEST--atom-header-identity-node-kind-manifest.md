---
Atom Family: SPEC
Atom ID: AN-S-5831
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
State:
  Status: archived
  Version: 1
---

## Summary

Atom.Header.Identity.Node kind Manifest

## Meaning

Node kind names the Model Node that defines an Atom.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5824
import Anechoic.Atoms.AN_S_5830
namespace Atom.Header.Identity

def node_kind : PropertyManifest where
  property := ⟨"Node kind"⟩
  subject := .owned (.property Atom.Header.identity.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.closed_list ["Atom"])
    authority := some "SSOT"
  }

end Atom.Header.Identity
```
