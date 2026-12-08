# Policy Template Manifest

## Meaning

A Policy states a rule for its declared scope.
Its stored Template value is policy.

## Formal Manifest

```lean
def policy_template : AtomTemplate where
  name := "Policy"
  scope := .project
  parent := spec_atom_family.1
  token := "policy"

def policy_template_parent : ModelRelationFact :=
  ⟨policy_template.ref.name, is_narrower_than, policy_template.parent.name⟩
```

## Formal Validation

```lean
#guard policy_template.accepts "policy"
#guard !policy_template.accepts "POLICY"
```
