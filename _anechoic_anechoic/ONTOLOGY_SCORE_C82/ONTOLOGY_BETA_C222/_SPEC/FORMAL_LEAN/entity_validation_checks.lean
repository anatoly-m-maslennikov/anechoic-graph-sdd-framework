import model_ownership_checks

namespace Anechoic.Model

open Lean Anechoic.RelationModel Anechoic.ManifestChecks

private def occurrence (label : String) (values : Array Json := #[]) (children : Array Json := #[]) :
    Json :=
  .arr #[.str label, .arr values, .arr children]

private structure AtomFixture where
  family : AtomFamily := .spec
  status : Json := .str "ready"
  version : Json := toJson (1 : Nat)
  id : Array Json := #[.str "AN-1"]
  template : Option String := none
  header_values : Array Json := #[]
  header_extra : Array Json := #[]
  summary : Option Json := some (.str "Summary")
  content_extra : Array Json := #[]

private def fixture (sample : AtomFixture := {}) : Json :=
  let entries := #[
    occurrence "Atom ID" sample.id,
    occurrence "Atom Family" #[.str sample.family.marker],
    occurrence "Container" #[.arr #[.str "component", .str "C1"]],
    occurrence "State" #[] #[
      occurrence "Status" #[sample.status], occurrence "Version" #[sample.version]]
  ] ++ (sample.template.toArray.map fun name =>
    occurrence "Context" #[] #[occurrence "Template" #[.str name]]) ++ sample.header_extra
  .arr #[occurrence "Header" sample.header_values entries,
    occurrence "Content" #[] ((sample.summary.toArray.map fun value =>
      occurrence "Summary" #[value]) ++ sample.content_extra)]

private def entity_model (kind : NodeRef) : ModelEntity := {
  kind, parents := compiled_atom_parents, properties := compiled_atom_properties
}

private def review_property : PropertyManifest where
  property := ⟨"Review"⟩
  subject := .owned (.property ⟨some spec_atom_family.1, ["Content"]⟩)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

private def spec_template : EntityTemplate :=
  ⟨"reviewed", spec_atom_family.1, [compile_property_rule review_property string_value_codec]⟩

private def expect_result (label : String) (result : Except String α)
    (error_prefix : Option String := none) : IO Unit := do
  match result, error_prefix with
  | .ok _, none => pure ()
  | .error issue, some expected =>
    unless issue.startsWith expected do throw (IO.userError s!"{label}: {issue}")
  | .error issue, none => throw (IO.userError s!"{label}: false rejection: {issue}")
  | .ok _, some expected => throw (IO.userError s!"{label}: false acceptance, expected {expected}")

#eval show IO Unit from do
  let specification ← IO.ofExcept (validate_model_entity (entity_model spec_atom_family.1))
  let ticket ← IO.ofExcept (validate_model_entity {
    entity_model ticket_atom_family.1 with template := some ⟨"task", ticket_atom_family.1, []⟩
  })
  let config ← IO.ofExcept (validate_model_entity (entity_model project_config_atom_family.1))
  let reviewed ← IO.ofExcept (validate_model_entity {
    entity_model spec_atom_family.1 with template := some spec_template
  })
  let ticket_sample : AtomFixture := { family := .ticket, status := .str "in_queue", template := some "task" }
  let reviewed_sample : AtomFixture := {
    template := some "reviewed", content_extra := #[occurrence "Review" #[.str "Accepted"]]
  }
  let relation := occurrence "Relations" #[] #[occurrence "IS_BLOCKED_BY" #[.str "AN-T-2"]]
  let cases := [
    ("Specification", specification, fixture {}, none),
    ("Ticket", ticket, fixture ticket_sample, none),
    ("Project Config", config, fixture { family := .project_config, status := .str "active" }, none),
    ("Ticket Relation", ticket, fixture { ticket_sample with header_extra := #[relation] }, none),
    ("Applied Template", reviewed, fixture reviewed_sample, none),
    ("Integer Status", specification, fixture { status := toJson (3 : Nat) }, some "Header.State.Status:"),
    ("Status from another family", specification, fixture { status := .str "in_queue" }, some "Header.State.Status:"),
    ("Project Config Ready", config, fixture { family := .project_config }, some "Header.State.Status:"),
    ("Zero Version", specification, fixture { version := toJson (0 : Nat) }, some "Header.State.Version:"),
    ("String Version", specification, fixture { version := .str "1" }, some "Header.State.Version:"),
    ("Null Summary", specification, fixture { summary := some .null }, some "Content.Summary:"),
    ("Missing Summary", specification, fixture { summary := none }, some "Content.Summary:"),
    ("Duplicate Summary", specification,
      fixture { content_extra := #[occurrence "Summary" #[.str "Again"]] }, some "Content.Summary:"),
    ("Too many ID values", specification, fixture { id := #[.str "AN-1", .str "AN-2"] }, some "Header.Atom ID:"),
    ("Missing ID value", specification, fixture { id := #[] }, some "Header.Atom ID:"),
    ("Wrong Family", specification, fixture { family := .project_config }, some "Header.Atom Family:"),
    ("Wrong Template", reviewed, fixture { reviewed_sample with template := some "another" },
      some "Header.Context.Template:"),
    ("Missing Template Property", reviewed, fixture { reviewed_sample with content_extra := #[] },
      some "Content.Review:"),
    ("Unapplied Template Property", specification, fixture { content_extra := reviewed_sample.content_extra },
      some "Content.Review:"),
    ("Ticket-only Relation on Specification", specification, fixture { header_extra := #[relation] },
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
  let untemplated_ticket ← IO.ofExcept (validate_model_entity (entity_model ticket_atom_family.1))
  expect_result "Ticket missing Template" (validate_entity_instance untemplated_ticket
    (fixture { ticket_sample with template := none })) (some "Header.Context.Template:")
  let customized ← IO.ofExcept (validate_model_entity {
    entity_model ticket_atom_family.1 with
      template := some ⟨"task", ticket_atom_family.1, []⟩, custom_ticket_statuses := ["review", "ready"]
  })
  let mut differential := 0
  for (compiled, sample) in [(specification, ({} : AtomFixture)), (ticket, ticket_sample),
      (config, { family := .project_config }), (customized, ticket_sample)] do
    for status in ["active", "draft", "ready", "archived", "in_queue", "done", "review", "unknown"] do
      let accepted := decide (status ∈ allowed_atom_statuses compiled.family compiled.custom_ticket_statuses)
      expect_result s!"Status parity for {compiled.family.marker}/{status}"
        (validate_entity_instance compiled (fixture { sample with status := .str status }))
        (if accepted then none else some "Header.State.Status:")
      differential := differential + 1
  for version in ([0, 1, 2, 3] : List Nat) do
    let admission : Decidable (Atom.Header.State.version.allows version) :=
      inferInstanceAs (Decidable (1 ≤ version))
    expect_result s!"Version parity for {version}"
      (validate_entity_instance specification (fixture { version := toJson version }))
      (if @decide _ admission then none else some "Header.State.Version:")
  expect_result "Template outside its family" (validate_model_entity {
    entity_model ticket_atom_family.1 with template := some spec_template
  }) (some "Template reviewed does not apply")
  expect_result "Unknown entity" (validate_model_entity (entity_model ⟨"Unknown"⟩))
    (some "Expected exactly one narrowing parent")
  let wrong_format : PropertyManifest := {
    Atom.Content.summary with
      subject := .owned (.property ⟨some spec_atom_family.1, ["Content"]⟩)
      value := { format := Nat, cardinality := exactly 1 }
  }
  expect_result "Conflicting inherited format" (validate_model_entity {
    entity_model spec_atom_family.1 with template := some { spec_template with
      properties := [compile_property_rule wrong_format nat_value_codec] }
  }) (some "Content.Summary: conflicting")
  let wrong_bounds : PropertyManifest := {
    Atom.Content.summary with
      subject := .owned (.property ⟨some spec_atom_family.1, ["Content"]⟩)
      cardinality := exactly 0
  }
  expect_result "Conflicting inherited cardinalities" (validate_model_entity {
    entity_model spec_atom_family.1 with template := some { spec_template with
      properties := [compile_property_rule wrong_bounds string_value_codec] }
  }) (some "Content.Summary: conflicting")
  let orphan : PropertyManifest := {
    review_property with subject := .owned (.property ⟨some spec_atom_family.1, ["Missing"]⟩)
  }
  expect_result "Orphaned Template Property" (validate_model_entity {
    entity_model spec_atom_family.1 with template := some { spec_template with
      properties := [compile_property_rule orphan string_value_codec] }
  }) (some "Missing.Review: unknown Property owner")
  expect_result "Duplicate upstream Property" (validate_model_entity {
    entity_model spec_atom_family.1 with
      properties := compiled_atom_properties ++ compiled_atom_properties
  }) (some "Duplicate Model Property declaration")
  expect_result "Missing upstream identity" (validate_model_entity {
    entity_model spec_atom_family.1 with
      properties := compiled_atom_properties.filter (fun property => property.ref != atom_identity)
  }) (some "Header.Atom ID: missing Property")
  let subtype : NodeRef := ⟨"Reviewed Specification"⟩
  let extra : PropertyManifest := {
    review_property with subject := .owned (.property ⟨some subtype, ["Content"]⟩)
  }
  let narrowing : ModelRelationFact := ⟨subtype.name, is_narrower_than, spec_atom_family.1.name⟩
  let descendant ← IO.ofExcept (validate_model_entity {
    entity_model subtype with
      parents := narrowing :: compiled_atom_parents
      properties := compile_property_rule extra string_value_codec :: compiled_atom_properties
  })
  expect_result "Valid descendant" (validate_entity_instance descendant (fixture {
    content_extra := reviewed_sample.content_extra
  }))
  expect_result "Descendant Property is required" (validate_entity_instance descendant (fixture {}))
    (some "Content.Review:")
  let open_review : PropertyManifest := {
    review_property with value := { format := String, cardinality := exactly 1, rule := some .open_list }
  }
  let review_value : AllowedValue open_review := ⟨"Accepted", rfl⟩
  let restricted ← IO.ofExcept (validate_model_entity {
    entity_model spec_atom_family.1 with template := some { spec_template with
      properties := [compile_property_rule open_review string_value_codec (fun _ _ => [review_value.value])] }
  })
  expect_result "Declared open-list value" (validate_entity_instance restricted (fixture reviewed_sample))
  expect_result "Undeclared open-list value" (validate_entity_instance restricted (fixture {
    reviewed_sample with content_extra := #[occurrence "Review" #[.str "Other"]]
  })) (some "Content.Review:")
  IO.println s!"PASS {cases.length + 1} Atom fixtures, {differential + 4} Status/Version comparisons, and 11 additional Model/instance probes"

end Anechoic.Model
