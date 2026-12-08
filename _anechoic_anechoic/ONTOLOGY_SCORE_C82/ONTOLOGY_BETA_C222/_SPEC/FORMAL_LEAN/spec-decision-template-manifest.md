# Decision Template Manifest

## Meaning

A Decision records a choice and its rationale.
It is the default Template for a Spec Atom.

## Formal Manifest

```lean
def decision_template : AtomTemplate where
  name := "Decision"
  scope := .project
  parent := spec_atom_family.1
  token := "DECISION"
  aliases := ["decision"]
  default := true

def decision_template_parent : ModelRelationFact :=
  ⟨decision_template.ref.name, is_narrower_than, decision_template.parent.name⟩
```

## Formal Validation

```lean
#guard decision_template.accepts "DECISION"
```
