import DraftQueryRunResultDelivery
import ReleaseQueryOwnerSolution

/-! Draft-only typed owner composition for AN-S-5382@7.  The CSV receipt port
is an external effect premise; Lean does not assert Python serialization or OS
file creation. -/
namespace Anechoic.Programmatic.Endpoint.ReleaseQuery.DraftResultDelivery

open FormalSpec FormalSpec.Api Stage1

/-- The Draft's reply validates the exact old admitted reply or the new exact
CSV-file object against the Draft output alternatives. -/
structure DraftQueryOutcome where
  scope : Scope
  exchange : String
  reply : { outcome : Reply // acceptsReply draftQueryRun outcome }

inductive DraftGatewayFailure where
  | route_unavailable
  | outcome_unknown (exchange_id : String)
  | delivery_failed (exchange_id : String)

abbrev DraftTypedReply := Except (CallError DraftGatewayFailure) DraftQueryOutcome

def draftGatewayErrors : TypedErrorOutput DraftTypedReply where
  Cause := CallError DraftGatewayFailure
  mapping := {
    encode := Except.error
    decode := fun reply => match reply with | .error error => some error | .ok _ => none
    preserves_cause := fun _ => rfl }
  witness := .invalid_input "Invalid query request"

def draftCorrelates (request : QueryRequest) (outcome : DraftQueryOutcome) : Bool :=
  request.scope == outcome.scope && !request.exchange.isEmpty && request.exchange == outcome.exchange

/-- A narrow receipt from the selected-Project CSV sink. No caller-provided
path exists: `relativePath` is checked against `select`. -/
structure CsvReceipt where
  scope : Scope
  resultId : String
  selectedProject : String
  relativePath : String
  format : String
  confirmed : Bool
  complete : Bool

structure CsvReceiptPort where
  writeComplete : Scope → String → Option CsvReceipt

def csvValue (receipt : CsvReceipt) : Value :=
  .object [("result_file", .object [
    ("path", .text receipt.relativePath), ("format", .text receipt.format)])]

def confirmsCompleteCsv (binding : QueryReadBinding) (resultId : String)
    (receipt : CsvReceipt) : Bool :=
  receipt.scope == binding.scope && receipt.resultId == resultId &&
    receipt.selectedProject == binding.scope.project &&
    receipt.relativePath == (match select inlineLimitBytes resultId with
      | .csv_file path => path
      | .inline_json_matrix => "") &&
    receipt.format == "csv" && receipt.confirmed && receipt.complete

private def settledNative (input : QueryRequest) (attempt : DbAttempt)
    (reply : NativeQueryReply) : Option QueryOutcome := do
  match ← observeDbOutcome attempt reply.call reply.observation with
  | .settled _ kind =>
    if replyKind reply.outcome.reply.val == kind && correlates input reply.outcome then some reply.outcome else none
  | _ => none

private def asDraft (outcome : QueryOutcome) : Option DraftQueryOutcome :=
  if valid : acceptsReply draftQueryRun outcome.reply.val then
    some ⟨outcome.scope, outcome.exchange, ⟨outcome.reply.val, valid⟩⟩
  else none

private def csvOutcome (binding : QueryReadBinding) (resultId : String)
    (receipt : CsvReceipt) : Option DraftQueryOutcome :=
  if _validReceipt : confirmsCompleteCsv binding resultId receipt then
    if validReply : acceptsReply draftQueryRun (.succeeded (csvValue receipt)) then
      some ⟨binding.scope, resultId, ⟨.succeeded (csvValue receipt), validReply⟩⟩
    else none
  else none

/-- Same verified C202/C209 RO admission, dispatch, settlement, and exchange
correlation as `solveQueryOwner`; only the post-query delivery is Draft-local.
A CSV failure has one terminal `delivery_failed` result and no replay path. -/
def solveDraftQueryOwner (binding : QueryReadBinding) (read : NativeRead)
    (basis : WorkbenchRunBasis) (execute : DatabaseCall → Option NativeQueryReply)
    (jsonUtf8Bytes : QueryOutcome → Nat) (csvPort : CsvReceiptPort)
    (trace : String) (input : QueryRequest) : DraftTypedReply := do
  unless matchesQueryRead input basis binding read do
    throw (.invalid_input "Query does not match the verified Project read binding")
  let call := read.sqlAdmission.call
  let some attempt := dispatchDbSql read.sqlAdmission read.openAdmission read.opening (.ready call)
    | throw (.internal_error .route_unavailable trace)
  let some native := (execute call).bind (settledNative input attempt)
    | throw (.internal_error (.outcome_unknown input.exchange) trace)
  if replyKind native.reply.val != .succeeded then
    let some outcome := asDraft native
      | throw (.internal_error (.outcome_unknown input.exchange) trace)
    pure outcome
  else match select (jsonUtf8Bytes native) input.exchange with
    | .inline_json_matrix =>
      let some outcome := asDraft native
        | throw (.internal_error (.outcome_unknown input.exchange) trace)
      pure outcome
    | .csv_file _ =>
      let some receipt := csvPort.writeComplete binding.scope input.exchange
        | throw (.internal_error (.delivery_failed input.exchange) trace)
      let some outcome := csvOutcome binding input.exchange receipt
        | throw (.internal_error (.delivery_failed input.exchange) trace)
      pure outcome

def draftQueryOwner : ApcContract c221Access where
  input := Request.call draftQueryRun.name QueryRequest
  output := DraftTypedReply
  typed_errors := draftGatewayErrors
  caller := .only [.component (displayName .apiBackend)]
  side_effects := .none

def draftQueryOwnerSolutionType (contract : ApcContract c221Access) : Type :=
  QueryReadBinding → NativeRead → WorkbenchRunBasis →
    (DatabaseCall → Option NativeQueryReply) → (QueryOutcome → Nat) →
    CsvReceiptPort → String → contract.input.parameters → contract.output

example : draftQueryOwnerSolutionType draftQueryOwner := solveDraftQueryOwner

end Anechoic.Programmatic.Endpoint.ReleaseQuery.DraftResultDelivery
