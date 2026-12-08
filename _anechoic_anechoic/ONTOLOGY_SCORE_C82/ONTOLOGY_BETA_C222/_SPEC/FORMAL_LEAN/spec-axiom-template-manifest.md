# Axiom Template Manifest

## Meaning

An Axiom records a fundamental Project rule.
The Anechoic Project Model declares this Template.

## Formal Manifest

```lean
def axiom_template : AtomTemplate where
  name := "Axiom"
  scope := .project
  parent := spec_atom_family.1
  token := "axiom"
  allows_omission := true

def axiom_template_parent : ModelRelationFact :=
  ⟨axiom_template.ref.name, is_narrower_than, axiom_template.parent.name⟩
```

## Formal Validation

```lean
#guard axiom_template.accepts "axiom"
```
