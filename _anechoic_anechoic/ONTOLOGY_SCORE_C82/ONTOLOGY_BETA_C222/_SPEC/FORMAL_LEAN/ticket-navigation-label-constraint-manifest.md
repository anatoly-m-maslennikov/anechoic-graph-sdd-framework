# Ticket Navigation Label Instance Constraint Manifest

## Meaning

A Task can carry the Subtask label.
An Epic can carry the Subepic label. Both labels are optional.

## Formal Manifest

```lean
def ticket_navigation_label_admitted (family : AtomFamily) (template label : Option String) : Bool :=
  match label with
  | none => true
  | some label =>
    family == .ticket &&
      ((template == some task_template.token && label == "Subtask") ||
        (template == some epic_template.token && label == "Subepic"))

def ticket_navigation_label_constraint : InstanceConstraint (AtomFamily × Option String × Option String) where
  name := "Navigation Label by Ticket Template"
  properties := [Atom.Header.family, Atom.Header.Context.template, Atom.Header.Context.label]
  holds := fun (family, template, label) => ticket_navigation_label_admitted family template label = true
```

## Formal Validation

```lean
#guard ticket_navigation_label_admitted .ticket (some task_template.token) (some "Subtask")
#guard ticket_navigation_label_admitted .ticket (some epic_template.token) (some "Subepic")
#guard !ticket_navigation_label_admitted .ticket (some epic_template.token) (some "Subtask")
#guard ticket_navigation_label_admitted .ticket (some task_template.token) none
```
