import C215
import CanonAttemptFixtures
import stage2_model
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.constraint_declaration_component_order_constraint_declaration

namespace CanonStageFixtures

open CanonBuilder FormalSpec Anechoic.Programmatic
open StructureBuilder (IdentityKind)
open Anechoic.LocalDatabase (CommitReceipt DatabaseReply TransactionRequest)
open Lean (Json toJson)

def scope : RuntimeScope := ⟨"fixture-project", "fixture-runtime", "fixture-instance"⟩

def structure_invocation : Invocation StructureBuilder.Basis := ⟨scope, "7", ⟨"model", "source"⟩⟩

def spec_invocation : Invocation FormalSpecBuilder.Basis := ⟨scope, "7", ⟨"model", "structure", "source"⟩⟩

def order (ordered : Bool) (number : Option Int) : Json :=
  Json.mkObj (("ordered", toJson ordered) :: number.toList.map (fun value => ("number", toJson value)))

def identity_model : StructureBuilder.IdentityModel where
  pin := "model"
  admits_template := fun kind =>
    let id := match kind with
      | .project => Anechoic.Model.project_declaration_template.token
      | .component => Anechoic.Model.component_declaration_template.token
      | .endpoint => Anechoic.Model.declared_package_template.token
    Anechoic.Model.Stage2.template_catalog.any fun template =>
      template.id == id && template.scope == .project && template.sections.contains "Formal Identity"
  validate_parameters := fun parameters => do
    let value ← parameters.getObjVal? "order"
    let ordered ← value.getObjValAs? Bool "ordered"
    let number ← match value.getObjVal? "number" with
      | .ok n => some <$> n.getInt?
      | .error _ => pure none
    unless Anechoic.Model.component_order_admitted ordered number do throw "Invalid Component Order"

def identity_row (id name : String) (kind : IdentityKind) (parent : Option String)
    (parameters : Option Json := none) : Declaration StructureBuilder.Identity :=
  let key := if kind == .endpoint then "owner" else "parent"
  let body := Json.mkObj ([("id", .str id), ("name", .str name)] ++
    parent.toList.map (fun owner => (key, .str owner)) ++
    parameters.toList.map (fun value => ("parameters", Json.mkObj [("order", value)])))
  ⟨id, id ++ ".md", [], .ok ⟨kind, parent, parent, body⟩⟩

def roster : List (Declaration StructureBuilder.Identity) :=
  [identity_row "C14" "Project" .project none,
   identity_row "C204" "Processors" .component (some "C14") (some (order false none)),
   identity_row "C214" "Structure" .component (some "C204") (some (order true (some 1))),
   identity_row "C215" "Architecture" .component (some "C204") (some (order true (some 2))),
   identity_row "EP1" "compileStructure" .endpoint (some "C214"),
   identity_row "EP2" "publishToBeGraph" .endpoint (some "C215"),
   identity_row "EP3" "outside" .endpoint (some "C999"),
   identity_row "C999" "Invalid Order" .component (some "C204") (some (order true none)),
   identity_row "EP4" "compileStructure" .endpoint (some "C214")]

def structure_candidate : Except BuildFailure StructureBuilder.Candidate :=
  StructureBuilder.compile_identities structure_invocation.basis identity_model roster [("identity", "source")]

def run_builder {invocation : Invocation Basis}
    (solution : BuildSolution invocation Candidate) (candidate : Candidate)
    (failure : Option BuildError := none)
    (record : TransactionRequest → DatabaseReply CommitReceipt := CanonAttemptFixtures.commit)
    (writer : Option (Anechoic.LocalDatabase.Connection .rw) := none)
    (target : DatabaseTarget := ⟨"fixture-project", "store"⟩)
    (input : FormalInput := ⟨invocation.scope, "run-chain", "manifest", "source",
      ⟨"model-manifests", "templates", "source", "source"⟩⟩) :
    Option BuildCompletion := do
  let store := CanonAttemptFixtures.store invocation.scope target
  let attempt_id ← invocation.attempt_id.toNat?
  let prior := CanonAttemptFixtures.invocation invocation.scope solution.owner attempt_id
  let work : Anechoic.Programmatic.Invocation :=
    { prior with basis := { prior.basis with
      generationPins := [input.anechoicGeneration]
      formalInputs := some ⟨input.manifest, solution.work⟩ } }
  let admitted ← (Anechoic.CanonBuildRun.start solution.plan store "trace" work).result.toOption
  return solution.execute input admitted { store with commit := record } "trace" (fun {output} (step : Step invocation Candidate output) =>
    match step with
    | .read _ => ⟨.ok ⟨invocation.basis, rfl, []⟩, [], []⟩
    | .compile _ => ⟨.ok candidate, [], []⟩
    | .publish result =>
      match failure with
      | some error => ⟨.error ⟨error, []⟩, [], []⟩
      | none => ⟨.ok ⟨invocation, result, ⟨writer.getD store.project.writer, invocation.attempt_id ++ "/publish", "commit"⟩,
        "published-pin", rfl, rfl, by change "commit" ≠ ""; decide, by decide⟩, [], []⟩)

end CanonStageFixtures
