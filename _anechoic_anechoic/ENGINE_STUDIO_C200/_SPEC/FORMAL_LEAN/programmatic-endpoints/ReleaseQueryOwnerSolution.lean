import DbAdapter
import ReleaseQueryHandoff

namespace Anechoic.Programmatic.Endpoint.ReleaseQuery

/-- Trusted C201 startup binding, not a field on the tool's arguments. -/
structure QueryReadBinding where
  scope : Scope
  credentialRef : String
  database : DatabaseTarget
  dataPin : String

structure NativeRead where
  credentialRef : String
  openAdmission : DatabaseAdmission
  opening : DatabaseOpening
  sqlAdmission : DatabaseAdmission

def matchesQueryRead (input : QueryRequest) (basis : WorkbenchRunBasis)
    (binding : QueryReadBinding) (read : NativeRead) : Bool :=
  let opening := read.openAdmission
  let query := read.sqlAdmission
  binding.scope == input.scope && basis.scope == input.scope && basis.run == input.exchange &&
    !binding.dataPin.isEmpty && binding.dataPin == basis.dataPin &&
    !binding.credentialRef.isEmpty && read.credentialRef == binding.credentialRef &&
    opening.observedScope == binding.scope && query.observedScope == binding.scope &&
    opening.originalCaller == .workbench && query.originalCaller == .workbench &&
    opening.call.database == binding.database && query.call.database == binding.database &&
    opening.call.operation == .openConnection .ro && query.call.invocationId == basis.run &&
    (match query.call.operation with
     | .query _ sql => workbenchText input.arguments.val "sql" == some sql.text
     | _ => false) &&
    admitsDbSql query opening read.opening

/-- The native port returns the correlated DB observation and its inline outcome. -/
structure NativeQueryReply where
  call : DatabaseCall
  observation : DbObservation
  outcome : QueryOutcome

private def settleNativeReply (input : QueryRequest) (attempt : DbAttempt)
    (reply : NativeQueryReply) : Option QueryOutcome := do
  match ← observeDbOutcome attempt reply.call reply.observation with
  | .settled _ kind =>
    if replyKind reply.outcome.reply.val == kind && correlates input reply.outcome then some reply.outcome else none
  | _ => none

def solveQueryOwner (binding : QueryReadBinding) (read : NativeRead)
    (basis : WorkbenchRunBasis) (execute : DatabaseCall → Option NativeQueryReply)
    (trace : String) (input : QueryRequest) : TypedReply := do
  unless matchesQueryRead input basis binding read do
    throw (.invalid_input "Query does not match the verified Project read binding")
  let call := read.sqlAdmission.call
  let some attempt := dispatchDbSql read.sqlAdmission read.openAdmission read.opening (.ready call)
    | throw (.internal_error .route_unavailable trace)
  let some result := (execute call).bind (settleNativeReply input attempt)
    | throw (.internal_error (.outcome_unknown input.exchange) trace)
  pure result

def queryOwnerSolutionType (contract : FormalSpec.Api.ApcContract c221Access) : Type :=
  QueryReadBinding → NativeRead → WorkbenchRunBasis →
    (DatabaseCall → Option NativeQueryReply) → String → contract.input.parameters → contract.output

example : queryOwnerSolutionType queryOwner := solveQueryOwner

end Anechoic.Programmatic.Endpoint.ReleaseQuery
