import ModelCompilerManifest
import BehaviorTraits.derive_status_from_errors

namespace ModelCompiler

open Anechoic.Programmatic FormalSpec

structure CompilationIssue where
  attempt_id : String
  detail : ManifestWarning ⊕ CallError BuildFailure

-- The Canon Processor owns the operational writes. These rows come from the
-- invocation report. They do not serve as evidence of publication.
def compile_issues (attempt_id : String)
    (reply : Report (CallError BuildFailure) ManifestWarning) : List CompilationIssue :=
  reply.warnings.map (fun warning => ⟨attempt_id, .inl warning⟩) ++
    reply.errors.filterMap fun error =>
      match error with
      | .internal_error .compile_failed _ => some ⟨attempt_id, .inr error⟩
      | _ => none

structure AttemptResult where
  attempt_id : String
  status : Status
  errors : List (CallError BuildFailure)

def attempt_result (attempt_id : String)
    (reply : Report (CallError BuildFailure) ManifestWarning) : AttemptResult :=
  ⟨attempt_id, reply.status, reply.errors⟩

structure BuildRecords where
  attempt : AttemptResult
  issues : List CompilationIssue

structure RecordingReceipt (records : BuildRecords) where
  committed_records : BuildRecords
  records_match : committed_records = records
  commit_id : String
  commit_id_present : commit_id ≠ ""

inductive RecordingError where
  | failed (trace : String)
  | database (failure : DatabaseFailure) (trace : String)

def RecordingError.to_call_error : RecordingError → CallError BuildFailure
  | .failed trace => .internal_error .record_outcome_failed trace
  | .database failure trace => .internal_error (.database failure) trace

def record_effects (has_compile_issues : Bool) : List Access :=
  [.db "canon.ops_canon_attempts" .rw] ++
    (if has_compile_issues then [.db "canon.ops_canon_compile_issues" .rw] else [])

def record_build_outcome (attempt_id : String)
    (build : Execution (CallError BuildFailure) ManifestWarning Access)
    (persist : (records : BuildRecords) → Except RecordingError (RecordingReceipt records)) :
    Execution (CallError BuildFailure) ManifestWarning Access :=
  let records := ⟨attempt_result attempt_id build.reply, compile_issues attempt_id build.reply⟩
  match persist records with
  | .ok _ => { build with
      confirmed_effects := build.confirmed_effects ++ record_effects (!records.issues.isEmpty) }
  | .error error => { build with reply := { build.reply with errors := build.reply.errors ++ [error.to_call_error] } }

end ModelCompiler
