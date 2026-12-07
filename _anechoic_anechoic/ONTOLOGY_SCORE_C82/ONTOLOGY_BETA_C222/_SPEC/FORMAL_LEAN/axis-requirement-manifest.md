# Axis Requirement Manifest

## Meaning

Requirement classifies an Axis as Mandatory or Optional.
Requirement itself is Mandatory.

## Formal Manifest

```lean
def axis_requirement : AxisManifest where
  name := "Requirement"
  axes := { requirement := .mandatory, authority := .ssot }
  format := AxisRequirement
  rule := some (.closed_list [.mandatory, .optional])
  applies_to := some [axis_parent.source]

def axis_requirement_parent : ModelRelationFact :=
  ⟨meta_axis.parent_fact.source ++ "//" ++ axis_requirement.name, is_narrower_than, meta_axis.parent_fact.source⟩
```

## Formal Validation

```lean
#guard (axis_manifest_validation.check axis_requirement).isNone

theorem axis_requirement_closed_values : axis_requirement.value.rule = some (.closed_list [.mandatory, .optional]) := rfl
```

```lean
theorem axis_requirement_assignment_presence : ¬ (axis_assignment_validation axis_requirement).check none := by
  change AxisRequirement.mandatory ≠ AxisRequirement.optional
  decide
```
