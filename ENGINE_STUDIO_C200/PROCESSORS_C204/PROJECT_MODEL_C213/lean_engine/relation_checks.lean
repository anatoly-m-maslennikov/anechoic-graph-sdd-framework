example (reverse : RelationCounterpart) :
    reverse.model_id = (relation_model_parent reverse.original).source := rfl

example (reverse : RelationCounterpart) :
    reverse.source.endpoints =
      reverse.original.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

example (reverse : RelationCounterpart) (facts : RelationFacts) (source target : String) :
    (match reverse.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts reverse.original.name target source := Iff.rfl

example : blocks.source.name = "blocks" ∧ blocks.original.name = "IS_BLOCKED_BY" := ⟨rfl, rfl⟩

example : blocks.source.endpoints =
    is_blocked_by.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

example (facts : RelationFacts) (source target : String) :
    (match blocks.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts "IS_BLOCKED_BY" target source := Iff.rfl

example : is_recursively_contained_by.source.authority = "Derived" ∧
    is_recursively_contained_by.original.authority = "Derived" := ⟨rfl, rfl⟩

example : contains_recursively.definition = .transitive_closure_of contains.source.name := rfl

example : is_property_of.endpoints = [
    ⟨{level := .model_entities, allowed_types := ["Property"]},
      {level := .model_entities, allowed_types := ["Node", "Property"]}⟩] := rfl

example : is_property_of.endpoint_constraints =
    [{side := .source, other_count := some ⟨0, some 1⟩}] := rfl

example : is_contained_by.endpoint_constraints =
    [{ side := .source, applies_to := some "Atom", other_count := some ⟨0, some 1⟩ }] := rfl

example : contains.source.endpoint_constraints =
    is_contained_by.endpoint_constraints.map
      (fun rule => {rule with side := rule.side.reverse}) := rfl

example : is_child_of.endpoint_constraints =
    [{ side := .source, applies_to := some "Atom", other_count := some ⟨0, some 1⟩ },
     { side := .source, applies_to := some "Component", other_count := some ⟨0, some 1⟩ }] := rfl

example : is_parent_of.source.endpoint_constraints =
    is_child_of.endpoint_constraints.map (fun rule => {rule with side := rule.side.reverse}) := rfl

example : [is_contained_by, contains.source, is_child_of, is_parent_of.source].map Relation.authority =
    ["SSOT", "Derived", "SSOT", "Derived"] := rfl

example : has_ssot_carrier.source.endpoint_constraints =
    [{side := .source, other_count := some ⟨1, some 1⟩}] := rfl

example : is_recursively_contained_by.model_id = contains_recursively_parent.source ∧
    contains_recursively_parent.relation.name = "IS_INSTANTIATION_OF" ∧
    contains_recursively_parent.target = relation_classifier := ⟨rfl, rfl, rfl⟩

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

example : (ShortNotation.mk .canonical "." .target_then_source).endpoints "x" "y" =
    ("y", "x") := rfl

example : (ShortNotation.mk .canonical "/" .source_then_target).endpoints "x" "y" =
    ("x", "y") := rfl

#guard is_contained_by.acyclic && is_child_of.acyclic
