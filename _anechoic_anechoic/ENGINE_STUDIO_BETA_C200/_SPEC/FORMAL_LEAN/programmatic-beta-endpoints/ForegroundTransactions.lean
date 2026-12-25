import DatabaseSolutionSteps
import PipelineDataFlow

namespace Anechoic.Foreground

open FormalSpec FormalSpec.Api
open Anechoic.Programmatic (RuntimeScope StartupWriter)
open Anechoic.LocalDatabase

inductive Failure where
  | database (fault : Fault)
  | read_source (path : String)
  | invalid_capture
  | wrong_snapshot
  | projection_failed
  | projection_shape (diagnostic : String)
  | projection_rule_unavailable (diagnostic : String)
  | wrong_database_request
  | required_request_refused (diagnostic : String)
  | invalid_schema_bundle

abbrev PipelineReply (Value : Type) := Observation Value (CallError Failure) Warning CommitReceipt

def PipelineReply.typed_errors (Value : Type) : TypedErrorOutput (PipelineReply Value) where
  Cause := Errors (CallError Failure) × List Warning × List CommitReceipt
  mapping := {
    encode := fun (errors, warnings, commits) =>
      { result := .error errors, warnings, confirmed_effects := commits }
    decode := fun reply => match reply.result with
      | .ok _ => none
      | .error errors => some (errors, reply.warnings, reply.confirmed_effects)
    preserves_cause := fun (_, _, _) => rfl }
  witness := (⟨.invalid_input "Invalid pipeline request", []⟩, [], [])

def PipelineReply.ok (value : Value) : PipelineReply Value := ⟨.ok value, [], []⟩

def PipelineReply.failure (error : CallError Failure) : PipelineReply Value :=
  ⟨.error ⟨error, []⟩, [], []⟩

def required_step_error (trace : String) : CallError Failure → CallError Failure
  | .invalid_input diagnostic => .internal_error (.required_request_refused diagnostic) trace
  | error@(.internal_error ..) => error

def PipelineReply.and_then (first : PipelineReply Input) (next : Input → PipelineReply Output) :
    PipelineReply Output :=
  match first.result with
  | .error errors => ⟨.error errors, first.warnings, first.confirmed_effects⟩
  | .ok value =>
    let second := next value
    ⟨second.result, first.warnings ++ second.warnings, first.confirmed_effects ++ second.confirmed_effects⟩

def PipelineReply.is_unknown (reply : PipelineReply Value) : Bool :=
  match reply.result with
  | .ok _ => false
  | .error errors => errors.to_list.any fun
    | .internal_error (.database (.database (.commit_outcome_unknown _))) _ => true
    | _ => false

def startup_writer (writer : Connection .rw) : StartupWriter :=
  ⟨writer.database.path, writer.server_instance, writer.connection_id⟩

structure ProjectDatabase where
  scope : RuntimeScope
  writer : Connection .rw

-- The owner converts its typed write to SQL. Only the exact checked request reaches C209.
structure WritePort (Write : Type) where
  prepare : Connection .rw → String → Write → TransactionRequest
  commit : TransactionRequest → DatabaseReply CommitReceipt

private def unconfirmed_write (transaction_id trace : String) (warnings : List Warning) :
    PipelineReply CommitReceipt :=
  ⟨.error ⟨.internal_error (.database (.database (.commit_outcome_unknown transaction_id))) trace, []⟩,
    warnings, []⟩

def submit_transaction (commit : TransactionRequest → DatabaseReply CommitReceipt)
    (database : ProjectDatabase) (trace transaction_id : String) (request : TransactionRequest) :
    PipelineReply CommitReceipt :=
  if request.connection != database.writer || request.transaction_id != transaction_id ||
      transaction_id.trimAscii.isEmpty then
    .failure (.internal_error .wrong_database_request trace)
  else
    let response := commit request
    match response.result with
    | .ok receipt =>
      if receipt.matches request then ⟨.ok receipt, response.warnings, [receipt]⟩
      else unconfirmed_write transaction_id trace response.warnings
    | .error errors =>
      let valid : CallError Fault → Bool
        | .internal_error .server_unavailable trace => !trace.trimAscii.isEmpty
        | error => (Operation.write request).matches_error database.writer.server_instance error
      let lift_error : CallError Fault → CallError Failure
        | .invalid_input diagnostic => required_step_error trace (.invalid_input diagnostic)
        | .internal_error fault trace => .internal_error (.database fault) trace
      if errors.to_list.all valid then
        ⟨.error ⟨lift_error errors.first, errors.rest.map lift_error⟩, response.warnings, []⟩
      else unconfirmed_write transaction_id trace response.warnings

def submit_write (port : WritePort Write) (database : ProjectDatabase) (trace : String)
    (transaction_id : String) (write : Write) : PipelineReply CommitReceipt :=
  submit_transaction port.commit database trace transaction_id
    (port.prepare database.writer transaction_id write)

end Anechoic.Foreground
