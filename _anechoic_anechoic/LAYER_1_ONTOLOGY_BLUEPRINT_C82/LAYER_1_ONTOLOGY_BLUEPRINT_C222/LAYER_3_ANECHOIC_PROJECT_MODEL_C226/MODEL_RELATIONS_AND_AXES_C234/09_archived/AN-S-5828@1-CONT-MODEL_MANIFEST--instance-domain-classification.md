---
Atom Family: SPEC
Atom ID: AN-S-5828
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
State:
  Status: archived
  Version: 1
---

## Summary

Instance Domain Classification

## Meaning

Resolve the instance domain from the compiled Model ancestry.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5691
import Anechoic.Atoms.AN_S_5707
import Anechoic.Atoms.AN_S_5730
import Anechoic.Atoms.AN_S_5787
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def instance_endpoint_domain (parents : Std.HashMap String (String × String))
    (template_domain : String → Option InstanceDomain) (classifier : String) : InstanceDomain := Id.run do
  let mut current := classifier
  let mut inherits_family := true
  for _ in [:parents.size + 1] do
    let some (parent, relation) := parents[current]? | return .generic
    if current == realization.ref.name then return .realization
    if inherits_family then
      if let some domain := template_domain current then return domain
      if current == spec_atom_family.1.name then return .spec
      if current == ticket_atom_family.1.name then return .ticket
    unless [is_narrower_than.name, is_contained_by.name, is_child_of.name].contains relation do
      return .generic
    inherits_family := inherits_family && relation == is_narrower_than.name
    current := parent
  return .generic
```
