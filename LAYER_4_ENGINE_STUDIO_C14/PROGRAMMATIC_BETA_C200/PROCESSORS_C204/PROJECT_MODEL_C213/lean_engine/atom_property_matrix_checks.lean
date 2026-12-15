import atom_validation_fixtures

namespace Anechoic.AtomPropertyMatrix

open Lean Anechoic.Model Anechoic.RelationModel Anechoic.ManifestChecks Anechoic.AtomValidationFixtures

private structure Sample where
  role : String
  directive_group : String
  model : ModelEntity
  input : Json

private def samples : List Sample := Id.run do
  let concern := occurrence "Concern" #[] #[
    occurrence "Subject" #[.str "Claim"], occurrence "Path" #[.str "Model"],
    occurrence "Relation" #[.str "IS_ABOUT"]]
  let carrier := occurrence "Carrier" #[] #[occurrence "File"]
  let common : AtomFixture := { header_extra := #[concern, carrier], updated_at := some (.str "2026-06-17T12:00:00Z") }
  let ticket := { common with
    family := .ticket
    status := .str "in_queue"
    navigation_labels := #[occurrence "Label" #[.str "Review"]]
    ticket_fields := #[occurrence "Priority" #[toJson (2 : Int)],
      occurrence "Target" #[] #[occurrence "Component" #[.str "C1"], occurrence "Endpoint" #[.str "EP2"]]]
  }
  return [
    ⟨"Specification", "Specification", entity_model decision_template.ref, fixture common⟩,
    ⟨"Project Config", "Project Config", entity_model workflow_template.ref,
      fixture { common with
        family := .project_config
        status := .str "active"
        template := some "workflow"
        viewpoint := some (.str "ONT/OCCU") }⟩,
    ⟨"Task", "Ticket", entity_model task_template.ref, fixture { ticket with template := some "task" }⟩,
    ⟨"Issue", "Ticket", entity_model bug_template.ref, fixture { ticket with template := some "bug" }⟩,
    ⟨"Asset", "Asset", entity_model work_report_template.ref,
      fixture { common with
        family := .ticket
        status := .str "in_queue"
        template := some "work_report"
        context_extra := #[occurrence "Asset"] }⟩]

private def label (field : Json) : Option String :=
  (field.getArr?.toOption.bind (·[0]?)).bind (·.getStr?.toOption)

private def fields (input : Json) : Array Json :=
  input.getArr?.toOption.getD #[]

private def field_at (input : Json) : List String → Option Json
  | [] => none
  | name :: rest => do
    let field ← (fields input).find? (fun field => label field == some name)
    if rest.isEmpty then some field else
      ((fields field)[2]?).bind (fun children => field_at children rest)

private def change_field (input : Json) : List String → (Option Json → Array Json) → Json
  | [], _ => input
  | name :: rest, change =>
    let rows := fields input
    let old := rows.find? (fun field => label field == some name)
    let siblings := rows.filter (fun field => label field != some name)
    if rest.isEmpty then .arr (siblings ++ change old)
    else
      let field := fields (old.getD (occurrence name))
      .arr (siblings.push (occurrence name (fields (field[1]?.getD .null))
        (fields (change_field (field[2]?.getD .null) rest change))))

private def put (input : Json) (path : List String) (field : Json) : Json :=
  change_field input path (fun _ => #[field])

private def valid (test : String) (sample : Sample) (input : Json) : IO Unit := do
  if let .error issue := validate_entity_instance sample.model input then
    throw (IO.userError s!"{sample.role}/{test}: expected acceptance, got {issue}")

private def invalid (test : String) (sample : Sample) (input : Json) (diagnostic : String) : IO Unit := do
  match validate_entity_instance sample.model input with
  | .error issue =>
    unless issue.startsWith diagnostic do
      throw (IO.userError s!"{sample.role}/{test}: expected {diagnostic}, got {issue}")
  | .ok _ => throw (IO.userError s!"{sample.role}/{test}: expected {diagnostic}, got acceptance")

private def conditional_requirement (sample : Sample) (path : List String) : Option String :=
  if path == ["Content", "Summary"] then some "Content.Summary:"
  else if path == ["Header", "Directive"] then some "Header.Directive."
  else if sample.role == "Specification" && path == ["Header", "Directive", "Specification"] then
    some "Header.Directive.Specification."
  else if sample.role == "Specification" && path == ["Header", "Directive", "Specification", "Tier"] then
    some "Header.Directive.Specification.Tier:"
  else if sample.role == "Specification" && path == ["Header", "Directive", "Specification", "Viewpoint"] then
    some "Header.Directive.Specification.Viewpoint:"
  else if sample.role != "Task" && path == ["Header", "Directive", "Template"] then
    some "Header.Directive.Template:"
  else if sample.role == "Task" && path == ["Header", "Directive", "Ticket"] then
    some "Header.Directive.Ticket.Label:"
  else if sample.role == "Task" && path == ["Header", "Directive", "Ticket", "Label"] then
    some "Header.Directive.Ticket.Label:"
  else none

private def structure_case (sample : Sample) (declaration : CompiledPropertyRule) : IO Json := do
  let path := declaration.ref.path
  let key := String.intercalate "." path
  let name := path.getLastD ""
  let result := fun outcome probes => Json.mkObj [
    ("role", .str sample.role), ("property", .str key), ("outcome", .str outcome), ("probes", toJson (probes : Nat))]
  if declaration.authority == some "Derived" then
    valid s!"{key}/computed value omitted" sample sample.input
    invalid s!"{key}/computed value supplied" sample
      (put sample.input path (occurrence name #[.str "file.md"])) s!"{key}: Derived Property"
    return result "omission accepted, authorship rejected" 2
  if path.take 2 == ["Header", "Directive"] then
    if let some owner := path[2]? then
      if ["Specification", "Project Config", "Ticket", "Asset"].contains owner && owner != sample.directive_group then
        let good := samples.findSome? (fun candidate =>
          if candidate.directive_group == owner then field_at candidate.input path else none)
        let some field := good | throw (IO.userError s!"{key}: no applicable-role witness")
        valid s!"{key}/foreign directive omitted" sample sample.input
        invalid s!"{key}/foreign directive supplied" sample (put sample.input path field) "Header.Directive:"
        return result "inapplicable and rejected" 2
  let some field := field_at sample.input path
    | throw (IO.userError s!"{sample.role}/{key}: coverage fixture does not supply Property")
  valid s!"{key}/good property" sample sample.input
  invalid s!"{key}/duplicate occurrence" sample (change_field sample.input path fun _ => #[field, field])
    s!"{key}: invalid Property occurrence count"
  let children := fields ((fields field)[2]?.getD .null)
  invalid s!"{key}/wrong value" sample (put sample.input path (occurrence name #[.null] children)) s!"{key}:"
  let omitted := change_field sample.input path (fun _ => #[])
  match conditional_requirement sample path with
  | some diagnostic => invalid s!"{key}/required occurrence omitted" sample omitted diagnostic
  | none =>
    if declaration.occurrences.minimum > 0 then
      invalid s!"{key}/required occurrence omitted" sample omitted s!"{key}: invalid Property occurrence count"
    else valid s!"{key}/optional occurrence omitted" sample omitted
  if declaration.values.minimum > 0 then
    invalid s!"{key}/required value omitted" sample (put sample.input path (occurrence name #[] children))
      s!"{key}: invalid value count"
    let values := fields ((fields field)[1]?.getD .null)
    invalid s!"{key}/too many values" sample
      (put sample.input path (occurrence name (values ++ values) children)) s!"{key}: invalid value count"
    return result "applicable" 6
  return result "applicable" 4

private def relation_case (sample : Sample) (compiled : CompiledEntity) (name : String) : IO Json := do
  let path := Atom.Header.relations.ref.path ++ [name]
  let key := String.intercalate "." path
  let result := fun outcome probes => Json.mkObj [
    ("role", .str sample.role), ("property", .str key), ("outcome", .str outcome), ("probes", toJson (probes : Nat))]
  let some property := compiled.properties.find? (·.path == path) |
    valid s!"{key}/inapplicable relation omitted" sample sample.input
    invalid s!"{key}/inapplicable relation supplied" sample (put sample.input path (occurrence name #[.str "AN-T-999"]))
      s!"{key}: unknown Property"
    return result "inapplicable and rejected" 2
  if property.rules.any (·.authority == some "Derived") then
    valid s!"{key}/computed relation omitted" sample sample.input
    invalid s!"{key}/computed relation supplied" sample (put sample.input path (occurrence name #[.str "AN-T-999"]))
      s!"{key}: Derived Property"
    return result "omission accepted, authorship rejected" 2
  let candidates := ["C1", "AN-S-999", "AN-T-999", "AN-C-999", "AN-S-999@1", "AN-T-999@1", "AN-C-999@1"]
  let some witness := candidates.find? fun ref =>
    property.rules.all fun rule => (rule.accepts compiled.family [] (.str ref)).isOk
    | throw (IO.userError s!"{sample.role}/{key}: no candidate relation reference meets its rule")
  let relation := occurrence name #[.str witness]
  valid s!"{key}/valid reference" sample (put sample.input path relation)
  invalid s!"{key}/wrong reference format" sample (put sample.input path (occurrence name #[.null])) s!"{key}:"
  invalid s!"{key}/blank reference" sample (put sample.input path (occurrence name #[.str " "])) s!"{key}:"
  invalid s!"{key}/duplicate relation occurrence" sample (change_field sample.input path fun _ => #[relation, relation])
    s!"{key}: invalid Property occurrence count"
  invalid s!"{key}/missing relation value" sample (put sample.input path (occurrence name))
    s!"{key}: invalid value count"
  if let some limit := (property.rules.filterMap (·.values.maximum)).min? then
    invalid s!"{key}/too many relation values" sample
      (put sample.input path (occurrence name (Array.replicate (limit + 1) (.str witness))))
      s!"{key}: invalid value count"
    return result "applicable" 6
  return result "applicable" 5

private def validate_semantic_values (sample : Sample) : IO Unit := do
  let id := Atom.Header.Identity.id
  let code := match sample.role with
    | "Specification" => "S"
    | "Project Config" => "PC"
    | "Task" => "T"
    | "Issue" => "I"
    | _ => "A"
  let with_id := fun value => put sample.input id.ref.path (occurrence id.property.name #[.str value])
  for number in ["123", "1234"] do
    valid "ID with the declared Role code" sample (with_id s!"XY-{code}-{number}")
  for value in [" ", s!"X-{code}-123", s!"xy-{code}-123",
      s!"XY-{code}-12", s!"XY-{code}-12A", s!"XY-{code}-123@2"] do
    invalid "Malformed ID" sample (with_id value) "Header.Identity.ID: Value violates its Property rule"
  for value in ["XY-Z-123", "XY-XYZ-123"] do
    invalid "ID with another Role code" sample (with_id value) "Header.Identity.ID: expected Role abbreviation"
  let wrong_role := if sample.role == "Task" then "Issue" else "Task"
  for (path, value) in [
      (["Header", "Identity", "Node kind"], .str "Component"),
      (["Header", "Identity", "Role"], .str wrong_role),
      (["Header", "Revision", "status"], .str "no_such_status"),
      (["Header", "Revision", "version"], toJson (0 : Nat)),
      (["Header", "Directive", "Template"], .str "no_such_template")
    ] do
    let address := String.intercalate "." path
    invalid s!"{address}/wrong semantic value" sample
      (put sample.input path (occurrence (path.getLastD "") #[value])) s!"{address}:"

#eval show IO Unit from do
  let properties := compiled_atom_properties.filter (·.ref.node == some atom.ref)
  let mut ledger : Array Json := #[]
  for sample in samples do
    let compiled ← IO.ofExcept (validate_model_entity sample.model)
    validate_semantic_values sample
    for property in properties do
      ledger := ledger.push (← structure_case sample property)
    for name in atom_relation_names do
      ledger := ledger.push (← relation_case sample compiled name)
  if let some output ← IO.getEnv "ANECHOIC_ATOM_PROPERTY_MATRIX" then
    IO.FS.writeFile output ((Json.arr ledger).pretty ++ "
")
  let probes := ledger.foldl (fun total row =>
    total + ((row.getObjValAs? Nat "probes").toOption.getD 0)) 0
  IO.println s!"PASS {probes} Atom Property probes, {ledger.size} role/property pairs, {samples.length} Atom roles, and 75 semantic value probes"

end Anechoic.AtomPropertyMatrix
