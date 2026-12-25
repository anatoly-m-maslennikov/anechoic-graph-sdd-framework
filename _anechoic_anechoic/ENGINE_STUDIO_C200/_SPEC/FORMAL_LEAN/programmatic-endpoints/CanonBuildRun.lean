import CanonAttemptStore
import SolutionEntry

namespace Anechoic.CanonBuildRun

open FormalSpec Anechoic.Foreground
open Anechoic.Programmatic (RuntimeScope FormalWork Invocation DatabaseFailure Attempt Component)
open Anechoic.CanonAttempt (Store Started Terminal Diagnostic)

structure Plan where
  owner : Component
  scope : RuntimeScope
  attempt_id : String
  work : FormalWork
  valid_inputs : Bool := true

structure Admission (plan : Plan) where
  private mk ::
  attempt : Started

def start (plan : Plan) (store : Store) (trace : String) (invocation : Invocation) :
    PipelineReply (Admission plan) :=
  if !plan.valid_inputs || invocation.scope != plan.scope || toString invocation.id != plan.attempt_id ||
      invocation.basis.processor != plan.owner ||
      invocation.basis.formalInputs.map (·.work) != some plan.work then
    .failure (.invalid_input "The invocation does not match the builder or its observed inputs")
  else
    (CanonAttempt.start store trace invocation).and_then fun attempt => .ok ⟨attempt⟩

def record_failure (store : Store) (wrap : DatabaseFailure → Error) (unmapped : Error) :
    CallError Failure → CallError Error
  | .invalid_input diagnostic => .invalid_input diagnostic
  | .internal_error failure trace =>
    let typed := match failure with
      | .database (.database cause) => wrap cause
      | .database .server_unavailable => wrap (.database_unavailable store.target)
      | .database (.transaction_aborted tx) => wrap (.table_write_failed ⟨"canon", "ops_canon_attempts"⟩ tx)
      | _ => unmapped
    .internal_error typed trace

structure Completion (Error Warning : Type) where
  execution : Execution Error Warning Access
  terminal : Option Terminal

private def classify (classify_error : Error → String × Bool)
    (report : Report Error Warning) : Attempt :=
  let errors := report.errors.map classify_error
  match errors with
  | [] => .committed
  | first :: _ =>
    match errors.find? (·.2) with
    | some (diagnostic, _) => .unknown diagnostic
    | none => .failed first.1

private def settle (admitted : Admission plan) (store : Store) (trace : String)
    (execution : Execution Error Warning Access)
    (classify_error : Error → String × Bool)
    (diagnostics : Report Error Warning → List Diagnostic)
    (record_error : CallError Failure → Error) : Completion Error Warning :=
  let issues := diagnostics execution.reply
  let settled := CanonAttempt.settle store trace admitted.attempt (classify classify_error execution.reply) issues
  let execution := { execution with
    confirmed_effects := Access.db "canon.ops_canon_attempts" .rw :: execution.confirmed_effects }
  match settled.result with
  | .ok terminal =>
    let confirmed := if issues.isEmpty then [] else [Access.db "canon.ops_canon_compile_issues" .rw]
    ⟨{ execution with confirmed_effects := execution.confirmed_effects ++ confirmed }, some terminal⟩
  | .error errors =>
    ⟨{ execution with reply := { execution.reply with
      errors := execution.reply.errors ++ errors.to_list.map record_error } }, none⟩

def execute_observed (admitted : Admission plan) (store : Store) (trace : String)
    (run : Unit → Execution Error Warning Access × Evidence)
    (classify_error : Error → String × Bool)
    (diagnostics : Report Error Warning → List Diagnostic)
    (record_error : CallError Failure → Error) : Completion Error Warning × Option Evidence :=
  if store.matches admitted.attempt then
    let (execution, evidence) := run ()
    (settle admitted store trace execution classify_error diagnostics record_error, some evidence)
  else
    (⟨⟨⟨[record_error (.invalid_input "The Canon attempt belongs to a different database")], []⟩,
      [.db "canon.ops_canon_attempts" .rw]⟩, none⟩, none)

def execute (admitted : Admission plan) (store : Store) (trace : String)
    (run : Unit → Execution Error Warning Access)
    (classify_error : Error → String × Bool)
    (diagnostics : Report Error Warning → List Diagnostic)
    (record_error : CallError Failure → Error) : Completion Error Warning :=
  (execute_observed admitted store trace (fun _ => (run (), ())) classify_error diagnostics record_error).1

end Anechoic.CanonBuildRun
