import ForegroundTransactions
import AnechoicStageSql
import AnechoicLoader

namespace Anechoic.AnechoicLoad

open FormalSpec Anechoic.Foreground
open Anechoic.Programmatic (WatcherAdmission StagingReceipt ChangeEffect withinRoots)
open Lean (Json toJson)
open Anechoic.Programmatic.Endpoint (LoaderBatch LoaderCommit loaderEffects)

/-- C211 stages the authored carrier payload from the parser, not a Model
    instance. Header keys and section values are passed to staging unchanged;
    interpreting them against a Template is not a C211 effect. -/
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

structure Capture where
  changes : List CapturedChange
  enumerated_roots : Option (List String) := none

structure LoadPorts where
  capture : LoaderBatch → Except (CallError Failure) Capture
  commit : LocalDatabase.TransactionRequest → LocalDatabase.DatabaseReply LocalDatabase.CommitReceipt

def access : Api.Access where
  imports := [.file_adapter .ro, .db_adapter .rw]
  db.rw := ["anechoic_loader.stg_atoms", "anechoic_loader.stg_ops_ingestion_issues_atoms",
    "anechoic_loader.stg_ops_load_attempts"]

/-- The callable endpoint returns the observation on both branches. A Python
    realization may use internal exceptions to compose steps, but must convert
    declared faults to this reply before returning to the caller. -/
def contract (binding : Api.IpcBinding) : Api.IpcContract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component "Engine Runtime", .component "Source Loaders"]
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
    ((batch.phase == .foreground) == batch.previousGeneration.isNone) &&
    batch.scope == database.scope && batch.scope == watcher.scope && batch.watcher == watcher.id &&
    (if batch.phase == .foreground then batch.coveredPaths == watcher.roots .anechoic
      else batch.coveredPaths.all (withinRoots (watcher.roots .anechoic))) &&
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
  | .ok captured =>
    let complete := request.batch.phase != .foreground ||
      captured.enumerated_roots == some request.batch.coveredPaths
    if complete && captured.changes.map (·.change) == request.batch.observedEffects &&
        captured.changes.all matches_capture then .ok captured.changes
    else .failure (.internal_error .invalid_capture trace)

def record_started (ports : LoadPorts) (database : ProjectDatabase) (request : LoadRequest) (trace : String) :
    PipelineReply LocalDatabase.CommitReceipt :=
  let tx := request.attempt_id ++ "/start"
  submit_transaction ports.commit database trace tx
    ⟨database.writer, tx, StageSql.start_attempt request.attempt_id, []⟩

private def stage_carriers (changes : List CapturedChange) : Json :=
  let captures := changes.foldl (init := ({} : Std.HashMap String CarrierCapture)) fun rows item =>
    let rows := match item.change with
      | .renamed from_path _ => rows.insert from_path (.removed from_path)
      | _ => rows
    let path := match item.carrier with
      | .parsed row => row.filepath
      | .malformed issue => issue.filepath
      | .removed path => path
    rows.insert path item.carrier
  toJson (captures.toList.map fun (path, capture) =>
    let staged := match capture with
      | .parsed row => [("filename", toJson row.filename), ("header", row.header), ("content", row.content)]
      | _ => [("filename", .null), ("header", .null), ("content", .null)]
    Json.mkObj (("filepath", toJson path) :: staged))

private def ingestion_statements (attempt_id : String) (changes : List CapturedChange) :
    List LocalDatabase.SqlStatement :=
  changes.filterMap fun change =>
    match change.carrier with
    | .malformed issue => some ⟨"INSERT INTO anechoic_loader.stg_ops_ingestion_issues_atoms " ++
        "(attempt_id, filename, filepath, code, message) VALUES (?, ?, ?, ?, ?);",
      [toJson attempt_id, toJson issue.filename, toJson issue.filepath, toJson issue.code, toJson issue.message]⟩
    | _ => none

def stage_transaction (writer : LocalDatabase.Connection .rw) (request : LoadRequest)
    (changes : List CapturedChange) : LocalDatabase.TransactionRequest :=
  let batch := request.batch
  let foreground := batch.phase == .foreground
  ⟨writer, request.attempt_id ++ "/stage",
    StageSql.finish_attempt request.attempt_id batch.generation batch.previousGeneration foreground,
    StageSql.write_versions request.attempt_id foreground (stage_carriers changes) ++
      ingestion_statements request.attempt_id changes⟩

def commit_staging (ports : LoadPorts) (database : ProjectDatabase) (request : LoadRequest)
    (trace : String) (changes : List CapturedChange) : PipelineReply StagingCommit :=
  let plan := stage_transaction database.writer request changes
  (submit_transaction ports.commit database trace plan.transaction_id plan).and_then fun committed =>
      let batch := request.batch
      let issues := (changes.filterMap fun change => match change.carrier with
        | .malformed issue => some issue.filepath
        | _ => none).eraseDups
      let staged : StagingReceipt := ⟨batch.scope, .anechoic, batch.watcher, batch.generation,
        batch.previousGeneration, batch.coveredPaths, batch.observedEffects, issues, batch.phase,
        none, batch.coveredSince, batch.coveredThrough⟩
      .ok ⟨request.attempt_id, ⟨staged, "anechoic_loader.stg_ops_ingestion_issues_atoms"⟩, committed⟩

/-- The staging error remains primary. If writing the failure marker itself
    has unknown settlement, its error is retained, making the whole reply
    unknown to the caller without claiming that the marker committed. An
    already-unknown staging operation never triggers a failure-marker write. -/
def record_confirmed_failure (ports : LoadPorts) (database : ProjectDatabase) (request : LoadRequest)
    (trace : String) (staging : PipelineReply StagingCommit) : PipelineReply StagingCommit :=
  match staging.result with
  | .ok _ => staging
  | .error errors =>
    if staging.is_unknown then staging
    else
      let tx := request.attempt_id ++ "/failed"
      let recorded := submit_transaction ports.commit database trace tx
        ⟨database.writer, tx, StageSql.fail_attempt request.attempt_id, []⟩
      let extra := match recorded.result with
        | .ok _ => []
        | .error problem => problem.to_list
      ⟨.error { errors with rest := errors.rest ++ extra }, staging.warnings ++ recorded.warnings,
        staging.confirmed_effects ++ recorded.confirmed_effects⟩

end Anechoic.AnechoicLoad
