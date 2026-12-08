# Solution Template Manifest

## Meaning

A Solution describes how a Component satisfies its API Contract.
The Solution is a separate Spec Atom.

## Formal Manifest

```lean
def solution_template : AtomTemplate where
  name := "Solution"
  scope := .project
  parent := spec_atom_family.1
  token := "solution"

def solution_template_parent : ModelRelationFact :=
  ⟨solution_template.ref.name, is_narrower_than, solution_template.parent.name⟩
```

## Formal Validation

```lean
#guard solution_template.accepts "solution"
```
