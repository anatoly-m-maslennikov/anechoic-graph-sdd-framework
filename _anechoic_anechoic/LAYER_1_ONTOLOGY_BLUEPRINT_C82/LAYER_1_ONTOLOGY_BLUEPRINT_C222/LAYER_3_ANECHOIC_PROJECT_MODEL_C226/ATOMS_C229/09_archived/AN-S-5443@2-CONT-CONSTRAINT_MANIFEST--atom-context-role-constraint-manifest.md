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
  - AN-S-5443@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom Context Role Constraint Manifest

## Formal Manifest

```lean
def atom_context_roles : List PropertyManifest :=
  [Atom.Header.Context.specification, Atom.Header.Context.ticket, Atom.Header.Context.asset,
   Atom.Header.Context.project_config]

def atom_context_role (family : AtomFamily) (is_asset : Bool) : PropertyManifest :=
  match family with
  | .spec => Atom.Header.Context.specification
  | .ticket => if is_asset then Atom.Header.Context.asset else Atom.Header.Context.ticket
  | .project_config => Atom.Header.Context.project_config

def atom_context_roles_admitted (family : AtomFamily) (is_asset : Bool) (groups : List PropertyRef) : Bool :=
  groups.all (fun group => group == (atom_context_role family is_asset).ref)

def atom_context_role_constraint : InstanceConstraint (AtomFamily × Bool × List PropertyRef) where
  name := "Use only the Atom role's Context"
  properties := [Atom.Header.family, Atom.Header.Context.template,
    Atom.Header.Context.specification, Atom.Header.Context.ticket, Atom.Header.Context.asset,
    Atom.Header.Context.project_config]
  holds := fun (family, is_asset, groups) => atom_context_roles_admitted family is_asset groups = true
```
