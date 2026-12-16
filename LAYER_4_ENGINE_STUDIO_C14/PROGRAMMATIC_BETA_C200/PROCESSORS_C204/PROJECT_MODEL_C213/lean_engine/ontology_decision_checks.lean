import atom_validation_fixtures

open Lean Anechoic.Model Anechoic.ManifestChecks Anechoic.AtomValidationFixtures Anechoic.RelationModel

namespace Anechoic.OntologyDecisions

private structure Case where
  name : String
  expected : Bool
  observed : Bool

private def require_cases (cases : List Case) : IO Unit := do
  for test in cases do
    unless test.observed == test.expected do
      throw (IO.userError s!"{test.name}: expected {test.expected}, observed {test.observed}")

private structure MutationResult where
  rule : String
  detected_by : List String
  deriving ToJson

private def detect (rule : String) (baseline changed : List Case) : IO MutationResult := do
  unless baseline.map (·.name) == changed.map (·.name) do
    throw (IO.userError s!"{rule}: original and changed Model used different cases")
  let detected := changed.filter fun test => test.observed != test.expected
  for test in detected do
    IO.println s!"Detected {rule} with {test.name}"
  return ⟨rule, detected.map (·.name)⟩

private def property_cases (model : ModelEntity) : List Case :=
  let valid : AtomFixture := { template := some "decision", version := toJson (1 : Nat) }
  let accepts (input : AtomFixture) := (validate_entity_instance model (fixture input)).isOk
  [⟨"Decision with ID and Version 1", true, accepts valid⟩,
   ⟨"Decision missing ID", false, accepts { valid with include_id := false }⟩,
   ⟨"Decision with Version 0", false, accepts { valid with version := toJson (0 : Nat) }⟩]

private def parent_cases (containment : Relation) : List Case :=
  let graph := [package_parent, component_parent, atom_parent]
  let child := admits_parent_relation graph is_child_of
  let contained := admits_parent_relation graph containment
  [⟨"Package has a Package parent and a Component container", true,
      child package.ref package.ref && contained package.ref component.ref⟩,
   ⟨"Package cannot use containment for its Package parent", false, contained package.ref package.ref⟩,
   ⟨"Component cannot use containment to target a Package", false, contained component.ref package.ref⟩]

private def spec_cases (lifecycle : LifecycleManifest) : List Case :=
  let admits (from_status to_status : String) :=
    (find_lifecycle_transition lifecycle .spec from_status to_status).isSome
  [⟨"Draft Specification can move to Ready", true, admits "draft" "ready"⟩,
   ⟨"Ready Specification can move to Active", true, admits "ready" "active"⟩,
   ⟨"Draft Specification can move directly to Active", true, admits "draft" "active"⟩,
   ⟨"Active Specification cannot move back to Ready", false, admits "active" "ready"⟩,
   ⟨"Archived Specification cannot move to Draft", false, admits "archived" "draft"⟩]

#eval show IO Unit from do
  let model := entity_model decision_template.ref
  let properties := property_cases model
  let parents := parent_cases is_contained_by
  let spec := spec_cases specification_atom_revision_lifecycle
  let decisions := properties ++ parents ++ spec
  require_cases decisions
  let optional_id := { model with properties := model.properties.map fun rule =>
    if rule.ref == Atom.Header.Identity.id.ref then { rule with occurrences := ⟨0, some 1⟩ } else rule }
  let version_zero := { model with properties := model.properties.map fun rule =>
    if rule.ref == Atom.Header.Revision.version.ref then
      { rule with accepts := fun family value =>
        if value == toJson (0 : Nat) then .ok () else rule.accepts family value }
    else rule }
  let reversed := is_contained_by.endpoints.map fun pair => { pair with source := pair.target, target := pair.source }
  let widened_domains := { is_contained_by with endpoints := is_contained_by.endpoints ++ reversed }
  let backwards := { specification_atom_revision_lifecycle with
    transitions := ⟨.current, .ready_for_activation, false⟩ :: specification_atom_revision_lifecycle.transitions }
  let mutations ← [
    detect "Make Atom ID optional" properties (property_cases optional_id),
    detect "Allow Version 0" properties (property_cases version_zero),
    detect "Admit reversed containment endpoint domains" parents (parent_cases widened_domains),
    detect "Allow an Active Specification to return to Ready" spec (spec_cases backwards)
  ].mapM id
  if let some output ← IO.getEnv "ANECHOIC_ONTOLOGY_DECISION_REPORT" then
    let rows := decisions.map fun test => Json.mkObj [("case", toJson test.name),
      ("expected", toJson test.expected), ("observed", toJson test.observed)]
    IO.FS.writeFile output ((Json.mkObj [("cases", toJson rows), ("mutations", toJson mutations)]).pretty ++ "\n")
  for result in mutations do
    if result.detected_by.isEmpty then
      throw (IO.userError s!"Undetected Ontology rule change: {result.rule}")
  IO.println s!"PASS {decisions.length} independent Ontology decision cases and {mutations.length} detected rule changes"

end Anechoic.OntologyDecisions
