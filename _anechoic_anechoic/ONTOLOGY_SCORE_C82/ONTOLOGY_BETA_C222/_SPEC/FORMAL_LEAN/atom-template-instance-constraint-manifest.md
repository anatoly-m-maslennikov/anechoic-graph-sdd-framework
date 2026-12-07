# Atom Template Instance Constraint Manifest

## Meaning

Every Ticket supplies a Template value.
This check applies the Template rule for the Atom's family.

## Formal Manifest

```lean
def atom_template_constraint : InstanceConstraint (AtomFamily × Option String) where
  name := "Atom Template by Family"
  properties := [Atom.Header.family, Atom.Header.Context.template]
  holds := fun (family, template) => family = .ticket → template.isSome = true
```

## Formal Validation

```lean
example : atom_template_constraint.holds (.ticket, some "task") := by
  intro _
  rfl

example : ¬ atom_template_constraint.holds (.ticket, none) := by
  intro check
  cases check rfl
```
