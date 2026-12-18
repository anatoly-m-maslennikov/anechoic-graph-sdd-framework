import CanonBuildRun
import CanonAtomInputs
import ModelCompilerSolution

namespace Anechoic.CanonModelEndpoint

open FormalSpec ModelCompiler
open Anechoic.Programmatic (RuntimeScope FormalInput FormalReceipt)
open Anechoic.CanonAttempt (Store Diagnostic)
open Anechoic.LocalDatabase (SqlStatement)
open Anechoic.CanonBuildRun (Plan Admission Completion)

private def stable_payload (entries : List (String × Lean.Json)) : Except String Lean.Json :=
  let names := entries.map Prod.fst
  if names.isEmpty || names.eraseDups.length != names.length || names.any (fun name => name.trimAscii.isEmpty) then
    .error "The applicable Model has a missing or duplicate declaration identity"
  else .ok (Lean.Json.mkObj entries)

/-- C213 hashes the complete effective compiler output and resolved Templates once. -/
def applicable_model_hash_input (model : ApplicableModel) : Except String String := do
  let declarations ← stable_payload model.declarations
  let templates ← stable_payload model.templates
  return (Lean.Json.mkObj [("declarations", declarations), ("templates", templates)]).compress

private def valid_sha256 (hash : String) : Bool :=
  hash.length == 64 && hash.toList.all (fun ch => ch.isDigit || ('a' ≤ ch && ch ≤ 'f'))

def bind_model_digest (sha256 : String → String) (candidate : ValidatedCandidate) : Except String ValidatedCandidate := do
  let material ← applicable_model_hash_input candidate.model
  let digest := sha256 material
  if valid_sha256 digest then return { candidate with model_hash := digest }
  else throw "The applicable Model SHA-256 is invalid"

private def observe_step (sha256 : String → String) (trace : String)
    (observe : {output : Type} → Option SqlStatement → BuildStep output → StepResult output)
    (endpoint : BuildStep output) : StepResult output :=
  match endpoint with
  | .read_model_inputs basis => observe (some CanonAtomInputs.model) (.read_model_inputs basis)
  | .compile basis active =>
    let step := observe none (.compile basis active)
    let result := step.result.bind fun candidate =>
      (bind_model_digest sha256 candidate).mapError fun _ =>
        ⟨.internal_error .compile_failed trace, []⟩
    ⟨result, step.warnings⟩
  | .publish attempt basis candidate => observe none (.publish attempt basis candidate)

def plan (scope : RuntimeScope) (attempt_id : String) (basis : ModelCompiler.BuildBasis)
    (template_basis : String) : Plan :=
  ⟨.projectModel, scope, attempt_id, .model basis.active_input_hash template_basis,
    basis.project == scope.project && !basis.canonical_model_hash.trimAscii.isEmpty⟩

private def formal_commit (input : FormalInput) (basis : BuildBasis) (template_basis : String)
    (attempt : Admission (plan input.scope attempt_id basis template_basis))
    (digest : String) : Option FormalReceipt := do
  let invocation := attempt.attempt.witness.invocation
  if invocation.basis.generationPins != [input.anechoicGeneration] ||
      basis.active_input_hash != input.hashes.modelManifests || template_basis != input.hashes.templates ||
      !invocation.basis.formalInputs.any (·.manifest == input.manifest) || !valid_sha256 digest then none
  else some ⟨input.scope, input.invocationId, input.manifest, input.anechoicGeneration, .projectModel, digest, none, none⟩

private def error_code : BuildFailure → String
  | .database cause => cause.kind.code
  | .compile_failed => "compile_failed"
  | .publish_failed => "publish_failed"
  | .record_outcome_failed => "record_outcome_failed"

private def diagnostics (report : Report (CallError BuildFailure) ManifestWarning) : List Diagnostic :=
  report.warnings.map (fun warning => ⟨.warning, "manifest_warning", warning.diagnostic, none, some warning.source⟩) ++
    report.errors.map fun
      | .invalid_input message => ⟨.error, "invalid_input", message, none, none⟩
      | .internal_error cause trace => ⟨.error, error_code cause, error_code cause, some trace, none⟩

structure ModelCompletion extends Completion (CallError BuildFailure) ManifestWarning where
  runtime_commit : Option FormalReceipt

private def observe_publication {output : Type} (observed : Option String) (endpoint : BuildStep output)
    (result : output) : Option String :=
  match endpoint with
  | .publish .. => some result.committed_candidate.model_hash
  | _ => observed

@[solution_function]
def build_model (input : FormalInput) (attempt_id : String) (basis : ModelCompiler.BuildBasis)
    (template_basis : String) (admitted : Admission (plan input.scope attempt_id basis template_basis))
    (store : Store) (trace : String) (sha256 : String → String)
    (observe : {output : Type} → Option SqlStatement → BuildStep output → StepResult output) :
    ModelCompletion :=
  let perform := fun {output : Type} (endpoint : BuildStep output) =>
    let step := observe_step sha256 trace observe endpoint
    (⟨step.result, step.warnings, []⟩ : Observation output (CallError BuildFailure) ManifestWarning Access)
  let graph := publication_graph basis attempt_id .build_model
  let run := fun () => graph.run_observed perform observe_publication none
  let record_error := Anechoic.CanonBuildRun.record_failure store .database .record_outcome_failed
  let (completed, digest) := Anechoic.CanonBuildRun.execute_observed admitted store trace run
    (fun error =>
      let code := match error with
        | .invalid_input message => message
        | .internal_error cause _ => error_code cause
      (code, Contract.is_unknown_commit error))
    diagnostics record_error
  let receipt := if completed.terminal.any (·.outcome == .committed) then
    digest.join.bind (formal_commit input basis template_basis admitted)
  else none
  ⟨completed, receipt⟩

end Anechoic.CanonModelEndpoint
