import ForegroundTransactions
import FormalAttemptHistory

namespace Anechoic.CanonAttempt

open Anechoic.Programmatic Anechoic.Foreground
open Anechoic.LocalDatabase (Connection CommitReceipt DatabaseReply SqlStatement TransactionRequest)
open Lean (Json toJson)

structure Store where
  project : ProjectDatabase
  target : DatabaseTarget
  commit : TransactionRequest → DatabaseReply CommitReceipt

structure Started where
  private mk ::
  witness : FormalStartWitness
  receipt : CommitReceipt

structure Terminal where
  private mk ::
  started : Started
  outcome : Attempt
  receipt : CommitReceipt

inductive Severity where
  | warning | error

structure Diagnostic where
  severity : Severity
  code : String
  message : String
  trace_id : Option String := none
  path : Option String := none

private def processor_name : Component → String
  | .projectModel => "model"
  | .projectStructure => "structure"
  | .architecture => "architecture"
  | _ => ""

private def section_name : Section → String
  | .identity => "identity"
  | .boundaries => "boundaries"
  | .access => "access"
  | .contract => "contract"
  | .solution => "solution"
  | .formalEndpoints => "formal_endpoints"
  | .formalClaim => "formal_claim"

private def work_pins : FormalWork → List String
  | .model manifests templates => [manifests, templates]
  | .structure model identities => [model, identities]
  | .architecture model structure_pin declarations => [model, structure_pin, declarations]

private def section_key (key : SectionKey) : Json :=
  toJson [key.atomId, section_name key.part]

private def sorted_json (values : List Json) : Json :=
  toJson (values.mergeSort (fun left right => left.compress ≤ right.compress))

private def active_basis (basis : BuildBasis) : Json :=
  .mkObj [("project", toJson basis.project), ("processor", toJson (processor_name basis.processor)),
    ("sections", sorted_json (basis.sectionHashes.map fun (key, hash) => toJson [section_key key, toJson hash])),
    ("removed_sections", sorted_json (basis.confirmedRemovals.map section_key)),
    ("inputs", toJson (basis.formalInputs.map fun input => input.manifest :: work_pins input.work))]

def input_basis (basis : BuildBasis) : Json :=
  .mkObj [("active", active_basis basis), ("generations", toJson basis.generationPins)]

private def admits_start (store : Store) (invocation : Invocation) : Bool :=
  let basis := invocation.basis
  invocation.scope == store.project.scope && invocation.scope.project == basis.project &&
    !invocation.scope.instanceId.trimAscii.isEmpty && invocation.id > 0 && invocation.id <= 18446744073709551615 &&
    !store.target.name.trimAscii.isEmpty && !store.target.storageId.trimAscii.isEmpty &&
    !basis.generationPins.isEmpty && basis.generationPins.all (fun pin => !pin.trimAscii.isEmpty) &&
    basis.formalInputs.any (fun input =>
      input.work.processor == basis.processor &&
      (input.manifest :: work_pins input.work).all (fun pin => !pin.trimAscii.isEmpty))

private def attempt_key (invocation : Invocation) : List Json :=
  [toJson invocation.scope.instanceId, toJson (toString invocation.id),
    toJson (processor_name invocation.basis.processor), toJson (input_basis invocation.basis).compress]

def start_transaction (store : Store) (invocation : Invocation) : TransactionRequest :=
  let guard_sql := "SELECT CASE WHEN EXISTS (SELECT 1 FROM canon.ops_canon_attempts WHERE processor = ? " ++
    "AND (status IN ('pending', 'unknown') OR (? AND status = 'failed' " ++
    "AND (json_extract(input_basis, '$.active') IS NULL OR " ++
    "json_extract(input_basis, '$.active') = ?::JSON)))) " ++
    "THEN error('Canon attempt is unresolved or already failed for these inputs') ELSE true END"
  let insert_sql := "INSERT INTO canon.ops_canon_attempts (instance_id, attempt_id, processor, input_basis, status) " ++
    "VALUES (?, ?, ?, ?::JSON, 'pending')"
  ⟨store.project.writer, invocation.scope.instanceId ++ "/" ++ toString invocation.id ++ "/canon-start",
    ⟨guard_sql, [toJson (processor_name invocation.basis.processor), toJson (invocation.trigger == .inputChange),
      toJson (active_basis invocation.basis).compress]⟩,
    [⟨insert_sql, attempt_key invocation⟩]⟩

def start (store : Store) (trace : String) (invocation : Invocation) : PipelineReply Started :=
  if admits_start store invocation then
    let request := start_transaction store invocation
    (submit_transaction store.commit store.project trace request.transaction_id request).and_then fun receipt =>
      .ok ⟨⟨invocation, invocation.basis.processor, store.target, receipt.commit_id⟩, receipt⟩
  else .failure (.invalid_input "Expected the builder's admitted Project and input basis")

private def terminal_status : Attempt → Option String
  | .pending => none
  | .committed => some "committed"
  | .failed _ => some "failed"
  | .unknown _ => some "unknown"

private def issue_statement (invocation : Invocation) (ordinal : Nat) (issue : Diagnostic) : SqlStatement :=
  let severity := match issue.severity with | .warning => "warning" | .error => "error"
  ⟨"INSERT INTO canon.ops_canon_compile_issues " ++
    "(instance_id, attempt_id, ordinal, severity, code, message, trace_id, path) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
    [toJson invocation.scope.instanceId, toJson (toString invocation.id), toJson ordinal, toJson severity,
      toJson issue.code, toJson issue.message, toJson issue.trace_id, toJson issue.path]⟩

def terminal_transaction (store : Store) (started : Started) (status : String)
    (diagnostics : List Diagnostic) : TransactionRequest :=
  let invocation := started.witness.invocation
  let condition := "instance_id = ? AND attempt_id = ? AND processor = ? AND input_basis = ?::JSON AND status = 'pending'"
  let check_sql := "SELECT CASE WHEN EXISTS (SELECT 1 FROM canon.ops_canon_attempts WHERE " ++ condition ++
    ") THEN true ELSE error('Missing exact pending Canon attempt') END"
  let update_sql := "UPDATE canon.ops_canon_attempts SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE " ++ condition
  ⟨store.project.writer, invocation.scope.instanceId ++ "/" ++ toString invocation.id ++ "/canon-settle", ⟨check_sql, attempt_key invocation⟩,
    ⟨update_sql, toJson status :: attempt_key invocation⟩ ::
      (diagnostics.zipIdx 1).map (fun (issue, ordinal) => issue_statement invocation ordinal issue)⟩

def Store.matches (store : Store) (started : Started) : Bool :=
  store.project.scope == started.witness.invocation.scope && store.target == started.witness.database &&
    store.project.writer == started.receipt.connection

def settle (store : Store) (trace : String) (started : Started) (outcome : Attempt)
    (diagnostics : List Diagnostic) : PipelineReply Terminal :=
  if !store.matches started then
    .failure (.invalid_input "Expected the Project database that started this Canon attempt")
  else
    match terminal_status outcome with
    | none => .failure (.invalid_input "Expected a terminal Canon attempt outcome")
    | some status =>
      let request := terminal_transaction store started status diagnostics
      (submit_transaction store.commit store.project trace request.transaction_id request).and_then fun receipt =>
        .ok ⟨started, outcome, receipt⟩

end Anechoic.CanonAttempt
