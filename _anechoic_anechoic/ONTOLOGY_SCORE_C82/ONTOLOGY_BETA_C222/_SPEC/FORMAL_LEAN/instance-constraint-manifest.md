# Instance Constraint Manifest

## Meaning

An Instance Constraint relates two or more distinct Properties of one instance.
A rule on one Property belongs in that Property Manifest.

## Formal Manifest

```lean
structure InstanceConstraint (Instance : Type) where
  name : String
  properties : List PropertyManifest
  holds : Instance → Prop
  uses_distinct_properties :
    2 ≤ properties.length ∧ (properties.map PropertyManifest.ref).Nodup := by decide
```

## Formal Validation

```lean
theorem instance_constraint_has_multiple_properties {Instance : Type}
    (constraint : InstanceConstraint Instance) :
    2 ≤ (constraint.properties.map PropertyManifest.ref).length := by
  simpa using constraint.uses_distinct_properties.1
```

```lean
def instance_constraint_validation {Instance : Type} :
    Validation .model (InstanceConstraint Instance) where
  check := fun constraint =>
    Validation.require (!constraint.name.trimAscii.isEmpty) "Instance Constraint name must not be blank"
```
