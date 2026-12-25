---
Atom Family: SPEC
Atom ID: AN-S-5735
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5735@1
State:
  Status: archived
  Version: 2
---

## Summary

Ticket Navigation Label Instance Constraint Manifest

## Formal Manifest

```lean
def ticket_navigation_label_admitted (family : AtomFamily) (template label : Option String) : Bool :=
  match label with
  | none => true
  | some _ =>
    family == .ticket && template.any fun token =>
      ticket_templates.any fun selected =>
        selected.accepts token && (ticket_filename_code selected).any (fun code => code == "T" || code == "I")

def ticket_navigation_label_constraint : InstanceConstraint (AtomFamily × Option String × Option String) where
  name := "Navigation Label by Ticket Template"
  properties := [Atom.Header.family, Atom.Header.Context.template, Atom.Header.Context.Ticket.label]
  holds := fun (family, template, label) => ticket_navigation_label_admitted family template label = true
```

### Meaning

Tasks and Issues can carry an optional String label at any nesting depth. A label serves navigation.
