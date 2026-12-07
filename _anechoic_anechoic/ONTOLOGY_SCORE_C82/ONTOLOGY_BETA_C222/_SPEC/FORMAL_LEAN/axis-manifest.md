# Axis Manifest

## Meaning

An Axis classifies an entity along one dimension.
Each Axis declares its Requirement and Authority, its values, and where it applies.

## Formal Manifest

```lean
inductive AxisRequirement where
  | mandatory | optional
  deriving DecidableEq, Repr

structure AxisAssignments where
  requirement : AxisRequirement
  authority : Authority

structure AxisManifest where
  name : String
  axes : AxisAssignments
  format : Type
  rule : Option (ValueRule format) := none
  applies_to : Option (List String) := none

def AxisManifest.cardinality (axis : AxisManifest) : Cardinality :=
  match axis.axes.requirement with
  | .mandatory => exactly 1
  | .optional => ⟨0, some 1⟩

def AxisManifest.value (axis : AxisManifest) : ValueDeclaration where
  format := axis.format
  rule := axis.rule
  cardinality := exactly 1
  authority := some axis.axes.authority
```

```lean
def axis_parent : ModelRelationFact :=
  ⟨"Graph/Axis", is_contained_by, graph_parent.source⟩
```

## Formal Validation

```lean
def axis_assignment_validation (axis : AxisManifest) :
    Validation .real (Option axis.format) where
  check := fun assignment =>
    match assignment with
    | none => axis.axes.requirement = .optional
    | some value => axis.value.allows value
```

```lean
example : lens_axis.name = "Lens" := rfl

example : (match (show Option (ValueRule String) from lens_axis.value.rule) with
  | some (.closed_list values) =>
      (values.length == 25) && values.contains "SPEC//DES//DOM" && !values.contains "SSOT"
  | _ => false) = true := by decide

example : authority_axis.name = "Authority" := rfl

example : authority_axis.value.format = String := rfl

example : authority_axis.value.rule = some (.closed_list ["SSOT", "Derived"]) := rfl

example : graph_scope.value.rule = some (.closed_list ["Model", "Structure"]) := rfl

example : axis_requirement.value.rule = some (.closed_list [.mandatory, .optional]) := rfl

example : [axis_requirement, authority_axis, graph_scope, lens_axis].map AxisManifest.cardinality =
    List.replicate 4 (exactly 1) := rfl

example : [temporality_axis, control_flow_axis, perspective_axis, functional_axis, transitive_axis].map
    AxisManifest.cardinality = List.replicate 5 ⟨0, some 1⟩ := rfl
```

```lean
example : ¬ (axis_assignment_validation axis_requirement).check none := by
  change AxisRequirement.mandatory ≠ AxisRequirement.optional
  decide
```

```lean
def axis_manifest_validation : Validation .model AxisManifest where
  check := fun axis =>
    Validation.require (!axis.name.trimAscii.isEmpty) "Axis name must not be blank" <|>
    Validation.require
      (axis.applies_to.all fun paths =>
        !paths.isEmpty && paths.all (fun path => !path.trimAscii.isEmpty) && decide paths.Nodup)
      "Axis applicability must list distinct nonblank paths"
```
