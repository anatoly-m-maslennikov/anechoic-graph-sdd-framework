# Actor Manifest

## Meaning

An Actor participates in Project work.
It describes who takes part.

## Formal Manifest

```lean
def actor_parent : ModelRelationFact :=
  ⟨"Actor", is_contained_by, anechoic_model.address⟩
```

## Formal Validation

```lean
example : (operator_parent.relation.name, operator_parent.target) = ("IS_NARROWER_THAN", "Actor") := rfl
example : (ai_agent_parent.relation.name, ai_agent_parent.target) = ("IS_NARROWER_THAN", "Actor") := rfl
```
