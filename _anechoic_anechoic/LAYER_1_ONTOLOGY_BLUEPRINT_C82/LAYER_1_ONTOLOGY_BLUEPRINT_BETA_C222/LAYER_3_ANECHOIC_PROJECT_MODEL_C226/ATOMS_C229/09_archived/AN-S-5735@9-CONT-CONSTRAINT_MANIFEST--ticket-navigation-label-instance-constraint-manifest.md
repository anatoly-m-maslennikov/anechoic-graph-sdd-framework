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
  - AN-S-5735@8
  - AN-S-5735@7
  - AN-S-5735@6
  - AN-S-5735@5
  - AN-S-5735@4
  - AN-S-5735@1
  - AN-S-5735@2
  - AN-S-5735@3
State:
  Status: archived
  Version: 9
---

## Summary

Ticket Navigation Label Instance Constraint Manifest

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5447
import Anechoic.Atoms.AN_S_5458
import Anechoic.Atoms.AN_S_5459
import Anechoic.Atoms.AN_S_5466
import Anechoic.Atoms.AN_S_5484
import Anechoic.Atoms.AN_S_5485
import Anechoic.Atoms.AN_S_5649
import Anechoic.Atoms.AN_S_5733
import Anechoic.Atoms.AN_S_5824
def ticket_navigation_label_admitted (family : AtomFamily) (template label : Option String) : Bool :=
  match label with
  | none =>
    !(family == .ticket && template.any fun token =>
      ticket_templates.any fun selected => selected.accepts token && ticket_filename_code selected == some "T")
  | some text =>
    family == .ticket && template.any fun token =>
      ticket_templates.any fun selected =>
        selected.accepts token && (ticket_filename_code selected).any (fun code =>
          code == "I" || (code == "T" && !text.trimAscii.isEmpty))

def ticket_navigation_label_constraint : InstanceConstraint (AtomFamily × Option String × Option String) where
  name := "Navigation Label by Ticket Template"
  properties := [Atom.Header.Identity.role, Atom.Header.Directive.template, Atom.Header.Directive.Ticket.label]
  holds := fun (family, template, label) => ticket_navigation_label_admitted family template label = true
```

### Meaning

Tasks require a nonblank String label at every nesting depth. Issue labels are optional.
