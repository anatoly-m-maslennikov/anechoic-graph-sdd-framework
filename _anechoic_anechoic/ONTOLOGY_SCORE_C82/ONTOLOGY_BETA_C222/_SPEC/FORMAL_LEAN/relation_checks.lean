example : blocks.source.name = "BLOCKS" ∧ blocks.target.name = "IS_BLOCKED_BY" := ⟨rfl, rfl⟩

example : blocks.source.endpoints =
    is_blocked_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

example (facts : RelationFacts) (source target : String) :
    (match blocks.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts "IS_BLOCKED_BY" target source := Iff.rfl

example : is_recursively_contained_by.source.authority = "Derived" ∧
    is_recursively_contained_by.target.authority = "Derived" := ⟨rfl, rfl⟩

example : is_property_of.endpoints = [
    ⟨{level := .model_entities, allowed_types := ["Property"]},
      {level := .model_entities, allowed_types := ["Node", "Property"]}⟩] := rfl

example : is_property_of.endpoint_constraints =
    [{side := .source, other_count := some ⟨0, some 1⟩}] := rfl

#guard is_contained_by.endpoint_constraints.any fun rule =>
  rule.side == .source && rule.applies_to ==
    some "Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom" &&
    rule.other_count == some ⟨1, some 1⟩

example : contains.source.endpoint_constraints =
    is_contained_by.endpoint_constraints.map
      (fun rule => {rule with side := rule.side.reverse}) := rfl

#guard is_child_of.endpoints.length == 2

example : has_ssot_carrier.source.endpoint_constraints =
    [{side := .source, other_count := some ⟨1, some 1⟩}] := rfl

example : is_counterpart_of.authority = "SSOT" := rfl

example : is_counterpart_of.endpoints =
    [{source := {level := .model_entities, allowed_types := ["Derived Relation"]},
      target := {level := .model_entities, allowed_types := ["Relation"]}}] := rfl

example : contains.source.short_notations =
    [⟨.canonical, "/", .source_then_target⟩] := rfl

example : has_narrower.source.short_notations =
    [⟨.canonical, "//", .source_then_target⟩] := rfl

example : is_narrower_than.short_notations =
    [⟨.canonical, "<//", .source_then_target⟩] := rfl

example : is_property_of.short_notations =
    [⟨.canonical, ".", .target_then_source⟩] := rfl

example : is_property_of.authority = "SSOT" := rfl

example : is_contained_by.short_notations = [] := rfl
example : is_instance_of.short_notations =
    [⟨.canonical, "<$", .source_then_target⟩] := rfl

example : has_instance.source.short_notations =
    [⟨.canonical, "$", .source_then_target⟩] := rfl
example : has_property.source.short_notations = [] := rfl

example : has_axis_value.short_notations =
    [⟨.concern_path, ">|", .source_then_target⟩] := rfl

example : is_axis_value_for.source.short_notations =
    [⟨.concern_path, "|<", .source_then_target⟩] := rfl

example : is_counterpart_of.short_notations =
    [⟨.canonical, "<-->", .target_then_source⟩] := rfl

example : (ShortNotation.mk .canonical "<-->" .target_then_source).endpoints
    "CONTAINS_RECURSIVELY" "IS_RECURSIVELY_CONTAINED_BY" =
    ("IS_RECURSIVELY_CONTAINED_BY", "CONTAINS_RECURSIVELY") := rfl

example : (ShortNotation.mk .canonical "." .target_then_source).endpoints "x" "y" =
    ("y", "x") := rfl

example : (ShortNotation.mk .canonical "/" .source_then_target).endpoints "x" "y" =
    ("x", "y") := rfl

#guard contains.source.endpoints.any fun pair =>
  pair.source.level == .model_entities &&
    pair.source.allowed_types.contains "Graph" && pair.target.allowed_types.contains "Property"
