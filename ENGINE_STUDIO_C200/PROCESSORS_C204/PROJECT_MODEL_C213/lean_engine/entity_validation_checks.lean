import atom_validation_fixtures

namespace Anechoic.Model

open Lean Anechoic.RelationModel Anechoic.ManifestChecks Anechoic.AtomValidationFixtures

#guard (property_declaration_validation.check { Atom.Header.Revision.version with cardinality := ⟨0, some 2⟩ }).isSome
#guard (property_declaration_validation.check { Atom.Header.Revision.version with cardinality := ⟨0, none⟩ }).isSome
#guard (property_declaration_validation.check { Atom.Header.Revision.version with
  value := { format := Nat, cardinality := ⟨1, none⟩ } }).isNone
#guard [PropertySubject.global, .owned (.node atom.ref), .owned (.property Atom.header.ref)].all fun subject =>
  ([⟨0, some 1⟩, exactly 0, exactly 1] : List Cardinality).all fun bounds =>
    let property := { Atom.Header.Revision.version with subject, cardinality := bounds }
    (property_declaration_validation.check property).isNone &&
      property.base.owner == subject && property.base.name == "version"

#guard [({ Atom.Header.Revision.version with property := ⟨" "⟩ } : PropertyDeclaration),
    { Atom.Header.Revision.version with subject := .owned (.node ⟨" "⟩) },
    { Atom.Header.Revision.version with subject := .owned (.property ⟨some atom.ref, []⟩) },
    { Atom.Header.Revision.version with cardinality := ⟨2, some 1⟩ },
    { Atom.Header.Revision.version with child_names := some (.closed_list ["A", "A"]) }].all fun property =>
  (property_declaration_validation.check property).isSome

#guard
  let accepts := (compile_property_rule Atom.Header.Identity.id string_value_codec).accepts .spec
  (accepts (.str "AN-ADA-123")).isOk &&
    !(accepts (.str "AN-ada-123")).isOk &&
    !(accepts (.str "AN--123")).isOk

#guard (property_declaration_validation.check
  { Atom.Header.Revision.ref_id with formula := none }).isSome
#guard (property_declaration_validation.check
  { Atom.Header.Revision.version with formula := some { input := Nat, evaluate := fun n => n } }).isSome
#guard let carrier_path : System.FilePath := "atoms/AN-S-100.md"
  let path_formula := Atom.Header.Carrier.File.path.formula.get (by decide)
  let name_formula := Atom.Header.Carrier.File.name.formula.get (by decide)
  if has_name : carrier_path.fileName.isSome then
    let path : String := path_formula.evaluate carrier_path
    let name : String := name_formula.evaluate ⟨carrier_path, has_name⟩
    path == "atoms/AN-S-100.md" && name == "AN-S-100.md"
  else false
#guard atom_relation_names.contains is_blocked_by.name
#guard !(atom_relation_names.contains "UNKNOWN_RELATION")
#guard Component.relations.child_names == some (.closed_list [has_formal_spec.name, has_endpoints.name])
#guard
  let child := { Component.name with
    property := ⟨has_endpoints.name⟩
    subject := .owned (.property Component.relations.ref) }
  (property_child_name_issue [Component.relations, child]).isNone &&
    (property_child_name_issue
      [Component.relations, { child with property := ⟨"UNDECLARED"⟩ }]).isSome

#guard Anechoic.AbstractModel.Node.root_properties.admits ["Name", "Additional"]
#guard Anechoic.AbstractModel.Axis.root_properties.admits ["Name", "Allowed Values", "Additional"]
#guard !(Anechoic.AbstractModel.Relation.root_properties.admits ["Name", "Source", "Target", "Additional"])
#guard !(Anechoic.AbstractModel.Property.root_properties.admits ["Name", "Owner", "Value Format"])
#guard Anechoic.AbstractModel.Property.root_properties.admits ["Name", "Owner", "Value Format", "Value Cardinality"]
#guard !(Anechoic.AbstractModel.Property.root_properties.admits
  ["Name", "Owner", "Value Format", "Value Cardinality", "Additional"])

private def review_property : PropertyDeclaration where
  property := ⟨"Review"⟩
  authority := "SSOT"
  subject := .owned (.property ⟨some spec_atom_family.node_ref, ["Content"]⟩)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

private def spec_template : EntityTemplate :=
  ⟨solution_template.token, spec_atom_family.node_ref, [compile_property_rule review_property string_value_codec]⟩

private def expect_result (label : String) (result : Except String α)
    (error_prefix : Option String := none) : IO Unit := do
  match result, error_prefix with
  | .ok _, none => pure ()
  | .error issue, some expected =>
    unless issue.startsWith expected do throw (IO.userError s!"{label}: {issue}")
  | .error issue, none => throw (IO.userError s!"{label}: false rejection: {issue}")
  | .ok _, some expected => throw (IO.userError s!"{label}: false acceptance, expected {expected}")

#eval show IO Unit from do
  let specification := entity_model spec_atom_family.node_ref
  let ticket : ModelEntity := {
    entity_model ticket_atom_family.node_ref with template := some ⟨"task", ticket_atom_family.node_ref, []⟩
  }
  let config := entity_model project_config_atom_family.node_ref
  let reviewed : ModelEntity := {
    entity_model spec_atom_family.node_ref with template := some spec_template
  }
  let ticket_sample : AtomFixture := { family := .ticket, status := .str "in_queue", template := some "task" }
  let reviewed_sample : AtomFixture := {
    template := some solution_template.token, content_extra := #[occurrence "Review" #[.str "Accepted"]]
  }
  let relation := occurrence "IS_BLOCKED_BY" #[.str "AN-T-002"]
  let cases := [
    ("Specification", specification, fixture {}, none),
    ("Ticket", ticket, fixture ticket_sample, none),
    ("Project Config", config, fixture { family := .project_config, status := .str "active" }, none),
    ("Ticket Relation", ticket, fixture { ticket_sample with other_relations := #[relation] }, none),
    ("Applied Template", reviewed, fixture reviewed_sample, none),
    ("Integer Status", specification, fixture { status := toJson (3 : Nat) }, some "Header.Revision.status:"),
    ("Status from another family", specification, fixture { status := .str "in_queue" }, some "Header.Revision.status:"),
    ("Project Config Ready", config, fixture { family := .project_config }, none),
    ("Project Config rejects Ticket Status", config,
      fixture { family := .project_config, status := .str "in_queue" }, some "Header.Revision.status:"),
    ("Zero Version", specification, fixture { version := toJson (0 : Nat) }, some "Header.Revision.version:"),
    ("String Version", specification, fixture { version := .str "1" }, some "Header.Revision.version:"),
    ("Null Summary", specification, fixture { summary := some .null }, some "Content.Summary:"),
    ("Missing Summary after Draft", specification, fixture { summary := none }, some "Content.Summary:"),
    ("Draft omits Summary", specification, fixture { status := .str "draft", summary := none }, none),
    ("Non-Draft Summary needs filename text", specification, fixture { summary := some (.str "  ") },
      some "Content.Summary:"),
    ("Duplicate Summary", specification,
      fixture { content_extra := #[occurrence "Summary" #[.str "Again"]] }, some "Content.Summary:"),
    ("Too many ID values", specification, fixture { id := some #[.str "AN-S-100", .str "AN-S-101"] }, some "Header.Identity.ID:"),
    ("Missing ID value", specification, fixture { id := some #[] }, some "Header.Identity.ID:"),
    ("Wrong Role", specification, fixture { role := some "Project Config" }, some "Header.Identity.Role:"),
    ("Unknown Role", specification, fixture { role := some "Unknown" }, some "Header.Identity.Role:"),
    ("Wrong Node kind", specification, fixture { node_kind := .str "Component" }, some "Header.Identity.Node kind:"),
    ("Text update time", specification, fixture { updated_at := some (.str "2026-01-01T00:00:00Z") }, none),
    ("Invalid update timestamp", specification, fixture { updated_at := some (.str "yesterday") },
      some "Header.Revision.updated_at: Value violates its Property rule"),
    ("Non-text update time", specification, fixture { updated_at := some (.num 0) }, some "Header.Revision.updated_at:"),
    ("Wrong Template", reviewed, fixture { reviewed_sample with template := some "another" },
      some "Header.Directive.Template:"),
    ("Missing Template Property", reviewed, fixture { reviewed_sample with content_extra := #[] },
      some "Content.Review:"),
    ("Unapplied Template Property", specification, fixture { content_extra := reviewed_sample.content_extra },
      some "Content.Review:"),
    ("Ticket-only Relation on Specification", specification, fixture { other_relations := #[relation] },
      some "Header.Relations.IS_BLOCKED_BY:"),
    ("Malformed occurrence", specification, .arr #[.str "Header"], some "Expected [Property label"),
    ("Missing roots", specification, .arr #[], some "Content:"),
    ("Present optional parent with invalid child value count", specification,
      fixture { header_extra := #[occurrence "Concern" #[] #[occurrence "Subject" #[]]] },
      some "Header.Concern.Subject:"),
    ("Root holds no direct values", specification,
      fixture { header_values := #[.null] }, some "Header: invalid value count")
  ]
  for (label, entity, input, expected) in cases do
    expect_result label (validate_entity_instance entity input) expected
  expect_result "Ticket Model requires a concrete Template"
    (validate_model_entity (entity_model ticket_atom_family.node_ref)) (some "Header.Directive.Template:")
  expect_result "A Task with a known Model kind does not need a Template" (validate_entity_instance ticket
    (fixture { ticket_sample with template := none }))
  let mut differential := 0
  for (model, sample) in [(specification, ({} : AtomFixture)), (ticket, ticket_sample),
      (config, { family := .project_config })] do
    for status in ["active", "draft", "ready", "archived", "in_queue", "done", "review", "unknown"] do
      let accepted := decide (status ∈ allowed_atom_statuses sample.family)
      expect_result s!"Status parity for {sample.family.marker}/{status}"
        (validate_entity_instance model (fixture { sample with status := .str status }))
        (if accepted then none else some "Header.Revision.status:")
      differential := differential + 1
  for version in ([0, 1, 2, 3] : List Nat) do
    let admission : Decidable (Atom.Header.Revision.version.allows version) :=
      inferInstanceAs (Decidable (1 ≤ version))
    expect_result s!"Version parity for {version}"
      (validate_entity_instance specification (fixture { version := toJson version }))
      (if @decide _ admission then none else some "Header.Revision.version:")
  expect_result "Template outside its family" (validate_model_entity {
    entity_model ticket_atom_family.node_ref with template := some spec_template
  }) (some "Header.Directive.Template: unknown TKT Template")
  expect_result "Unknown entity" (validate_model_entity (entity_model ⟨"Unknown"⟩))
    (some "Expected exactly one narrowing parent")
  let compiled_review := compile_property_rule review_property string_value_codec
  let blank_name := { compiled_review with ref := ⟨some spec_atom_family.node_ref, ["Content", " "]⟩ }
  expect_result "Compiled named Property inherits the Pattern name rule"
    (validate_model_entity { specification with properties := specification.properties ++ [blank_name] })
    (some "Content. : invalid compiled Property declaration")
  let wrong_format : PropertyDeclaration := {
    Atom.Content.summary with
      subject := .owned (.property ⟨some spec_atom_family.node_ref, ["Content"]⟩)
      value := { format := Nat, cardinality := exactly 1 }
      formula := none
  }
  expect_result "Conflicting inherited format" (validate_model_entity {
    entity_model spec_atom_family.node_ref with template := some { spec_template with
      properties := [compile_property_rule wrong_format nat_value_codec] }
  }) (some "Content.Summary: conflicting")
  let wrong_bounds : PropertyDeclaration := {
    Atom.Header.Revision.version with
      subject := .owned (.property ⟨some spec_atom_family.node_ref, Atom.Header.revision.ref.path⟩)
      cardinality := exactly 0
  }
  expect_result "Conflicting inherited cardinalities" (validate_model_entity {
    entity_model spec_atom_family.node_ref with template := some { spec_template with
      properties := [compile_property_rule wrong_bounds nat_value_codec] }
  }) (some "Header.Revision.version: conflicting")
  let orphan : PropertyDeclaration := {
    review_property with subject := .owned (.property ⟨some spec_atom_family.node_ref, ["Missing"]⟩)
  }
  expect_result "Orphaned Template Property" (validate_model_entity {
    entity_model spec_atom_family.node_ref with template := some { spec_template with
      properties := [compile_property_rule orphan string_value_codec] }
  }) (some "Missing.Review: unknown Property owner")
  expect_result "Duplicate upstream Property" (validate_model_entity {
    entity_model spec_atom_family.node_ref with
      properties := compiled_atom_properties ++ compiled_atom_properties
  }) (some "Duplicate Model Property declaration")
  expect_result "Missing upstream identity" (validate_model_entity {
    entity_model spec_atom_family.node_ref with
      properties := compiled_atom_properties.filter (fun property => property.ref != atom_identity)
  }) (some "Header.Identity.ID: missing Property")
  let subtype : NodeRef := ⟨"Reviewed Specification"⟩
  let extra : PropertyDeclaration := {
    review_property with subject := .owned (.property ⟨some subtype, ["Content"]⟩)
  }
  let narrowing : ModelRelationFact := ⟨subtype.name, is_narrower_than, decision_template.ref.name⟩
  let descendant : ModelEntity := {
    entity_model subtype with
      parents := narrowing :: compiled_atom_parents
      properties := compile_property_rule extra string_value_codec :: compiled_atom_properties
  }
  expect_result "Valid descendant" (validate_entity_instance descendant (fixture {
    content_extra := reviewed_sample.content_extra
  }))
  expect_result "Descendant Property is required" (validate_entity_instance descendant (fixture {}))
    (some "Content.Review:")
  let open_review : PropertyDeclaration := {
    review_property with value := { format := String, cardinality := exactly 1, rule := some .open_list }
  }
  let review_value : AllowedValue open_review := ⟨"Accepted", rfl⟩
  let restricted : ModelEntity := {
    entity_model spec_atom_family.node_ref with template := some { spec_template with
      properties := [compile_property_rule open_review string_value_codec (fun _ => [review_value.value])] }
  }
  expect_result "Declared open-list value" (validate_entity_instance restricted (fixture reviewed_sample))
  expect_result "Undeclared open-list value" (validate_entity_instance restricted (fixture {
    reviewed_sample with content_extra := #[occurrence "Review" #[.str "Other"]]
  })) (some "Content.Review:")
  IO.println s!"PASS {cases.length + 1} Atom fixtures, {differential + 4} Status/Version comparisons, and 11 additional Model/instance probes"

#eval show IO Unit from do
  let task := entity_model task_template.ref
  let edge (child parent : String) : ModelRelationFact := ⟨child, is_narrower_than, parent⟩
  let review := task.kind.name ++ "//Review"
  let other_review := issue_template.ref.name ++ "//Review"
  let parents := edge review task.kind.name :: edge other_review issue_template.ref.name :: task.parents
  let descendant (label : String) : ModelEntity :=
    let child := review ++ "//" ++ label
    { task with kind := ⟨child⟩, parents := edge child review :: parents }
  expect_result "Task cannot repeat above its grandchild"
    (validate_model_entity (descendant "Task")) (some "Repeated Model name 'Task' on one parent chain")
  expect_result "A distinct descendant can inherit Task when another branch also has Review"
    (validate_model_entity (descendant "Review Note"))
  expect_result "An address segment outside the true parent chain can be a local name"
    (validate_model_entity (descendant "Artifact"))
  let above_atom := [atom_parent.source, node_parent.source, graph_parent.source]
  let partial_model (model : ModelEntity) : ModelEntity :=
    { model with parents := model.parents.filter (fun fact => !above_atom.contains fact.source) }
  for label in ["Node", graph.name, anechoic_model.name] do
    let repeated_model := descendant label
    for model in [repeated_model, partial_model repeated_model] do
      expect_result "An omitted namespace fact cannot hide an ancestor's declared local name"
        (validate_model_entity model) (some s!"Repeated Model name '{label}' on one parent chain")
  expect_result "A partial roster can inherit the governing namespace declarations"
    (validate_model_entity (partial_model (descendant "Review Note")))
  expect_result "The canonical root's address can be a distinct local name"
    (validate_model_entity (descendant anechoic_model.address))
  let wrong_namespace := task.parents.map fun fact => if fact.source == node_parent.source then
      { fact with target := anechoic_model.address } else fact
  expect_result "A caller cannot remove Graph by changing the declared parent of Node"
    (validate_model_entity { task with parents := wrong_namespace })
    (some (node_parent.source ++ " does not have its declared Model parent"))
  let moved := task.parents.map fun fact => if fact.source == task.kind.name then
      { fact with target := issue_template.ref.name } else fact
  let ticket := entity_model ticket_atom_family.node_ref
  let selected := { ticket with template := some ⟨epic_template.token, ticket.kind, []⟩ }
  for model in [entity_model epic_template.ref, selected] do
    expect_result "Epic requires the declared Task parent throughout its ancestry"
      (validate_model_entity { model with parents := moved })
      (some "Header.Directive.Template: task does not have its declared Model parent")
    expect_result "Epic can inherit Task and can be selected from Ticket" (validate_model_entity model)
  expect_result "An unrelated Ticket branch still admits its Template alias"
    (validate_model_entity { ticket with parents := moved, template := some ⟨"PROBLEM", ticket.kind, []⟩ })
  let cross_family := task.parents.map fun fact => if fact.source == decision_template.ref.name then
      { fact with target := task.kind.name } else fact
  expect_result "Moving a declared Template to another family preserves its parent obligation"
    (validate_model_entity { task with kind := decision_template.ref, parents := cross_family })
    (some "Header.Directive.Template: DECISION does not have its declared Model parent")
  let model_templates := Stage2.model_templates.map (·.address)
  let declared := derived_property_declaration_parent
  for (address, parent) in [(declared.source ++ " Extension", declared.target),
                            (declared.source ++ "//Project Rule", declared.source)] do
    let fact : ModelRelationFact := ⟨address, is_narrower_than, parent⟩
    let result ← (verify_compiled_entities (fact :: compiled_atom_parents) compiled_atom_properties
      compiled_project_config_templates model_templates).toBaseIO
    match result with
    | .error (.userError message) =>
      unless message == s!"{address}: Header.Directive.Template: DECISION does not apply to {address}" do
        throw (IO.userError s!"Unexpected Model template descendant diagnostic: {message}")
    | _ => throw (IO.userError s!"Expected an unregistered Specification kind to fail: {address}")
  IO.println "PASS local names and declared Template parents across the effective ancestry"

#eval show IO Unit from do
  let task := entity_model task_template.ref
  let sample : AtomFixture := { family := .ticket, status := .str "in_work", template := some "task" }
  let id := Atom.Header.Identity.id
  let local_id := { id with
    subject := .owned (.property ⟨some task.kind, Atom.header.ref.path⟩),
    cardinality := ⟨0, some 1⟩, after := none }
  let local_rule := compile_property_rule local_id string_value_codec
  let replace (rule : CompiledPropertyRule) : ModelEntity :=
    { task with properties := rule :: task.properties.filter (fun property => property.ref != atom_identity) }
  let missing := some "Header.Identity.ID: missing Property required by the Atom Model"
  expect_result "A Task-local Property cannot substitute for the Atom identity"
    (validate_model_entity (replace local_rule)) missing
  expect_result "A Task without an ID cannot use a Model that substitutes a local identity"
    (validate_entity_instance (replace local_rule) (fixture { sample with include_id := false })) missing
  let refined := { task with properties := local_rule :: task.properties }
  expect_result "A compatible Task declaration retains the inherited Atom ID"
    (validate_entity_instance refined (fixture sample))
  expect_result "The inherited Atom ID remains mandatory after a Task refinement"
    (validate_entity_instance refined (fixture { sample with include_id := false }))
    (some "Header.Identity.ID: invalid Property occurrence count")
  let optional := { id with cardinality := ⟨0, some 1⟩ }
  let optional_value := { id with value := { id.value with cardinality := ⟨0, some 1⟩ } }
  let numeric := { id with value := { format := Nat, cardinality := exactly 1 }, formula := none }
  let derived := { id with authority := "Derived", formula := some {
    input := String, evaluate := fun value => value } }
  for rule in [compile_property_rule optional string_value_codec, compile_property_rule optional_value string_value_codec,
      compile_property_rule numeric nat_value_codec, compile_property_rule derived string_value_codec] do
    expect_result "The Atom-owned identity keeps its declared format, bounds and Authority"
      (validate_model_entity (replace rule)) (some "Header.Identity.ID: does not match the Atom identity declaration")
  let summary := Atom.Content.summary
  let local_summary := { summary with subject := .owned (.property ⟨some task.kind, Atom.content.ref.path⟩) }
  let substituted_summary := compile_property_rule local_summary string_value_codec ::
    task.properties.filter (fun property => property.ref != summary.ref)
  expect_result "A built-in Instance Constraint requires its exact Property owner"
    (validate_model_entity { task with properties := substituted_summary })
    (some "Content.Summary: missing Property required by the Atom Model")
  IO.println "PASS exact inherited identity and Instance Constraint Property references"

#eval show IO Unit from do
  let task := entity_model task_template.ref
  let sample : AtomFixture := { family := .ticket, status := .str "in_work", template := some "task" }
  let slot : PropertyDeclaration := {
    property := ⟨"Empty Slot"⟩, authority := "SSOT", subject := .owned (.property ⟨some task.kind, Atom.content.ref.path⟩),
    cardinality := exactly 1, value := { format := Empty, cardinality := exactly 1 } }
  let extra (rules : List CompiledPropertyRule) : ModelEntity := { task with properties := rules ++ task.properties }
  expect_result "An unavoidable authored Empty value cannot be supplied"
    (validate_model_entity (extra [compile_property_rule slot empty_value_codec]))
    (some "Content.Empty Slot: a required authored Property cannot hold an Empty value")
  let group : PropertyDeclaration := { slot with
    property := ⟨"Group"⟩, cardinality := ⟨0, some 1⟩,
    value := { cardinality := exactly 0 } }
  let nested := { slot with subject := .owned (.property group.ref) }
  expect_result "An authored instance can omit the optional ancestor of an Empty value"
    (validate_entity_instance (extra [compile_property_rule group empty_value_codec,
      compile_property_rule nested empty_value_codec]) (fixture sample))
  let epic := entity_model epic_template.ref
  let narrowed_group := { group with
    subject := .owned (.property ⟨some epic.kind, Atom.content.ref.path⟩), cardinality := exactly 1 }
  expect_result "An inherited Empty slot becomes unavoidable when Epic requires its owner"
    (validate_model_entity { epic with properties := [compile_property_rule group empty_value_codec,
      compile_property_rule narrowed_group empty_value_codec, compile_property_rule nested empty_value_codec] ++ epic.properties })
    (some "Content.Group.Empty Slot: a required authored Property cannot hold an Empty value")
  let derived_group := { group with
    cardinality := exactly 1, authority := "Derived", formula := some {
      input := Empty, evaluate := Empty.elim } }
  expect_result "An authored instance can omit a mandatory Derived ancestor"
    (validate_entity_instance (extra [compile_property_rule derived_group empty_value_codec,
      compile_property_rule nested empty_value_codec]) (fixture sample))
  let optional := { slot with cardinality := ⟨0, some 1⟩ }
  let derived := { slot with authority := "Derived", formula := some {
    input := Empty, evaluate := Empty.elim } }
  for rule in [compile_property_rule optional empty_value_codec, compile_property_rule derived empty_value_codec] do
    expect_result "An authored instance can omit an optional or Derived Empty value"
      (validate_entity_instance (extra [rule]) (fixture sample))
  let valueless := { slot with value := { slot.value with cardinality := exactly 0 } }
  expect_result "A mandatory Empty Property can occur with zero direct values"
    (validate_entity_instance (extra [compile_property_rule valueless empty_value_codec])
      (fixture { sample with content_extra := #[occurrence "Empty Slot"] }))
  IO.println "PASS mandatory Empty values and optional, Derived and valueless controls"

#eval show IO Unit from do
  let default_model := entity_model spec_atom_family.node_ref
  let default_entity ← IO.ofExcept (validate_model_entity default_model)
  unless default_entity.kind == decision_template.ref && default_entity.template.map (·.token) == some "DECISION" do
    throw (IO.userError "An untemplated Specification must compile to Decision")
  let abstract_manifest := entity_model ⟨spec_declaration_parent.source⟩
  expect_result "Declaration group is abstract" (validate_model_entity abstract_manifest)
    (some "Header.Directive.Template:")
  expect_result "Unregistered Specification Template" (validate_model_entity {
    entity_model spec_atom_family.node_ref with template := some ⟨"task", spec_atom_family.node_ref, []⟩
  }) (some "Header.Directive.Template: unknown SPEC Template")
  expect_result "Decision legacy spelling" (validate_entity_instance default_model
    (fixture { template := some "decision" }))
  expect_result "Decision requires a Template" (validate_entity_instance default_model
    (fixture { omit_template := true })) (some "Header.Directive.Template:")
  expect_result "Decision requires a Viewpoint" (validate_entity_instance default_model
    (fixture { omit_viewpoint := true })) (some "Header.Directive.Specification.Viewpoint:")
  expect_result "Decision admits an open nonblank Viewpoint" (validate_entity_instance default_model
    (fixture { viewpoint := some (.str "Project Perspective") }))
  let mut comparisons := 0
  for selected in spec_templates do
    let model := entity_model selected.ref
    let entity ← IO.ofExcept (validate_model_entity model)
    let from_token ← IO.ofExcept (validate_model_entity {
      entity_model spec_atom_family.node_ref with template := some ⟨selected.token, spec_atom_family.node_ref, []⟩
    })
    unless entity.kind == selected.ref && from_token.kind == entity.kind &&
        from_token.template.map (·.token) == entity.template.map (·.token) do
      throw (IO.userError s!"{selected.name}: selector and exact entity compiled differently")
    for provided in spec_templates do
      let expected := if provided.ref == selected.ref then none else some "Header.Directive.Template:"
      let viewpoint := if template_in_branch (some provided.ref) ⟨structure_declaration_parent.source⟩
        then some (Json.str "SWE") else none
      expect_result s!"{selected.name} with {provided.token}"
        (validate_entity_instance model (fixture { template := some provided.token, viewpoint })) expected
      comparisons := comparisons + 1
    let assumed_tier : Int := if selected.ref == axiom_template.ref || selected.ref == solution_template.ref then 0 else 1
    for blank in ["", " \t\n"] do
      expect_result s!"{selected.name} with a blank Viewpoint"
        (validate_entity_instance model (fixture {
          template := some selected.token
          tier := some (some (toJson assumed_tier))
          viewpoint := some (.str blank) }))
        (some "Header.Directive.Specification.Viewpoint:")
    expect_result s!"{selected.name} with missing Template" (validate_entity_instance model
      (fixture { tier := some (some (toJson assumed_tier)), omit_template := true }))
      (some "Header.Directive.Template:")
  expect_result "Declared Template cannot select a sibling" (validate_model_entity {
    entity_model component_declaration_template.ref with
      template := some ⟨declared_package_template.token, spec_atom_family.node_ref, []⟩
  }) (some "Header.Directive.Template:")
  expect_result "The Studio Model refuses the Seed Template selector" (validate_model_entity {
    entity_model spec_atom_family.node_ref with
      template := some ⟨"component_seed_declaration", spec_atom_family.node_ref, []⟩
  }) (some "Header.Directive.Template: unknown SPEC Template")
  expect_result "Two Template occurrences" (validate_entity_instance default_model (fixture {
    omit_template := true, context_extra := #[occurrence "Template" #[.str "DECISION"], occurrence "Template" #[.str "policy"]]
  })) (some "Header.Directive.Template: invalid Property occurrence count")
  IO.println s!"PASS {spec_templates.length} Specification Templates and {comparisons} selector comparisons"

#eval show IO Unit from do
  let ticket := entity_model ticket_atom_family.node_ref
  let issue := entity_model ⟨ticket_issue_parent.source⟩
  let asset := entity_model ⟨ticket_asset_parent.source⟩
  let sample : AtomFixture := { family := .ticket, status := .str "in_queue" }
  expect_result "Issue is a concrete Ticket Template" (validate_model_entity issue)
  expect_result "Issue admits Resolved and its navigation label" (validate_entity_instance issue
    (fixture { sample with
      template := some "issue", status := .str "resolved", navigation_labels := #[occurrence "Label" #[.str "Regression"]] }))
  expect_result "Issue refuses Task Done" (validate_entity_instance issue
    (fixture { sample with template := some "issue", status := .str "done" })) (some "Header.Revision.status:")
  expect_result "Asset is a group" (validate_model_entity asset) (some "Header.Directive.Template:")
  for token in ["unknown", "asset", "DECISION", "workflow"] do
    expect_result s!"Unsupported Ticket Template {token}" (validate_model_entity {
      ticket with template := some ⟨token, ticket.kind, []⟩
    }) (some "Header.Directive.Template: unknown TKT Template")
  let mut comparisons := 0
  for selected in ticket_templates do
    let model := entity_model selected.ref
    let entity ← IO.ofExcept (validate_model_entity model)
    let from_token ← IO.ofExcept (validate_model_entity {
      ticket with template := some ⟨selected.token, ticket.kind, []⟩
    })
    unless entity.kind == selected.ref && entity.template.map (·.token) == some selected.token &&
        from_token.kind == entity.kind && from_token.template.map (·.token) == entity.template.map (·.token) do
      throw (IO.userError s!"{selected.name}: selector and exact entity compiled differently")
    let role := some (atom_role .ticket selected.ref)
    for provided in ticket_templates do
      let expected := if provided.ref == selected.ref then none else some "Header.Directive.Template:"
      expect_result s!"{selected.name} with {provided.token}"
        (validate_entity_instance model (fixture { sample with role, template := some provided.token })) expected
      comparisons := comparisons + 1
    expect_result s!"{selected.name} without a Template"
      (validate_entity_instance model (fixture { sample with role }))
      (if role == some "Task" then none else some "Header.Directive.Template:")
  for (selected, alias) in [(problem_template, "PROBLEM"), (opportunity_template, "Opportunity")] do
    let model := { issue with template := some ⟨alias, issue.kind, []⟩ }
    let entity ← IO.ofExcept (validate_model_entity model)
    unless entity.kind == selected.ref && entity.template.map (·.token) == some selected.token do
      throw (IO.userError s!"Incorrect Ticket alias {alias}")
    expect_result s!"Instance accepts {alias}"
      (validate_entity_instance model (fixture { sample with template := some alias }))
  expect_result "Issue group cannot select Epic" (validate_model_entity {
    issue with template := some ⟨epic_template.token, ticket.kind, []⟩
  }) (some "Header.Directive.Template:")
  expect_result "Epic cannot select Task" (validate_model_entity {
    entity_model epic_template.ref with template := some ⟨task_template.token, ticket.kind, []⟩
  }) (some "Header.Directive.Template:")
  expect_result "Asset group cannot select Task" (validate_model_entity {
    asset with template := some ⟨task_template.token, ticket.kind, []⟩
  }) (some "Header.Directive.Template:")
  IO.println s!"PASS {ticket_templates.length} Ticket Templates and {comparisons} selector comparisons"

#eval show IO Unit from do
  let inherited : AtomTemplate := {
    name := "Example Config", scope := .project_config, parent := project_config_atom_family.node_ref, token := "example_config"
  }
  let catalog := [inherited]
  let parent : ModelRelationFact := ⟨inherited.ref.name, is_narrower_than, inherited.parent.name⟩
  let model := { entity_model project_config_atom_family.node_ref with
    parents := parent :: compiled_atom_parents, model_config_templates := catalog }
  let sample : AtomFixture := { family := .project_config, status := .str "active" }
  let request : EntityTemplate := ⟨inherited.token, model.kind, []⟩
  let selected_model := { model with template := some request }
  let selected ← IO.ofExcept (validate_model_entity selected_model)
  unless selected.kind == inherited.ref do
    throw (IO.userError "Project Config did not resolve its Model's Template")
  expect_result "Project Config inherits the Model Template"
    (validate_entity_instance selected_model (fixture { sample with template := some inherited.token }))
  expect_result "Selected Project Config Template is required on the instance"
    (validate_entity_instance selected_model (fixture sample)) (some "Header.Directive.Template:")
  expect_result "Omission honors a default declared by the Model" (do
    let default_model := { model with model_config_templates := [{ inherited with default := true }] }
    let default_entity ← validate_model_entity default_model
    if default_entity.kind != inherited.ref then throw "Wrong default Project Config subtype"
    validate_entity_instance default_model (fixture sample))
  expect_result "A request cannot supply its own undeclared Project Config Template"
    (validate_model_entity { model with model_config_templates := [], template := some request })
    (some "Header.Directive.Template: unknown PROJECT_CONFIG Template")
  expect_result "Project Config does not inherit a Ticket Template"
    (validate_model_entity { model with model_config_templates := [task_template] })
    (some "Header.Directive.Template:")
  expect_result "A Project Config Template cannot declare Project scope"
    (validate_model_entity { model with model_config_templates := [{ inherited with scope := .project }] })
    (some "Header.Directive.Template:")
  expect_result "A duplicate Model Template is invalid"
    (validate_model_entity { model with model_config_templates := catalog ++ catalog })
    (some "Header.Directive.Template: invalid Model catalog")
  expect_result "A Project Config Template needs its Model parent fact"
    (validate_model_entity { model with parents := compiled_atom_parents })
    (some "Header.Directive.Template:")
  IO.println "PASS Project Config Template inheritance and refusal controls"

#eval show IO Unit from do
  let additions : List AtomTemplate := [
    { name := "Project Review", scope := .project, parent := spec_atom_family.node_ref,
      token := "project_review", sections := ["Decision"] },
    { name := "Project Task", scope := .ticket, parent := task_template.ref,
      token := "project_task", aliases := ["local_task"], sections := ["Task"] },
    { name := "Project Settings", scope := .project_config, parent := project_config_atom_family.node_ref,
      token := "project_settings", sections := ["Settings"] }]
  let parents ← IO.ofExcept
    (validate_project_template_additions compiled_atom_parents compiled_project_config_templates additions)
  let catalog := compiled_project_config_templates ++ additions
  for (family, template) in ([.spec, .ticket, .project_config] : List AtomFamily).zip additions do
    let model := { entity_model template.parent with
      parents, model_config_templates := catalog, template := some ⟨template.token, template.parent, []⟩ }
    let resolved ← IO.ofExcept (validate_model_entity model)
    unless resolved.kind == template.ref && resolved.family == family do
      throw (IO.userError s!"Wrong Atom family or Template identity: {template.token}")
    let body := "## Summary\n\nA Test Atom\n\n## " ++ template.sections.head! ++ "\n\nExample\n"
    unless (Stage2.revision_diagnostics family template.scope template.token none
        Stage2.canonical_revision_validation true false body additions).isEmpty do
      throw (IO.userError s!"Model Template sections were refused: {template.token}")
    unless (Stage2.revision_diagnostics family template.scope template.token none
        Stage2.canonical_revision_validation true false "## Summary\n\nA Test Atom\n" additions).any
          (·.location == template.sections.head!) do
      throw (IO.userError s!"Model Template sections were ignored: {template.token}")
  let some task := additions[1]? | throw (IO.userError "Expected the Project Task Template fixture")
  let task_model := { entity_model task.parent with
    parents, model_config_templates := catalog, template := some ⟨"local_task", task.parent, []⟩ }
  let task_sample : AtomFixture := { family := .ticket, status := .str "done", template := some "local_task" }
  expect_result "Added Task inherits its Role and accepts Done"
    (validate_entity_instance task_model (fixture task_sample))
  expect_result "Added Task still requires its Label"
    (validate_entity_instance task_model (fixture { task_sample with omit_label := true }))
    (some "Header.Directive.Ticket.Label:")
  IO.println "PASS Model Template additions supply family identity, body sections, aliases, and Ticket Role checks"

#eval show IO Unit from do
  let task := entity_model task_template.ref
  let epic := entity_model epic_template.ref
  let issue := entity_model bug_template.ref
  let specification := entity_model spec_atom_family.node_ref
  let subtask := occurrence "Label" #[.str "Subtask"]
  let subepic := occurrence "Label" #[.str "Subepic"]
  let sample : AtomFixture := { family := .ticket, status := .str "in_queue", template := some "task" }
  let epic_sample := { sample with template := some "epic" }
  let refusal := some "Header.Directive.Ticket.Label:"
  for (label, entity, input, expected) in [
    ("Task without Label", task, { sample with omit_label := true }, refusal),
    ("Epic without Label", epic, { epic_sample with omit_label := true }, refusal),
    ("Task with an empty Label", task,
      { sample with navigation_labels := #[occurrence "Label" #[.str ""]] }, refusal),
    ("Epic with a whitespace Label", epic,
      { epic_sample with navigation_labels := #[occurrence "Label" #[.str " \t\n"]] }, refusal),
    ("Issue without a Label", issue, { sample with template := some "bug" }, none),
    ("Task with Subtask", task, { sample with navigation_labels := #[subtask] }, none),
    ("Epic with Subepic", epic, { epic_sample with navigation_labels := #[subepic] }, none),
    ("Task with Subepic", task, { sample with navigation_labels := #[subepic] }, none),
    ("Epic with Subtask", epic, { epic_sample with navigation_labels := #[subtask] }, none),
    ("Issue with Label", issue, { sample with template := some "bug", navigation_labels := #[subtask] }, none),
    ("Specification with Label", specification, { navigation_labels := #[subtask] }, some "Header.Directive:"),
    ("Task with arbitrary Label", task, { sample with navigation_labels := #[occurrence "Label" #[.str "Version"]] }, none),
    ("Task with non-String Label", task, { sample with navigation_labels := #[occurrence "Label" #[toJson (4 : Nat)]] }, refusal),
    ("Task with two Labels", task, { sample with navigation_labels := #[subtask, subtask] }, refusal),
    ("Task with two values", task, { sample with navigation_labels := #[occurrence "Label" #[.str "Subtask", .str "Subtask"]] }, refusal)
  ] do
    expect_result label (validate_entity_instance entity (fixture input)) expected
  IO.println "PASS 15 Ticket navigation label controls"

#guard spec_templates.all (·.scope == .project)
#guard (ticket_templates.map (·.scope)) == List.replicate 11 .ticket
#guard !atom_template_catalog_valid .ticket [task_template]
#guard (manifest_validation_rules_issue
  (declaration_validation_pattern.rules.map fun rule =>
    if rule.kind == ``Project then { rule with scope := .model } else rule)).isSome

#guard atom.authority == "SSOT"
#guard ((order_sibling_properties [Component.name, Component.id]).map
  (List.map (·.property.name))).toOption == some ["ID", "Name"]
#guard !(order_sibling_properties [Component.id, { Component.name with after := none }]).isOk
#guard !(order_sibling_properties
  [Component.id, Component.name, { Component.parent with after := some Component.id.ref }]).isOk
#guard !(order_sibling_properties
  [{ Component.id with after := some Component.name.ref }, Component.name]).isOk
#guard derive_component_endpoint_ids "C1"
  [(⟨.api_endpoint, "EP1"⟩, some "C1"), (⟨.api_endpoint, "EP2"⟩, some "C2"),
   (⟨.component, "C3"⟩, some "C1")] == ["EP1"]
example : component_runtime_role_constraint.holds ("Process", some "Root Runtime") := by
  simp [component_runtime_role_constraint]

example : component_runtime_role_constraint.holds ("Multi-Process", some "Root Runtime") := by
  simp [component_runtime_role_constraint]

example : ¬ component_runtime_role_constraint.holds ("In-Process", some "Root Runtime") := by
  simp [component_runtime_role_constraint]

#guard Atom.Header.Directive.Ticket.priority.cardinality == ⟨0, some 1⟩
#guard Atom.Header.Revision.status.cardinality == exactly 1
#guard (node_declaration_validation.check { atom with authority := "local" }).isSome
#guard (axis_declaration_validation.check {
  authority_axis with axes := { obligatoriness := "sometimes", authority := "SSOT" }
}).isSome
#guard (axis_declaration_validation.check {
  authority_axis with axes := { obligatoriness := "Mandatory", authority := "local" }
}).isSome
#guard (declaration_validation.check { meta_axis with axes := { authority := "SSOT", ontology_level := "local" } }).isSome

#eval show IO Unit from do
  let basis := entity_model task_template.ref
  let version := Atom.Header.Revision.version
  let invalid_authority : PropertyDeclaration := {
    version with authority := "Local"
  }
  let changed := basis.properties.map fun rule =>
    if rule.ref == version.ref then compile_property_rule invalid_authority nat_value_codec else rule
  expect_result "Model rejects invalid Property Authority after compilation"
    (validate_model_entity { basis with properties := changed })
    (some "Header.Revision.version: Property Authority")
  let override_version (rule : ValueRule Nat) : PropertyDeclaration := {
    version with
    subject := .owned (.property ⟨some task_template.ref, ["Header", "Revision"]⟩)
    value := { format := Nat, cardinality := exactly 1, rule := some rule }
  }
  let model_with_override (rule : ValueRule Nat) : ModelEntity :=
    { basis with template := some ⟨task_template.token, task_template.ref,
        [compile_property_rule (override_version rule) nat_value_codec]⟩ }
  let impossible := model_with_override (.predicate (fun n => n = 0) (fun _ => inferInstance))
  expect_result "Model rejects inherited predicates with no common value"
    (validate_model_entity { impossible with value_witnesses := [(version.ref.path, toJson (1 : Nat))] })
    (some "Header.Revision.version: inherited value rules")
  let compatible := model_with_override (.predicate (fun n => n ≥ 3) (fun _ => inferInstance))
  let witnessed : ModelEntity := {
    compatible with value_witnesses := [(version.ref.path, toJson (3 : Nat))]
  }
  let ticket_sample : AtomFixture := { family := .ticket, status := .str "in_work", template := some "task" }
  expect_result "Witness satisfies every inherited predicate"
    (validate_entity_instance witnessed (fixture { ticket_sample with version := toJson (3 : Nat) }))
  expect_result "Inherited predicate still applies to instances"
    (validate_entity_instance witnessed (fixture ticket_sample)) (some "Header.Revision.version:")
  expect_result "Finite inherited rule provides its own witness"
    (validate_model_entity (model_with_override (.closed_list [3])))
  expect_result "Disjoint finite restriction is refused"
    (validate_model_entity (model_with_override (.closed_list [0])))
    (some "Header.Revision.version: inherited value rules")
  let task := basis
  let blocking := occurrence "IS_BLOCKED_BY" #[.str "AN-T-002"]
  let replacement := occurrence "IS_REPLACEMENT_FOR" #[.str "AN-T-003@1"]
  let derived := occurrence "blocks" #[.str "AN-T-002"]
  expect_result "SSOT Relation remains authorable"
    (validate_entity_instance task (fixture { ticket_sample with other_relations := #[blocking] }))
  expect_result "Derived Relation is refused in authored data"
    (validate_entity_instance task (fixture { ticket_sample with other_relations := #[derived] }))
    (some "Header.Relations.blocks: Derived Relation cannot be authored")
  let relations_with (entries : Array Json) :=
    fixture { ticket_sample with other_relations := entries }
  expect_result "A parent Relation suffices without additional Relation keys"
    (validate_entity_instance task (relations_with #[]))
  expect_result "Relation Property Pattern admits multiple distinct Properties"
    (validate_entity_instance task (relations_with #[blocking, replacement]))
  expect_result "One Property name cannot occur twice in the same Pattern"
    (validate_entity_instance task (relations_with #[blocking, blocking]))
    (some "Header.Relations.IS_BLOCKED_BY: invalid Property occurrence count")
  let relations_fixture (name : String) (values : Array Json) (nested : Array Json := #[]) :=
    relations_with #[occurrence name values nested]
  let source_id := "AN-T-4215"
  let local_refs (name : String) (values : List String) := fixture {
    ticket_sample with
    id := some #[.str source_id], version := toJson (2 : Nat)
    other_relations := #[occurrence name (values.map Json.str).toArray] }
  expect_result "An acyclic Relation rejects its own stable source ID anywhere among targets"
    (validate_entity_instance task (local_refs "IS_BLOCKED_BY" ["AN-T-4216", source_id]))
    (some "Header.Relations.IS_BLOCKED_BY: acyclic Relation names its own source")
  expect_result "The local cycle check admits a different stable target ID"
    (validate_entity_instance task (local_refs "IS_BLOCKED_BY" ["AN-T-4216"]))
  expect_result "An exact replacement may name another revision of the source Atom"
    (validate_entity_instance task (local_refs "IS_REPLACEMENT_FOR" ["AN-T-4215@1", "AN-T-4215@3-draft"]))
  expect_result "Replacement requires the exact predecessor revision"
    (validate_entity_instance task (relations_fixture "IS_REPLACEMENT_FOR" #[.str "AN-T-003"]))
    (some "Header.Relations.IS_REPLACEMENT_FOR:")
  expect_result "An exact Draft can be a predecessor"
    (validate_entity_instance task (relations_fixture "IS_REPLACEMENT_FOR" #[.str "AN-T-003@1-draft"]))
  expect_result "Unknown Relation name is rejected"
    (validate_entity_instance task (relations_fixture "UNDECLARED" #[.str "AN-T-002"]))
    (some "Header.Relations.UNDECLARED: unknown Property")
  expect_result "Reference rejects a nested Property"
    (validate_entity_instance task (relations_fixture "IS_BLOCKED_BY" #[.str "AN-T-002"]
      #[occurrence "Note" #[.str "Text"]]))
    (some "Header.Relations.IS_BLOCKED_BY.Note: unknown Property")
  for invalid in [toJson (2 : Nat), Json.mkObj [("id", .str "AN-T-002")],
      .str "plain text", .str "AN-T-002@1", .str "AN-T-2", .str "bad?-T-001",
      .str "AN-S-100", .str "AN-PC-100", .str "AN-X-100"] do
    expect_result "Blocking Relation requires a base Atom ID reference"
      (validate_entity_instance task (relations_fixture "IS_BLOCKED_BY" #[invalid]))
      (some "Header.Relations.IS_BLOCKED_BY:")
  expect_result "Blocking Relation permits multiple references"
    (validate_entity_instance task (relations_fixture "IS_BLOCKED_BY" #[.str "AN-T-002", .str "AN-T-003"]))
  expect_result "Blocking Relation permits the Issue and Asset Roles within Ticket"
    (validate_entity_instance task (relations_fixture "IS_BLOCKED_BY" #[.str "AN-I-002", .str "AN-A-003"]))
  expect_result "An exact revision requires a canonical Atom ID"
    (validate_entity_instance task (relations_fixture "IS_REPLACEMENT_FOR" #[.str "bad?-T-001@1"]))
    (some "Header.Relations.IS_REPLACEMENT_FOR:")
  expect_result "An exact revision of a Project Config has the canonical Role code"
    (validate_entity_instance task (relations_fixture "IS_REPLACEMENT_FOR" #[.str "AN-PC-100@1"]))
  expect_result "Work Report Relation is unavailable to a Task source"
    (validate_entity_instance task (relations_fixture "IS_WORK_REPORT_FOR" #[.str "AN-T-002"]))
    (some "Header.Relations.IS_WORK_REPORT_FOR: unknown Property")
  let report := entity_model work_report_template.ref
  let report_fixture (values : Array Json) := fixture {
    ticket_sample with
    template := some "work_report"
    other_relations := #[occurrence "IS_WORK_REPORT_FOR" values]
  }
  expect_result "Another Relation gets a reference field from the catalog"
    (validate_entity_instance report (report_fixture #[.str "AN-T-002"]))
  expect_result "Work Report target count comes from the catalog"
    (validate_entity_instance report (report_fixture #[.str "AN-T-002", .str "AN-T-003"]))
    (some "Header.Relations.IS_WORK_REPORT_FOR: invalid value count")
  expect_result "Work Reports target Tasks and reject Issues"
    (validate_entity_instance report (report_fixture #[.str "AN-I-002"]))
    (some "Header.Relations.IS_WORK_REPORT_FOR:")
  let relation_property : PropertyDeclaration := {
    property := ⟨"IS_BLOCKED_BY"⟩
    authority := "SSOT"
    subject := .owned (.property Atom.Header.relations.ref)
    cardinality := ⟨0, some 1⟩
    value := { format := String, cardinality := exactly 1 }
  }
  let duplicate := compile_property_rule relation_property string_value_codec
  expect_result "A Model cannot redeclare a catalog Relation as a Property"
    (validate_model_entity { task with properties := duplicate :: task.properties })
    (some "Header.Relations keys must come from the Relation catalog")
  let config := entity_model project_config_atom_family.node_ref
  for role in additional_project_config_roles do
    let code := role_midfix role
    let id := s!"AN-{code}-101"
    let sample : AtomFixture := { family := .project_config, status := .str "active", role := some role }
    expect_result "Project Config accepts a Role declared by the effective Model"
      (validate_entity_instance config (fixture sample))
    expect_result "Project Config rejects an ID with the default Role's midfix for a different Role"
      (validate_entity_instance config (fixture { sample with id := some #[.str "AN-PC-101"] }))
      (some s!"Header.Identity.ID: expected Role abbreviation {code}")
    expect_result "A Task cannot use a Role declared for Project Config"
      (validate_entity_instance task (fixture { ticket_sample with role := some role, id := some #[.str id] }))
      (some "Header.Identity.Role: does not match the compiled entity")
    expect_result "Replacement accepts a revision reference with the extra Project Config midfix"
      (validate_entity_instance task (relations_fixture "IS_REPLACEMENT_FOR" #[.str s!"{id}@1"]))
    expect_result "A Ticket-only Relation rejects the extra Project Config midfix"
      (validate_entity_instance task (relations_fixture "IS_BLOCKED_BY" #[.str id]))
      (some "Header.Relations.IS_BLOCKED_BY:")
  let component := entity_model component_declaration_template.ref
  let component_sample : AtomFixture := { template := some component_declaration_template.token, viewpoint := some (.str "SWE") }
  expect_result "Component Declaration accepts Component container"
    (validate_entity_instance component (fixture component_sample))
  let parent_sample (parents : Array Json) := fixture {
    ticket_sample with id := some #[.str source_id], parent_relations := parents }
  let parent_result (parents : Array Json) := validate_entity_instance task (parent_sample parents)
  let atom := atom_parent_occurrence "AN-T-4320"
  let comp := component_container "C1"
  expect_result "A Task can belong directly to a Component" (parent_result #[comp])
  for parent in ["AN-T-4320", "AN-T-4320@1", "AN-T-4320@3-draft"] do
    expect_result "A Task can nest under another Atom" (parent_result #[atom_parent_occurrence parent])
  expect_result "A Task can name both a Component container and a different Atom parent"
    (parent_result #[comp, atom])
  let subtype : NodeRef := ⟨task_template.ref.name ++ "//Reviewed Task"⟩
  let subtype_model := { task with
    kind := subtype, parents := ⟨subtype.name, is_narrower_than, task_template.ref.name⟩ :: task.parents }
  let resolved (source : ModelEntity) (component_kind atom_kind : Option NodeRef) :=
    validate_entity_instance source (parent_sample #[comp, atom]) (some fun relation reference =>
      if relation.name == is_contained_by.name && reference == "C1" then component_kind
      else if relation.name == is_child_of.name && reference == "AN-T-4320" then atom_kind
      else none)
  let component_type := some Anechoic.Model.component.ref
  let task_type := some task_template.ref
  for (name, component_kind, atom_kind, expected) in [
    ("A Task subtype may have a Task parent and a Component container", component_type, task_type, none),
    ("Component containment cannot target a Task", task_type, task_type,
      some "Header.Relations.IS_CONTAINED_BY: refused endpoint types"),
    ("An Atom parent cannot resolve to a Component", component_type, component_type,
      some "Header.Relations.IS_CHILD_OF: refused endpoint types"),
    ("The Component target is unavailable", none, task_type,
      some "Header.Relations.IS_CONTAINED_BY: unresolved target"),
    ("The Atom target is unavailable", component_type, none,
      some "Header.Relations.IS_CHILD_OF: unresolved target")
  ] do
    expect_result name (resolved subtype_model component_kind atom_kind) expected
  expect_result "A broader Task classifier cannot use its narrower classifier as a parent"
    (resolved task component_type (some epic_template.ref))
    (some "Header.Relations.IS_CHILD_OF: refused endpoint types")
  let answer := fixture {
    template := some solution_template.token
    other_relations := #[occurrence "ANSWERS" #[.str "AN-S-101"]] }
  let solution := entity_model solution_template.ref
  let resolved_answer (target : Option NodeRef) :=
    validate_entity_instance solution answer (resolve_relation_kind := some fun relation reference =>
      if relation.name == is_contained_by.name && reference == "C1" then component_type
      else if relation.name == "ANSWERS" && reference == "AN-S-101" then target
      else none)
  expect_result "Answers admits a resolved Component Declaration"
    (resolved_answer (some component_declaration_template.ref))
  expect_result "Answers refuses a resolved Decision with the same Atom Role"
    (resolved_answer (some decision_template.ref))
    (some "Header.Relations.ANSWERS: refused endpoint types")
  expect_result "A supplied resolver must resolve a declared Relation target"
    (resolved_answer none) (some "Header.Relations.ANSWERS: unresolved target")
  expect_result "Additional Relation keys do not count toward the parent bound"
    (validate_entity_instance task (fixture {
      ticket_sample with parent_relations := #[atom, comp], other_relations := #[blocking, replacement] }))
  expect_result "A Component ID may have the same spelling as the source Atom ID"
    (parent_result #[component_container source_id])
  expect_result "An unrelated Relation cannot replace both parent Relations"
    (validate_entity_instance task (fixture { ticket_sample with parent_relations := #[], other_relations := #[blocking] }))
    (some "Header.Relations: expected one or two parent Relations")
  expect_result "An empty Relations group has no parent" (parent_result #[])
    (some "Header.Relations: expected one or two parent Relations")
  for (name, target) in [(is_child_of.name, "AN-T-4320"), (is_contained_by.name, "C1")] do
    let row := occurrence name #[.str target]
    expect_result "A named parent Relation cannot occur twice" (parent_result #[row, row])
      (some s!"Header.Relations.{name}: invalid Property occurrence count")
    for values in [#[], #[.str target, .str target]] do
      expect_result "A present parent Relation requires exactly one target"
        (parent_result #[occurrence name values]) (some s!"Header.Relations.{name}: invalid value count")
    expect_result "A parent target must be a String"
      (parent_result #[occurrence name #[toJson (2 : Nat)]]) (some s!"Header.Relations.{name}:")
  expect_result "A Component-style target is not an Atom reference"
    (parent_result #[atom_parent_occurrence "C1"]) (some "Header.Relations.IS_CHILD_OF:")
  for target in ["", " C1"] do
    expect_result "A Component target requires a nonblank trimmed identifier"
      (parent_result #[component_container target]) (some "Header.Relations.IS_CONTAINED_BY:")
  for target in [source_id, source_id ++ "@1"] do
    expect_result "A Task cannot be its own Atom parent"
      (parent_result #[atom_parent_occurrence target]) (some "Header.Relations.IS_CHILD_OF:")
  expect_result "An Atom cannot author the Derived hierarchy direction"
    (parent_result #[comp, occurrence is_parent_of.name #[.str "AN-T-4320"]])
    (some "Header.Relations.is_parent_of: Derived Relation cannot be authored")
  expect_result "An Atom cannot author Component-to-Atom containment"
    (parent_result #[comp, occurrence contains.name #[.str "AN-T-4320"]])
    (some "Header.Relations.contains:")
  expect_result "The retired direct Header.Container is an unknown Property"
    (validate_entity_instance task (fixture { ticket_sample with
      header_extra := #[occurrence "Container" #[.arr #[.str "component", .str "C1"]]] }))
    (some "Header.Container: unknown Property")
  expect_result "Component Declaration requires Component containment when it names an Atom parent"
    (validate_entity_instance component (fixture { component_sample with parent_relations := #[atom] }))
    (some "Header.Relations: Template requires a Component container")
  expect_result "Component Declaration can name an Atom parent alongside its Component container"
    (validate_entity_instance component (fixture { component_sample with parent_relations := #[comp, atom] }))
  let endpoint := entity_model declared_package_template.ref
  let endpoint_sample : AtomFixture := { template := some declared_package_template.token, viewpoint := some (.str "SWE") }
  expect_result "Declared Package Declaration accepts its Component container"
    (validate_entity_instance endpoint (fixture endpoint_sample))
  expect_result "Declared Package Declaration requires a Component container"
    (validate_entity_instance endpoint (fixture { endpoint_sample with parent_relations := #[atom] }))
    (some "Header.Relations: Template requires a Component container")
  let decision := entity_model decision_template.ref
  expect_result "Component Declaration container rule stays scoped"
    (validate_entity_instance decision (fixture { parent_relations := #[atom] }))
  IO.println "PASS Authority, inherited values, Relation references, and Container controls"

private def fixture_value (input : Json) : List String → Except String Json
  | [] => .error "Fixture requires a Property path"
  | label :: rest => do
    let rows ← input.getArr?
    let some row := rows.find? (fun item => (item.getArr?.toOption.getD #[])[0]? == some (.str label))
      | throw s!"Missing fixture Property {label}"
    match row with
    | .arr #[_, .arr #[value], _] => if rest.isEmpty then return value else throw "Expected fixture owner"
    | .arr #[_, _, nested] => fixture_value nested rest
    | _ => throw "Malformed fixture occurrence"

private def ticket_revision_input (input : Json) : Except String (String × Nat) := do
  let status ← (← fixture_value input Atom.Header.Revision.status.ref.path).getStr?
  let version ← (← fixture_value input Atom.Header.Revision.version.ref.path).getNat?
  return (status, version)

private def ticket_revision_bound (scope : NodeRef) (name : String) (minimum maximum : Nat) :
    EntityInstanceRule :=
  let rule : InstanceConstraint (String × Nat) := {
    name
    properties := [Atom.Header.Revision.status, Atom.Header.Revision.version]
    holds := fun (status, version) => status = "in_work" ∧ minimum ≤ version ∧ version ≤ maximum
  }
  compile_instance_rule scope rule ticket_revision_input
    (fun value => inferInstanceAs (Decidable (value.1 = "in_work" ∧ minimum ≤ value.2 ∧ value.2 ≤ maximum)))

#eval show IO Unit from do
  let basis := entity_model task_template.ref
  let sample : AtomFixture := { family := .ticket, status := .str "in_work", template := some "task" }
  let witness := fixture { sample with version := toJson (2 : Nat) }
  let upstream := ticket_revision_bound ticket_atom_family.node_ref "Upstream Version bound" 2 10
  let local_rule := ticket_revision_bound task_template.ref "Task Version bound" 1 3
  let sibling := ticket_revision_bound bug_template.ref "Issue-only bound" 20 20
  let model := { basis with instance_rules := [upstream, local_rule, sibling], instance_witness := some witness }
  expect_result "Upstream and local Instance Constraints compile together" (validate_model_entity model)
  expect_result "All applicable Instance Constraints hold" (validate_entity_instance model witness)
  expect_result "Upstream Instance Constraint applies to Task"
    (validate_entity_instance model (fixture sample))
    (some (ticket_atom_family.node_ref.name ++ ": Upstream Version bound"))
  expect_result "Local Instance Constraint applies to Task"
    (validate_entity_instance model (fixture { sample with version := toJson (4 : Nat) }))
    (some (task_template.ref.name ++ ": Task Version bound"))
  let disjoint := ticket_revision_bound task_template.ref "Disjoint Task Version bound" 1 1
  expect_result "Instance validation compiles the Model before reading the instance"
    (validate_entity_instance { model with instance_rules := [upstream, disjoint] } .null)
    (some "Invalid Model instance witness")
  let foreign := {
    upstream with properties := [Atom.Header.Revision.status.ref, ⟨some task_template.ref, ["Content", "Only Task"]⟩]
  }
  expect_result "An upstream Instance Constraint cannot depend on a downstream Property"
    (validate_model_entity { model with instance_rules := [foreign] })
    (some "Upstream Version bound: no Property in its Model scope")
  let downstream_owner : PropertyDeclaration := {
    property := ⟨"Task Section"⟩
    authority := "SSOT"
    subject := .owned (.property ⟨some task_template.ref, ["Content"]⟩)
    cardinality := ⟨0, some 1⟩
    value := { cardinality := exactly 0 }
  }
  let upstream_nested : PropertyDeclaration := {
    property := ⟨"Upstream Field"⟩
    authority := "SSOT"
    subject := .owned (.property ⟨some ticket_atom_family.node_ref, ["Content", "Task Section"]⟩)
    cardinality := exactly 1
    value := { format := String, cardinality := exactly 1 }
  }
  expect_result "An upstream Property cannot depend on a downstream owner"
    (validate_model_entity { basis with properties := basis.properties ++ [
      compile_property_rule downstream_owner empty_value_codec, compile_property_rule upstream_nested string_value_codec
    ] }) (some "Content.Task Section.Upstream Field: unknown Property owner")
  let moved_task := basis.parents.map fun fact =>
    if fact.source == task_template.ref.name then { fact with target := ticket_issue_parent.source } else fact
  expect_result "A Template keeps its declared Model parent"
    (validate_model_entity { basis with parents := moved_task })
    (some "Header.Directive.Template: task does not have its declared Model parent")
  let nested_family := basis.parents.map fun fact =>
    if fact.source == ticket_atom_family.node_ref.name then { fact with target := spec_atom_family.node_ref.name } else fact
  expect_result "An Atom cannot inherit two Atom families"
    (validate_model_entity { basis with parents := nested_family })
    (some (task_template.ref.name ++ ": expected exactly one Atom family"))
  IO.println "PASS nine full Model compilation and upstream Instance Constraint controls"

#eval show IO Unit from do
  let component := entity_model component_declaration_template.ref
  let project := entity_model project_declaration_template.ref
  let manifest : AtomFixture := { template := some "project_declaration", viewpoint := some (.str "SWE") }
  expect_result "Project Declaration inherits its Component requirements" (validate_entity_instance project (fixture manifest))
  expect_result "Project Declaration refuses an Atom container" (validate_entity_instance project
    (fixture { manifest with parent_relations := #[atom_parent_occurrence "AN-S-001"] })) (some "Header.Relations:")
  expect_result "Root Project Declaration admits Tier minus one" (validate_entity_instance project
    (fixture { manifest with tier := some (some (toJson (-1 : Int))) }))
  expect_result "Component Declaration refuses the root's Tier" (validate_entity_instance component
    (fixture { manifest with template := some "component_declaration", tier := some (some (toJson (-1 : Int))) }))
    (some "Header.Directive.Specification.Tier:")
  expect_result "Project Declaration refuses an unrelated Tier" (validate_entity_instance project
    (fixture { manifest with tier := some (some (toJson (99 : Int))) })) (some "Header.Directive.Specification.Tier:")
  expect_result "Structure Declaration requires its Viewpoint" (validate_entity_instance project
    (fixture { manifest with omit_viewpoint := true })) (some "Header.Directive.Specification.Viewpoint:")
  expect_result "Structure Declaration refuses the ONT branch" (validate_entity_instance project
    (fixture { manifest with viewpoint := some (.str "ONT") })) (some "Header.Directive.Specification.Viewpoint:")
  expect_result "Structure Declaration admits a SWE descendant" (validate_entity_instance project
    (fixture { manifest with viewpoint := some (.str "SWE//QA") }))
  expect_result "Component Declaration rejects a Tier other than one"
    (validate_entity_instance component (fixture { template := some "component_declaration", tier := some (some (toJson (0 : Int))) }))
    (some "Header.Directive.Specification.Tier:")
  let solution := entity_model solution_template.ref
  expect_result "Solution rejects a Tier other than zero"
    (validate_entity_instance solution (fixture { template := some "solution", tier := some (some (toJson (1 : Int))) }))
    (some "Header.Directive.Specification.Tier:")
  let decision := entity_model decision_template.ref
  expect_result "Specification Tier supports signed integer values"
    (validate_entity_instance decision (fixture { tier := some (some (toJson (-1 : Int))) }))
  expect_result "Viewpoint has a String format"
    (validate_entity_instance decision (fixture { viewpoint := some (toJson (2 : Nat)) }))
    (some "Header.Directive.Specification.Viewpoint:")
  let ticket := entity_model task_template.ref
  expect_result "Tier is scoped to Specification"
    (validate_entity_instance ticket (fixture {
      family := .ticket, status := .str "in_work", template := some "task", tier := some (some (toJson (1 : Int)))
    })) (some "Header.Directive:")
  let workflow := entity_model workflow_template.ref
  let config : AtomFixture := { family := .project_config, status := .str "active", template := some "workflow" }
  expect_result "Workflow resolves from the compiled Project Model" (validate_entity_instance workflow (fixture config))
  expect_result "Workflow is unavailable without the Project Model declaration"
    (validate_entity_instance { workflow with model_config_templates := [] } (fixture config))
    (some "Header.Directive.Template:")
  IO.println "PASS Tier, inherited Component rules, SWE Viewpoint, and Workflow controls"

#eval show IO Unit from do
  let ticket := entity_model task_template.ref
  let sample : AtomFixture := { family := .ticket, status := .str "in_work", template := some "task" }
  let component := occurrence "Component" #[.str "C21"]
  let endpoint := occurrence "Endpoint" #[.str "EP123"]
  for fields in [#[component], #[endpoint], #[component, endpoint]] do
    expect_result "Ticket Target admits a Component, Endpoint, or both"
      (validate_entity_instance ticket (fixture { sample with ticket_fields := #[occurrence "Target" #[] fields] }))
  expect_result "Ticket Target admits an integer Priority"
    (validate_entity_instance ticket (fixture { sample with ticket_fields := #[occurrence "Priority" #[toJson (2 : Int)]] }))
  expect_result "Ticket Priority refuses a String"
    (validate_entity_instance ticket (fixture { sample with ticket_fields := #[occurrence "Priority" #[.str "high"]] }))
    (some "Header.Directive.Ticket.Priority:")
  expect_result "Ticket Target requires at least one ID"
    (validate_entity_instance ticket (fixture { sample with ticket_fields := #[occurrence "Target"] }))
    (some "Header.Directive.Ticket.Target:")
  expect_result "Ticket Target refuses an Endpoint ID in Component"
    (validate_entity_instance ticket (fixture { sample with
      ticket_fields := #[occurrence "Target" #[] #[occurrence "Component" #[.str "EP123"]]]
    })) (some "Header.Directive.Ticket.Target.Component:")
  expect_result "Ticket Target refuses a Component ID in Endpoint"
    (validate_entity_instance ticket (fixture { sample with
      ticket_fields := #[occurrence "Target" #[] #[occurrence "Endpoint" #[.str "C21"]]]
    })) (some "Header.Directive.Ticket.Target.Endpoint:")
  expect_result "Ticket refuses the obsolete Scope Property"
    (validate_entity_instance ticket (fixture { sample with context_extra := #[occurrence "Scope" #[.str "C21"]] }))
    (some "Header.Directive.Scope:")
  let spec := entity_model decision_template.ref
  expect_result "Specification refuses Ticket context"
    (validate_entity_instance spec (fixture { ticket_fields := #[occurrence "Target" #[] #[component]] }))
    (some "Header.Directive:")
  let asset := entity_model work_report_template.ref
  let report := { sample with template := some "work_report", context_extra := #[occurrence "Asset"] }
  expect_result "Work Report admits Asset context" (validate_entity_instance asset (fixture report))
  expect_result "Work Report refuses Ticket context"
    (validate_entity_instance asset (fixture { report with ticket_fields := #[occurrence "Priority" #[toJson (2 : Int)]] }))
    (some "Header.Directive:")
  expect_result "Task refuses Asset context"
    (validate_entity_instance ticket (fixture { sample with context_extra := #[occurrence "Asset"] }))
    (some "Header.Directive:")
  expect_result "Project Config admits its own Viewpoint"
    (validate_entity_instance (entity_model workflow_template.ref)
      (fixture { family := .project_config, status := .str "active", template := some "workflow",
                 viewpoint := some (.str "ONT/OCCU") }))
  expect_result "Header Ref ID cannot be authored"
    (validate_entity_instance spec (fixture {
      header_extra := #[occurrence "Derived" #[] #[occurrence "Ref ID" #[.str "AN-S-1@1"]]]
    })) (some "Header.Derived: unknown Property")
  expect_result "Revision Ref ID is computed"
    (validate_entity_instance spec (fixture { revision_extra := #[occurrence "Ref ID" #[.str "AN-S-100@1"]] }))
    (some "Header.Revision.Ref ID: Derived Property cannot be authored")
  for (field, value) in [("Name", "example.md"), ("Path", "project/example.md")] do
    expect_result s!"Computed Carrier File {field} cannot be authored"
      (validate_entity_instance spec (fixture {
        header_extra := #[occurrence "Carrier" #[] #[occurrence "File" #[] #[occurrence field #[.str value]]]]
      })) (some s!"Header.Carrier.File.{field}: Derived Property cannot be authored")
  let .arr fields := fixture {} | throw (IO.userError "Expected Atom fixture fields")
  expect_result "Derived Carrier cannot be authored"
    (validate_entity_instance spec (fixture {
      header_extra := #[occurrence "Derived" #[] #[occurrence "Carrier"]]
    })) (some "Header.Derived: unknown Property")
  expect_result "Derived is no longer an Atom root"
    (validate_entity_instance spec (.arr (fields.push (occurrence "Derived"))))
    (some "Derived: unknown Property")
  IO.println "PASS Atom role contexts, Ticket Target and Priority, and Derived property refusal controls"

#eval show IO Unit from do
  let session_fields := compiled_atom_properties.filter (·.ref.node == some session_context.ref)
  unless session_fields.length == 6 &&
      session_fields.all (fun field => field.occurrences == ⟨0, some 1⟩ && field.values == exactly 1) do
    throw (IO.userError "Session Context must have six optional single-value Properties")
  let event_fields := compiled_atom_properties.filter (·.ref.node == some event_record.ref)
  unless event_fields.length == 3 &&
      event_fields.all (fun field => field.occurrences == exactly 1 && field.values == exactly 1) do
    throw (IO.userError "Event Record must have three required single-value Properties")
  for (fields, name) in [(session_fields, "Created At"), (session_fields, "Last Updated"),
      (event_fields, "Happened At"), (event_fields, "Inserted At")] do
    let some field := fields.find? (·.ref.path == [name])
      | throw (IO.userError s!"Missing {name} timestamp")
    expect_result name (field.accepts .spec (.str "2026-12-09T12:00:00Z"))
    expect_result name (field.accepts .spec (.str "yesterday")) (some "Value violates")
  IO.println "PASS optional Session Context and Event Record timestamp controls"

#guard decide (classify_package ["src"] 1 = programmatic_package.ref)
#guard decide (classify_package ["docs"] 0 = asset_package.ref)
#guard decide (classify_package ["core__tests", "fixtures"] 0 = tests_package.ref)
#guard decide (classify_package ["tools__agentic", "prompts"] 0 = agentic_package.ref)
#guard decide (classify_package ["tools__agentic", "scripts"] 2 = agentic_package.ref)
#guard decide (classify_package ["core__tests", "tools__agentic"] 2 = tests_package.ref)
#guard decide (classify_package ["core__tests_old"] 1 = programmatic_package.ref)

#guard decide (source_code_file.ref ≠ compiled_binary_file.ref)
#guard is_binary_package "app__tests" [("app__tests", compiled_binary_file.ref)]
#guard !(is_binary_package "app" [("app", source_code_file.ref), ("app", executable_file.ref)])
#guard !(is_binary_package "app" [("app/bin", compiled_binary_file.ref)])
#guard is_binary_package "app" [("app/bin", compiled_binary_file.ref), ("app", compiled_binary_file.ref)]
#guard !(is_binary_package "app" [])
#guard decide (classify_module ["src"] 1 source_code_file.ref = programmatic_module.ref)
#guard decide (classify_module ["bin"] 1 compiled_binary_file.ref = programmatic_module.ref)
#guard decide (classify_module ["docs"] 0 ⟨file_parent.source⟩ = asset.ref)
#guard decide (classify_module ["core__tests"] 1 compiled_binary_file.ref = tests_module.ref)
#guard decide (classify_module ["core__tests"] 1 source_code_file.ref = tests_module.ref)
#guard decide (classify_module ["core__tests"] 0 ⟨file_parent.source⟩ = asset.ref)
#guard decide (classify_module ["tools__agentic"] 1 source_code_file.ref = agentic_module.ref)
#guard decide (classify_module ["tools__agentic"] 1 ⟨file_parent.source⟩ = asset.ref)
#guard decide (classify_module ["tools__agentic", "prompts"] 0 ⟨file_parent.source⟩ = agentic_module.ref)
#guard decide (classify_module ["core__tests", "tools__agentic"] 0 ⟨file_parent.source⟩ = asset.ref)

#guard compiled_binary_file_suffixes.rules.length == 20
#guard decide ((source_code_file_suffixes.rules.map Prod.fst ++
  compiled_binary_file_suffixes.rules ++ asset_file_suffixes.rules.map Prod.fst).Nodup)
#guard decide (source_code_file_type_hint ".py" = some python_source_file.ref)
#guard decide (source_code_file_type_hint ".ts" = some typescript_source_file.ref)
#guard decide (source_code_file_type_hint ".js" = some javascript_source_file.ref)
#guard decide (source_code_file_type_hint ".rs" = some rust_source_file.ref)
#guard decide (classify_module ["src"] 1 rust_source_file.ref = programmatic_module.ref)
#guard decide (classify_module ["core__tests"] 1 typescript_source_file.ref = tests_module.ref)
#guard !(is_binary_package "app" [("app", rust_source_file.ref), ("app", png_file.ref)])
#guard has_compiled_binary_file_suffix_hint ".WASM"
#guard !(has_compiled_binary_file_suffix_hint ".png")
#guard decide (asset_file_type_hint ".md" = some markdown.ref)
#guard decide (asset_file_type_hint ".jsonl" = some ndjson_file.ref)
#guard decide (asset_file_type_hint ".json" = some json_file.ref)
#guard decide (asset_file_type_hint ".unrecognized" = none)

#eval show IO Unit from do
  let commit_fields := compiled_atom_properties.filter (·.ref.node == some git_commit.ref)
  let some object_id := commit_fields.find? (·.ref.path == ["Object ID"])
    | throw (IO.userError "Git Commit has no Object ID")
  expect_result "Git accepts a full SHA-1 ID"
    (object_id.accepts .spec (.str (String.ofList (List.replicate 40 'a'))))
  expect_result "Git accepts a full SHA-256 ID"
    (object_id.accepts .spec (.str (String.ofList (List.replicate 64 'a'))))
  expect_result "Git rejects an abbreviated object ID"
    (object_id.accepts .spec (.str "caf81ebab0")) (some "Value violates")
  expect_result "Git rejects a non-hexadecimal object ID"
    (object_id.accepts .spec (.str (String.ofList (List.replicate 40 'g')))) (some "Value violates")
  let some parents := commit_fields.find? (·.ref.path == ["Parent IDs"])
    | throw (IO.userError "Git Commit has no Parent IDs")
  unless cardinality_allows parents.values 0 && cardinality_allows parents.values 2 do
    throw (IO.userError "Parent IDs must support root and merge commits")
  let pulls := compiled_atom_properties.filter (·.ref.node == some github_pull_request.ref)
  let some draft := pulls.find? (·.ref.path == ["Draft"])
    | throw (IO.userError "GitHub Pull Request has no Draft flag")
  expect_result "GitHub Draft accepts a Boolean" (draft.accepts .spec (.bool true))
  unless (draft.accepts .spec (.str "true")).isOk == false do
    throw (IO.userError "GitHub Draft must reject strings")
  let some number := pulls.find? (·.ref.path == ["Number"])
    | throw (IO.userError "GitHub Pull Request has no Number")
  expect_result "GitHub accepts a positive pull request number" (number.accepts .spec (toJson (1 : Nat)))
  expect_result "GitHub rejects a zero pull request number"
    (number.accepts .spec (toJson (0 : Nat))) (some "Value violates")
  IO.println "PASS Git object IDs, root and merge parents, and GitHub number and Boolean controls"

private def resolved_lifecycle_moves (lifecycle : LifecycleDeclaration) : List LifecycleTransition :=
  let statuses := (atom_status_groups_for_role lifecycle.atom_role).map Prod.fst
  statuses.flatMap fun source => statuses.filterMap (find_lifecycle_transition lifecycle source)

private def existing_revisions (family : AtomFamily) : List AtomRevision :=
  [⟨"AN-1", 1, family, "archived"⟩, ⟨"AN-1", 2, family, "draft"⟩,
   ⟨"AN-1", 3, family, "ready"⟩, ⟨"AN-1", 4, family, "active"⟩,
   ⟨"AN-1", 5, family, "done"⟩, ⟨"AN-1", 6, family, "canceled"⟩,
   ⟨"AN-2", 1, family, "in_work"⟩, ⟨"AN-2", 2, family, "draft"⟩]

#guard atom_revision_lifecycles.length == 5
#guard atom_revision_lifecycles.all fun lifecycle =>
  lifecycle.initial_group == .editing && lifecycle.artifact == atom_revision.ref &&
    (lifecycle_declaration_validation.check lifecycle).isNone
#guard (lifecycle_declaration_validation.check { specification_atom_revision_lifecycle with
  atom_role := "Unknown" }).isSome
#guard (find_atom_revision_lifecycle "Unknown").isNone
#guard project_config_revision_lifecycle.atom_role == default_project_config_role &&
  project_config_revision_lifecycle.initial_group == specification_atom_revision_lifecycle.initial_group &&
  project_config_revision_lifecycle.transitions == specification_atom_revision_lifecycle.transitions
#guard [task_atom_revision_lifecycle, issue_atom_revision_lifecycle, asset_atom_revision_lifecycle].all
  fun lifecycle => (find_lifecycle_transition lifecycle "done" "resolved").isNone &&
    (find_lifecycle_transition lifecycle "resolved" "done").isNone
#guard (lifecycle_declaration_validation.check
  { specification_atom_revision_lifecycle with artifact := atom.ref }).isSome
#guard (lifecycle_declaration_validation.check
  { specification_atom_revision_lifecycle with initial_group := .current }).isSome
#guard (find_lifecycle_transition project_config_revision_lifecycle "active" "ready").isNone &&
  (find_lifecycle_transition project_config_revision_lifecycle "archived" "draft").isNone
#guard (lifecycle_declaration_validation.check { specification_atom_revision_lifecycle with
  transitions := ⟨.current, .ready_for_activation, false⟩ :: specification_atom_revision_lifecycle.transitions }).isSome
#guard (find_lifecycle_transition specification_atom_revision_lifecycle "archived" "draft").isNone
#guard (find_lifecycle_transition specification_atom_revision_lifecycle "active" "ready").isNone
#guard (find_lifecycle_transition specification_atom_revision_lifecycle "draft" "archived").isSome
#guard (find_lifecycle_transition specification_atom_revision_lifecycle "ready" "archived").isSome
#guard (find_lifecycle_transition specification_atom_revision_lifecycle "active" "archived").isSome
#guard atom_revision_ref_id ⟨"AN-S-100", 3, .spec, "draft"⟩ == "AN-S-100@3-draft"
#guard atom_revision_filename ⟨"AN-S-100", 3, .spec, "ready"⟩ "-CONT-SPEC--example" ==
  "AN-S-100@3-CONT-SPEC--example.md"
#guard atom_revision_filename ⟨"AN-T-100", 4, .ticket, "draft"⟩ "-TASK--example" ==
  "AN-T-100@4-draft-TASK--example.md"

#guard (find_ticket_lifecycle_transition .task "draft" "in_queue").any (·.archive_replaced_revisions)
#guard (find_ticket_lifecycle_transition .task "draft" "").isNone
#guard (find_ticket_lifecycle_transition .issue "draft" "resolved").any (·.archive_replaced_revisions)
#guard (find_ticket_lifecycle_transition .task "draft" "done").any (·.archive_replaced_revisions)
#guard (find_ticket_lifecycle_transition .task "draft" "resolved").isNone
#guard (find_ticket_lifecycle_transition .issue "in_work" "done").isNone
#guard (find_ticket_lifecycle_transition .task "done" "in_work").any (fun edge => !edge.archive_replaced_revisions)
#guard (find_ticket_lifecycle_transition .issue "canceled" "resolved").isSome
#guard ["in_queue", "in_work", "done", "canceled"].all fun target =>
  (find_ticket_lifecycle_transition .asset "draft" target).any (·.archive_replaced_revisions) &&
  ["in_queue", "in_work", "done", "canceled"].all (fun source =>
    source == target ||
      (find_ticket_lifecycle_transition .asset source target).any (fun edge => !edge.archive_replaced_revisions))
#guard [TicketAtomRole.task, .issue, .asset].all fun kind =>
  ["draft", "in_queue", "in_work", "done", "resolved", "canceled"].all (fun source =>
    !ticket_role_allows_status kind source ||
      (find_ticket_lifecycle_transition kind source "archived").any (fun edge => !edge.archive_replaced_revisions))
#guard (find_ticket_lifecycle_transition .asset "archived" "in_work").isNone
#guard (find_ticket_lifecycle_transition .asset "draft" "resolved").isNone
#guard (find_ticket_lifecycle_transition .asset "done" "resolved").isNone
#guard (find_ticket_lifecycle_transition .task "draft" "needs_review").isNone
#guard ["done", "canceled", "resolved"].all fun status =>
  atom_status_group .ticket status == some .complete && current_ticket_statuses.contains status

private def complete_current_sample : List AtomRevision :=
  [⟨"AN-T-1", 1, .ticket, "in_work"⟩, ⟨"AN-T-1", 2, .ticket, "done"⟩]

example : ¬ current_atom_uniqueness.holds complete_current_sample := by
  change ¬ (complete_current_sample.filterMap current_atom_identity_key).Nodup
  decide

#guard [.spec, .ticket, AtomFamily.project_config].all fun family => atom_revision_editable family false "draft"
#guard ["draft", "in_queue", "in_work", "done", "canceled"].all (atom_revision_editable .ticket true)
#guard ["resolved", "archived", "needs_review"].all fun status =>
  !atom_revision_editable .ticket true status
#guard !atom_revision_editable .ticket false "in_work" &&
  !atom_revision_editable .spec false "ready" && !atom_revision_editable .project_config false "active"
#guard atom_status_group .spec "ready" == some .ready_for_activation &&
  atom_status_in_group .spec "ready" .preparation && !atom_status_in_group .spec "ready" .editing &&
  atom_status_group .ticket "in_queue" == some .open
#guard (lifecycle_declaration_validation.check { specification_atom_revision_lifecycle with
  transitions := ⟨.editing, .current, false⟩ :: specification_atom_revision_lifecycle.transitions }).isSome
#guard [(TicketAtomRole.task, "done", "resolved"), (.asset, "done", "resolved"), (.issue, "resolved", "done")].all
  fun (role, completion, other_completion) =>
    ticket_role_allows_status role completion && ticket_role_allows_status role "canceled" &&
      !ticket_role_allows_status role other_completion
#guard !atom_revision_status_move .spec ⟨"active", "ready", false⟩ &&
  !atom_revision_status_move .ticket ⟨"archived", "in_work", false⟩

#guard [specification_atom_revision_lifecycle, project_config_revision_lifecycle].all fun lifecycle =>
  lifecycle.initial_group == .editing &&
  ["draft", "ready", "active", "archived"].all fun source =>
    ["draft", "ready", "active", "archived"].all fun target =>
      (find_lifecycle_transition lifecycle source target).isSome ==
        (source != target && ((source == "draft" && ["ready", "active", "archived"].contains target) ||
          (source == "ready" && ["active", "archived"].contains target) ||
          (source == "active" && target == "archived")))

#guard [(TicketAtomRole.task, "done"), (.issue, "resolved"), (.asset, "done")].all fun (kind, terminal) =>
  let current := ["in_queue", "in_work", terminal, "canceled"]
  let statuses := ["draft", "archived", "done", "resolved", "canceled", "in_queue", "in_work"]
  statuses.all fun source =>
    statuses.all fun target =>
      (find_ticket_lifecycle_transition kind source target).isSome ==
        (source != target && (source == "draft" || current.contains source) &&
          (target == "archived" || current.contains target))

#eval show IO Unit from do
  let spec := entity_model spec_atom_family.node_ref
  let source : AtomRevision := ⟨"AN-S-100", 1, .spec, "ready"⟩
  let current : LifecyclePopulationEntry := ⟨source, some "Summary", "Specification"⟩
  let other : LifecyclePopulationEntry := ⟨⟨"AN-S-200", 1, .spec, "active"⟩, some "Other", "Specification"⟩
  let archive : LifecycleTransition := ⟨"ready", "archived", false⟩
  let destination := fixture { status := .str "archived", omit_viewpoint := true }
  let refused_formal := fun (_ : Json) => .error "Formal source refused"
  let archive_with := fun population =>
    validate_lifecycle_transition archive spec destination
      (fixture { status := .str "ready", omit_viewpoint := true }) source population refused_formal
  expect_result "Ready Archive checks the population without validating the destination schema"
    (archive_with [current, other])
  let draft := { source with status := "draft" }
  let draft_entry := { current with revision := draft }
  let archive_draft_with := fun population =>
    validate_lifecycle_transition ⟨"draft", "archived", false⟩ spec destination
      (fixture { status := .str "draft", omit_viewpoint := true }) draft population refused_formal
  expect_result "An incomplete Draft can archive without schema or formal validation"
    (archive_draft_with [draft_entry, other])
  expect_result "Draft Archive still refuses a population conflict"
    (archive_draft_with [draft_entry, other, other]) (some atom_revision_uniqueness.name)
  expect_result "Draft to Ready still validates formal content"
    (validate_lifecycle_transition ⟨"draft", "ready", true⟩ spec (fixture {})
      (fixture { status := .str "draft" }) draft [draft_entry, other] refused_formal)
    (some "Formal source refused")
  expect_result "Any Archive refuses a duplicate revision in the population"
    (archive_with [current, other, other]) (some atom_revision_uniqueness.name)
  expect_result "Any Archive refuses a separate Current uniqueness collision"
    (archive_with [current, other, { other with revision.version := 2 }]) (some current_atom_uniqueness.name)
  expect_result "Any Archive refuses a population Role conflict"
    (archive_with [current, { current with revision.version := 2, revision.status := "archived", role := "Issue" }])
    (some atom_role_consistency.name)
  expect_result "Any Archive refuses a population Summary conflict"
    (archive_with [current, { current with revision.version := 2, revision.status := "archived", summary := some "Changed" }])
    (some atom_summary_consistency.name)
  let activate : LifecycleTransition := ⟨"ready", "active", true⟩
  let old_current := { current with revision.version := 2, revision.status := "active" }
  expect_result "Population is checked after replacement archival"
    (validate_lifecycle_transition activate spec (fixture { status := .str "active" }) (fixture { status := .str "ready" }) source
      [current, old_current] refused_formal)
  IO.println "PASS population constraints on direct Archive and transitions with replacement archival"

#eval show IO Unit from do
  let archive := "archived"
  let some edge := find_lifecycle_transition task_atom_revision_lifecycle "in_work" archive
    | throw (IO.userError "Missing direct Ticket Archive edge")
  let task := entity_model task_template.ref
  let sample : AtomFixture := { family := .ticket, template := some "task", status := .str "archived" }
  let parent : AtomRevision := ⟨"AN-T-4215", 1, .ticket, "in_work"⟩
  let child : AtomRevision := ⟨"AN-T-4216", 1, .ticket, "in_work"⟩
  let child_revision := fixture { sample with
    id := some #[.str child.atom_id]
    status := .str child.status
    parent_relations := #[atom_parent_occurrence parent.atom_id] }
  expect_result "The unfinished child Task declares its Atom parent" (validate_entity_instance task child_revision)
  let parent_fixture := { sample with
    id := some #[.str parent.atom_id]
    parent_relations := #[atom_parent_occurrence "AN-T-4214"] }
  let source := fixture { parent_fixture with status := .str parent.status }
  let population := [⟨parent, some "Summary", "Task"⟩, ⟨child, some "Summary", "Task"⟩]
  let formal := fun (_ : Json) => .error "Unexpected formal validation outside Draft"
  expect_result "A Task can be archived with an unfinished child"
    (validate_lifecycle_transition edge task (fixture parent_fixture) source parent population formal)
  expect_result "A status move cannot also change Relations"
    (validate_lifecycle_transition edge task (fixture { parent_fixture with parent_relations :=
      #[atom_parent_occurrence "AN-T-4213"] }) source parent population formal)
    (some "A status move must preserve the other authored fields")
  expect_result "A status move cannot also change Content"
    (validate_lifecycle_transition edge task (fixture { parent_fixture with content_extra :=
      #[occurrence "Task" #[.str "Unrelated edit"]] }) source parent population formal)
    (some "A status move must preserve the other authored fields")
  for (kind, template) in [(TicketAtomRole.issue, issue_template), (.asset, work_report_template)] do
    unless (find_ticket_lifecycle_transition kind "in_work" archive).isSome do
      throw (IO.userError s!"Direct Archive refused for {template.name}")
    expect_result s!"Direct Archive of {template.name}"
      (validate_transition_revision edge (entity_model template.ref)
        (fixture { sample with template := some template.token }))
  expect_result "A Current Task can archive without revalidating its Summary"
    (validate_transition_revision edge task (fixture { sample with summary := none }))
  for role in [specification_atom_role, "Issue"] do
    expect_result s!"A Current Task cannot transition as {role}"
      (validate_transition_revision edge task (fixture { sample with role := some role }))
      (some "Header.Identity.Role:")
  let some draft_archive := find_ticket_lifecycle_transition .task "draft" archive
    | throw (IO.userError "A leaf Task can be archived from Draft")
  expect_result "Direct Archive from Draft permits a missing Summary"
    (validate_transition_revision draft_archive task (fixture { sample with summary := none }))
  let some promotion := find_ticket_lifecycle_transition .task "draft" "in_queue"
    | throw (IO.userError "Missing Ticket Draft to In Queue transition")
  expect_result "An Archive destination cannot be passed as a promotion"
    (validate_transition_revision promotion task (fixture sample)) (some "Header.Revision.status:")
  let previous : AtomRevision := ⟨"AN-T-2", 1, .ticket, "in_work"⟩
  let successor : AtomRevision := ⟨"AN-T-2", 2, .ticket, "draft"⟩
  let targets ← IO.ofExcept (replacement_archival_targets promotion successor [] [previous, successor])
  unless targets == [exact_revision_ref previous] do throw (IO.userError "Replacement must archive its predecessor")
  IO.println "PASS direct Task Archive with unfinished descendants and status-only moves"

#eval show IO Unit from do
  let specification := entity_model spec_atom_family.node_ref
  let some edge := find_lifecycle_transition specification_atom_revision_lifecycle "draft" "ready"
    | throw (IO.userError "Spec Draft to Ready transition is missing")
  expect_result "Draft exit uses the compiled Atom validator"
    (validate_transition_revision edge specification (fixture {}))
  expect_result "Draft exit refuses a missing mandatory Property"
    (validate_transition_revision edge specification (fixture { summary := none })) (some "Content.Summary:")
  expect_result "Draft exit validates the destination revision"
    (validate_transition_revision edge specification (fixture { status := .str "draft" }))
    (some "Header.Revision.status:")
  expect_result "A supplied edge cannot return from Current to Future"
    (validate_transition_revision ⟨"active", "ready", false⟩ specification (fixture {}))
    (some "Header.Revision.status: a status move must go forward")
  let config := entity_model project_config_atom_family.node_ref
  for transition in resolved_lifecycle_moves project_config_revision_lifecycle do
    let sample : AtomFixture := { family := .project_config, status := .str transition.to_status }
    expect_result s!"Project Config accepts {transition.from_status} → {transition.to_status}"
      (validate_transition_revision transition config (fixture sample))
    if transition.from_status == "draft" then
      let expected := if transition.to_status == "archived" then none else some "Content.Summary:"
      expect_result s!"Project Config applies the Draft validation rule on {transition.from_status} → {transition.to_status}"
        (validate_transition_revision transition config (fixture { sample with summary := none })) expected
  IO.println "PASS Project Config uses Specification transitions and validates Draft moves to non-Archived statuses"
  let ticket : AtomFixture := { family := .ticket, status := .str "in_queue" }
  for (kind, template) in [(TicketAtomRole.task, task_template), (.issue, issue_template),
      (.asset, work_report_template)] do
    let model := entity_model template.ref
    let some promotion := find_ticket_lifecycle_transition kind "draft" "in_queue"
      | throw (IO.userError s!"{template.name}: Draft promotion is missing")
    let sample := { ticket with template := some template.token }
    expect_result s!"Draft promotion accepts a complete {template.name}"
      (validate_transition_revision promotion model (fixture sample))
    let (missing, diagnostic) := if kind == .task then
        ({ sample with omit_label := true }, "Header.Directive.Ticket.Label:")
      else
        ({ sample with omit_template := true }, "Header.Directive.Template:")
    expect_result s!"Draft promotion refuses a missing required {template.name} field"
      (validate_transition_revision promotion model (fixture missing)) (some diagnostic)
  IO.println "PASS Ticket Draft promotions validate Task Label and Issue and Asset Templates"
  let candidate : AtomRevision := ⟨"AN-1", 2, .spec, "draft"⟩
  let roster := existing_revisions .spec
  let linked : AtomRevision := ⟨"AN-2", 2, .spec, "draft"⟩
  let plan := replacement_archival_targets edge candidate
  expect_result "A missing linked revision refuses the entire promotion"
    (plan [("AN-2", 2), ("AN-9", 1)] roster) (some "Missing replacement revision AN-9@1")
  expect_result "A linked revision must be unambiguous"
    (plan [("AN-2", 2)] (linked :: roster)) (some "Ambiguous replacement revision")
  expect_result "A same-ID predecessor must also be unambiguous"
    (plan [] (⟨"AN-1", 3, .spec, "archived"⟩ :: roster)) (some "Ambiguous replacement revision")
  expect_result "Self replacement is refused"
    (plan [("AN-1", 2)] roster) (some "A revision cannot replace itself")
  let edges := atom_revision_lifecycles.flatMap fun lifecycle =>
    match atom_role_family lifecycle.atom_role with
    | none => []
    | some family => (resolved_lifecycle_moves lifecycle).map (family, ·)
  for (family, edge) in edges do
    let promoted : AtomRevision := ⟨"AN-1", 2, family, edge.from_status⟩
    let links := [("AN-2", 2), ("AN-1", 1)]
    let targets ← IO.ofExcept (replacement_archival_targets edge promoted links (existing_revisions family))
    let expected := [("AN-1", 3), ("AN-1", 4), ("AN-1", 5), ("AN-1", 6), ("AN-2", 2)]
    unless targets == (if edge.to_status != "archived" && (edge.from_status == "draft" || edge.from_status == "ready") then expected else []) do
      throw (IO.userError s!"Wrong replacement targets for {repr edge}")
    unless replacement_links_after_transition links targets ==
        links ++ targets.filter (fun ref => !links.contains ref) do
      throw (IO.userError s!"Wrong replacement links for {repr edge}")
  let task_sample : AtomFixture := { family := .ticket, status := .str "done", template := some "task" }
  expect_result "Tasks admit Done" (validate_entity_instance (entity_model task_template.ref)
    (fixture task_sample))
  expect_result "Resolved does not belong to Tasks" (validate_entity_instance (entity_model task_template.ref)
    (fixture { task_sample with status := .str "resolved" })) (some "Header.Revision.status:")
  expect_result "Issues admit Resolved" (validate_entity_instance (entity_model bug_template.ref)
    (fixture { task_sample with status := .str "resolved", template := some "bug" }))
  expect_result "The former Ticket Active token is no longer canonical"
    (validate_entity_instance (entity_model task_template.ref) (fixture { task_sample with status := .str "active" }))
    (some "Header.Revision.status:")
  let review := fixture { task_sample with status := .str "needs_review" }
  let task_model := entity_model task_template.ref
  expect_result "MVP refuses an undeclared Current Status"
    (validate_entity_instance task_model review) (some "Header.Revision.status:")
  for template in [work_report_template, analysis_report_template, spec_proposal_template] do
    for status in ["in_queue", "in_work", "done", "canceled"] do
      expect_result s!"{template.name} admits {status}"
        (validate_entity_instance (entity_model template.ref) (fixture { task_sample with
          template := some template.token, status := .str status, context_extra := #[occurrence "Asset"] }))
    expect_result s!"{template.name} refuses Resolved"
      (validate_entity_instance (entity_model template.ref) (fixture { task_sample with
        template := some template.token, status := .str "resolved", context_extra := #[occurrence "Asset"] }))
      (some "Header.Revision.status:")
  IO.println "PASS Lifecycle Declaration declarations, transitions, validation, and replacement"

end Anechoic.Model
