import AtomProjectionScoped
import ForegroundPipelineFixtures
import atom_validation_fixtures

open Lean Anechoic.Model Anechoic.RelationModel Anechoic.ManifestChecks
open Anechoic.AtomValidationFixtures Anechoic.AtomPublication.Scoped

private structure Row where
  path : String
  filename : String
  header : String
  content : String
  deriving FromJson

private def field (json : Json) (name : String) : Except String Json := json.getObjVal? name

private def toOccurrence (row : Row) : Except String Json := do
  let h ← Json.parse row.header
  let context ← field h "context"
  let template ← field context "template"
  unless template == .str "decision" && (← field h "atom_family") == .str "SPEC" do
    throw "This checkpoint covers only Decision"
  let state ← field h "state"
  let version ← field state "version"
  let status ← field state "status"
  let parent ← field (← field h "container") "component"
  let tier ← field h "tier"
  let viewpoint ← field context "viewpoint"
  let summaries ← (← Json.parse row.content).getObj?
  let content := summaries.toList.toArray.map fun (key, value) => occurrence key #[value]
  let id := (field h "atom_id").toOption.toArray.map (fun value => occurrence "ID" #[value])
  let identity := #[occurrence "Node kind" #[.str "Atom"],
    occurrence "Role" #[.str (atom_role .spec decision_template.ref)]] ++ id
  return .arr #[occurrence "Header" #[] #[
    occurrence "Identity" #[] identity,
    occurrence "Relations" #[] #[occurrence is_contained_by.name #[parent]],
    occurrence "Revision" #[] #[occurrence "status" #[status], occurrence "version" #[version]],
    occurrence "Directive" #[] #[occurrence "Template" #[template],
      occurrence "Specification" #[] #[occurrence "Tier" #[tier], occurrence "Viewpoint" #[viewpoint]]]],
    occurrence "Content" #[] content]

private def containment (relation : Relation) (id : String) : Option NodeRef :=
  if relation.name == is_contained_by.name && id == "C1" then some component.ref else none

def main (args : List String) : IO Unit := do
  let [input, basis, output] := args | throw (IO.userError "Expected rows, basis and report paths")
  let rows : List Row ← IO.ofExcept (fromJson? (← IO.ofExcept (Json.parse (← IO.FS.readFile input))))
  let results ← rows.mapM fun row => do
    let occurrenceTree ← IO.ofExcept (toOccurrence row)
    let issue := match validate_entity_instance (entity_model decision_template.ref) occurrenceTree
        (some containment) (some containment) with
      | .ok _ => Json.null
      | .error diagnostic => toJson diagnostic
    return Json.mkObj [("path", toJson row.path), ("issue", issue)]
  let images : String × String ← IO.ofExcept (fromJson? (← IO.ofExcept (Json.parse (← IO.FS.readFile basis))))
  let candidates : List Candidate := rows.map fun row => ⟨row.path, row.filename, row.header, row.content⟩
  let some staged := ForegroundPipelineFixtures.first_load.result.toOption
    | throw (IO.userError "Missing transaction-control fixture")
  let expected := ForegroundPipelineFixtures.fixture_basis ForegroundPipelineFixtures.fixture_projection staged.database_commit
  let sourceGuard := exact_source_guard candidates
  let basisGuard := exact_basis_guard ⟨expected, candidates, images.1, images.2, "C1"⟩
  let sqlJson := fun (stmt : Anechoic.LocalDatabase.SqlStatement) => Json.mkObj [
    ("sql", toJson stmt.sql), ("parameters", toJson stmt.parameters)]
  IO.FS.writeFile output (Json.mkObj [("verdicts", toJson results),
    ("source_guard", sqlJson sourceGuard), ("basis_guard", sqlJson basisGuard)]).pretty
