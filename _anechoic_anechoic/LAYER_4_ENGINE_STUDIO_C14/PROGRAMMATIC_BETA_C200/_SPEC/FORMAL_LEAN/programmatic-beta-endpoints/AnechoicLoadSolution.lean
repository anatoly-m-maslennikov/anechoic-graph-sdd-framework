import ForegroundTransactions
import AnechoicLoader

namespace Anechoic.AnechoicLoad

open FormalSpec Anechoic.Foreground
open Anechoic.Programmatic (WatcherAdmission StagingReceipt ChangeEffect withinRoots)
open Anechoic.Programmatic.Endpoint (LoaderBatch LoaderCommit loaderEffects)

structure StagedAtom where
  filename : String
  filepath : String
  header : Lean.Json
  content : Lean.Json

structure IngestionIssue where
  filename : String
  filepath : String
  code : String
  message : String

inductive CarrierCapture where
  | parsed (row : StagedAtom)
  | malformed (issue : IngestionIssue)
  | removed (filepath : String)

structure CapturedChange where
  change : ChangeEffect
  carrier : CarrierCapture

structure LoadRequest where
  attempt_id : String
  batch : LoaderBatch

structure StagingCommit where
  private mk ::
  attempt_id : String
  batch_commit : LoaderCommit
  database_commit : LocalDatabase.CommitReceipt

inductive LoadWrite where
  | start_attempt (attempt_id : String)
  | finish_staging (attempt_id : String) (changes : List CapturedChange)
  | fail_attempt (attempt_id : String)

structure LoadPorts where
  capture : LoaderBatch → Except (CallError Failure) (List CapturedChange)
  writes : WritePort LoadWrite

def access : Api.Access where
  imports := [.file_adapter .ro, .db_adapter .rw]
  db.rw := ["anechoic_loader.stg_atoms", "anechoic_loader.stg_ops_ingestion_issues_atoms",
    "anechoic_loader.stg_ops_load_attempts"]

def contract (binding : Api.IpcBinding) : Api.IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component "Engine Runtime"]
  input := .call "load_anechoic" LoadRequest
  output := PipelineReply StagingCommit
  typed_errors := PipelineReply.typed_errors StagingCommit
  side_effects := .from_access (.db .rw)

def solution_type (contract : Api.IpcContract access) : Type :=
  ProjectDatabase → WatcherAdmission → LoadPorts → String → contract.input.parameters → contract.output

def admits_load (database : ProjectDatabase) (watcher : WatcherAdmission) (request : LoadRequest) : Bool :=
  let batch := request.batch
  !request.attempt_id.trimAscii.isEmpty && !batch.generation.trimAscii.isEmpty &&
    batch.previousGeneration != some batch.generation && batch.basis.isNone &&
    batch.scope == database.scope && batch.scope == watcher.scope && batch.watcher == watcher.id &&
    batch.coveredPaths.all (withinRoots (watcher.roots .anechoic)) &&
    (batch.observedEffects.flatMap ChangeEffect.paths).all (withinRoots batch.coveredPaths)

private def matches_capture (captured : CapturedChange) : Bool :=
  match captured.change, captured.carrier with
  | .removed expected, .removed observed => observed == expected
  | .created path, .parsed row
  | .changed path, .parsed row
  | .renamed _ path, .parsed row =>
    row.filepath == path && (path.splitOn "/").getLast? == some row.filename
  | .created path, .malformed issue
  | .changed path, .malformed issue
  | .renamed _ path, .malformed issue =>
    issue.filepath == path && (path.splitOn "/").getLast? == some issue.filename &&
      !issue.code.trimAscii.isEmpty && !issue.message.trimAscii.isEmpty
  | _, _ => false

def capture_carriers (ports : LoadPorts) (request : LoadRequest) (trace : String) :
    PipelineReply (List CapturedChange) :=
  match ports.capture request.batch with
  | .error error => .failure (required_step_error trace error)
  | .ok changes =>
    if changes.map (·.change) == request.batch.observedEffects && changes.all matches_capture then .ok changes
    else .failure (.internal_error .invalid_capture trace)

def record_started (ports : LoadPorts) (database : ProjectDatabase) (request : LoadRequest) (trace : String) :
    PipelineReply LocalDatabase.CommitReceipt :=
  submit_write ports.writes database trace (request.attempt_id ++ "/start") (.start_attempt request.attempt_id)

def commit_staging (ports : LoadPorts) (database : ProjectDatabase) (request : LoadRequest)
    (trace : String) (changes : List CapturedChange) : PipelineReply StagingCommit :=
  (submit_write ports.writes database trace (request.attempt_id ++ "/stage")
    (.finish_staging request.attempt_id changes)).and_then fun committed =>
      let batch := request.batch
      let issues := (changes.filterMap fun change => match change.carrier with
        | .malformed issue => some issue.filepath
        | _ => none).eraseDups
      let staged : StagingReceipt := ⟨batch.scope, .anechoic, batch.watcher, batch.generation,
        batch.previousGeneration, batch.coveredPaths, batch.observedEffects, issues, batch.phase,
        none, batch.coveredSince, batch.coveredThrough⟩
      .ok ⟨request.attempt_id, ⟨staged, "anechoic_loader.stg_ops_ingestion_issues_atoms"⟩, committed⟩

def record_confirmed_failure (ports : LoadPorts) (database : ProjectDatabase) (request : LoadRequest)
    (trace : String) (staging : PipelineReply StagingCommit) : PipelineReply StagingCommit :=
  match staging.result with
  | .ok _ => staging
  | .error errors =>
    if staging.is_unknown then staging
    else
      let recorded := submit_write ports.writes database trace (request.attempt_id ++ "/failed")
        (.fail_attempt request.attempt_id)
      let extra := match recorded.result with
        | .ok _ => []
        | .error problem => problem.to_list
      ⟨.error { errors with rest := errors.rest ++ extra }, staging.warnings ++ recorded.warnings,
        staging.confirmed_effects ++ recorded.confirmed_effects⟩

end Anechoic.AnechoicLoad
