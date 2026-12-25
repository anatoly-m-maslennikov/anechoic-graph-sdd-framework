import atom_validation_fixtures

namespace Anechoic.CoreModelGeneratedChecks

open Lean Anechoic.Model Anechoic.RelationModel Anechoic.ManifestChecks Anechoic.AtomValidationFixtures

private structure Case where
  name : String
  target : String
  generated : Json
  expectedError : Option String
  check : Unit → Except String Unit

private def modelCase (name : String) (model : ModelEntity) (error : Option String := none) : Case :=
  ⟨name, "model", Json.mkObj [("kind", toJson model.kind.name),
    ("parents", toJson (model.parents.map fun relation => relation.target)),
    ("properties", toJson (model.properties.map fun rule => rule.ref.path))], error,
    fun _ => (validate_model_entity model).map fun _ => ()⟩

private def instanceCase (name : String) (model : ModelEntity) (sample : AtomFixture)
    (error : Option String := none) : Case :=
  let input := fixture sample
  ⟨name, "instance", input, error, fun _ => validate_entity_instance model input⟩

private def additionsCase (name : String) (additions : List AtomTemplate)
    (error : Option String := none) : Case :=
  ⟨name, "template additions", toJson (additions.map (fun t => t.token)), error,
    fun _ => (validate_project_template_additions compiled_atom_parents
      compiled_project_config_templates additions).map fun _ => ()⟩

private def corpus : List Case := Id.run do
  let spec := entity_model spec_atom_family.node_ref
  let ticket := entity_model task_template.ref
  let added : AtomTemplate := {
    name := "Generated Review"
    scope := .project
    parent := spec_atom_family.node_ref
    token := "generated_review"
    sections := ["Decision"]
  }
  let property : PropertyDeclaration := {
    property := ⟨"Generated Review"⟩, authority := "SSOT",
    subject := .owned (.property ⟨some spec_atom_family.node_ref, ["Content"]⟩),
    cardinality := exactly 1, value := { format := String, cardinality := exactly 1 } }
  let rule := compile_property_rule property string_value_codec
  let subtype : NodeRef := ⟨"Generated Decision Child"⟩
  let parent : ModelRelationFact := ⟨subtype.name, is_narrower_than, decision_template.ref.name⟩
  let child := { spec with kind := subtype, parents := parent :: spec.parents }
  let extended := { spec with properties := spec.properties ++ [rule] }
  let authored : AtomFixture := { content_extra := #[occurrence "Generated Review" #[.str "Accepted"]] }
  let modelAxes := [
    modelCase "baseline specification" spec,
    modelCase "valid field definition" extended,
    instanceCase "declared field is authorable" extended authored,
    instanceCase "declared required field is missing" extended {} (some "Content.Generated Review: invalid Property occurrence count"),
    instanceCase "declared field rejects wrong format" extended
      { content_extra := #[occurrence "Generated Review" #[toJson (42 : Nat)]] }
      (some "Content.Generated Review:"),
    modelCase "inverted field cardinality" { spec with properties := spec.properties ++
      [{ rule with occurrences := ⟨2, some 1⟩ }] } (some "Content.Generated Review: invalid compiled Property declaration"),
    modelCase "duplicate field definition" { spec with properties := spec.properties ++ [rule, rule] }
      (some "Duplicate Model Property"),
    modelCase "valid narrowing relation" child,
    modelCase "duplicate narrowing relation" { child with parents := parent :: child.parents }
      (some "Expected exactly one narrowing parent"),
    additionsCase "valid template addition" [added],
    additionsCase "duplicate template addition" [added, added]
      (some "Header.Directive.Template: invalid Model catalog"),
    ⟨"added template is a valid Model", "model", toJson added.token, none, fun _ => do
      let parents ← validate_project_template_additions compiled_atom_parents
        compiled_project_config_templates [added]
      let model := { entity_model added.parent with
        parents := parents
        model_config_templates := compiled_project_config_templates ++ [added]
        template := some ⟨added.token, added.parent, []⟩ }
      (validate_model_entity model).map fun _ => ()⟩
  ]
  let specAxes := ([true, false] : List Bool).flatMap fun hasId =>
    ([0, 1, 2] : List Nat).map fun version =>
      let sample : AtomFixture := { include_id := hasId, version := toJson version }
      let error := if !hasId then some "Header.Identity.ID:" else if version == 0 then
        some "Header.Revision.version:" else none
      instanceCase s!"spec id={hasId} revision={version}" spec sample error
  let ticketAxes := ([true, false] : List Bool).flatMap fun hasId =>
    ([0, 1] : List Nat).map fun version =>
      let sample : AtomFixture := {
        family := .ticket
        template := some "task"
        status := .str "in_queue"
        include_id := hasId
        version := toJson version
      }
      let error := if !hasId then some "Header.Identity.ID:" else if version == 0 then
        some "Header.Revision.version:" else none
      instanceCase s!"task id={hasId} revision={version}" ticket sample error
  return modelAxes ++ specAxes ++ ticketAxes

private def describe (sample : Case) (result : Except String Unit) : Json :=
  Json.mkObj [("name", toJson sample.name), ("target", toJson sample.target),
    ("generated", sample.generated), ("expected", toJson sample.expectedError),
    ("actual", toJson (if result.isOk then "valid" else "invalid")),
    ("error", toJson (match result with | .error issue => some issue | .ok _ => none))]

private def agrees (sample : Case) (result : Except String Unit) : Bool :=
  match sample.expectedError, result with
  | none, .ok _ => true
  | some wanted, .error issue => issue.startsWith wanted
  | _, _ => false

def main (args : List String) : IO Unit := do
  unless args.length == 1 && !args.head!.isEmpty do
    throw (IO.userError "usage: lean --run CoreModelGeneratedChecks.lean REPORT.json")
  let mut passed := 0
  let mut rejected := 0
  let mut failures := #[]
  let mut rows := #[]
  for sample in corpus do
    let result := sample.check ()
    rows := rows.push (describe sample result)
    if sample.expectedError.isSome then rejected := rejected + 1 else passed := passed + 1
    unless agrees sample result do
      failures := failures.push sample.name
  let report := Json.mkObj [("total", toJson corpus.length), ("expected_pass", toJson passed),
    ("expected_fail", toJson rejected), ("mismatches", toJson failures), ("cases", .arr rows)]
  IO.FS.writeFile args.head! (report.pretty ++ "\n")
  unless failures.isEmpty do
    throw (IO.userError s!"{failures.size} generated cases disagreed: {String.intercalate ", " failures.toList}")
  IO.println s!"PASS CoreModelGeneratedChecks: {passed} accepted, {rejected} rejected ({corpus.length} total)"

end Anechoic.CoreModelGeneratedChecks

def main (args : List String) : IO Unit := Anechoic.CoreModelGeneratedChecks.main args
