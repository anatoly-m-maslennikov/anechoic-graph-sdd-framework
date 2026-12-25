---
Atom Family: SPEC
Atom ID: AN-S-5443
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5443@5
  - AN-S-5443@4
  - AN-S-5443@1
  - AN-S-5443@2
  - AN-S-5443@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom Context Role Constraint Manifest

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5440
import Anechoic.Atoms.AN_S_5441
import Anechoic.Atoms.AN_S_5444
import Anechoic.Atoms.AN_S_5448
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5459
import Anechoic.Atoms.AN_S_5466
import Anechoic.Atoms.AN_S_5649
import Anechoic.Atoms.AN_S_5824
def atom_context_roles : List PropertyManifest :=
  [Atom.Header.Authoring.specification, Atom.Header.Authoring.ticket, Atom.Header.Authoring.asset,
   Atom.Header.Authoring.project_config]

def atom_context_role (family : AtomFamily) (is_asset : Bool) : PropertyManifest :=
  match family with
  | .spec => Atom.Header.Authoring.specification
  | .ticket => if is_asset then Atom.Header.Authoring.asset else Atom.Header.Authoring.ticket
  | .project_config => Atom.Header.Authoring.project_config

def atom_context_roles_admitted (family : AtomFamily) (is_asset : Bool) (groups : List PropertyRef) : Bool :=
  groups.all (fun group => group == (atom_context_role family is_asset).ref)

def atom_context_role_constraint : InstanceConstraint (AtomFamily × Bool × List PropertyRef) where
  name := "Use only the Atom role's Context"
  properties := [Atom.Header.Identity.role, Atom.Header.Authoring.template,
    Atom.Header.Authoring.specification, Atom.Header.Authoring.ticket, Atom.Header.Authoring.asset,
    Atom.Header.Authoring.project_config]
  holds := fun (family, is_asset, groups) => atom_context_roles_admitted family is_asset groups = true
```
