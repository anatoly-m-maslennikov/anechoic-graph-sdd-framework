import CompleteInventory
import ErrorPolicy
import ResultDelivery

namespace Anechoic.Programmatic.Endpoint

private def contextFor (spec : Contract) : FailureContext :=
  ⟨spec.owner, spec.name, "call-1", some ⟨"project-a", "runtime-a", "instance-a"⟩⟩

private def traceFor (spec : Contract) : TraceReceipt :=
  ⟨contextFor spec, "a9db7fb20633ce62"⟩

private def badInput : Reply := .refused ⟨.invalidInput, "legacy", "private input details"⟩

private def subsystemFailure : Reply := .failed ⟨.internalError, "private", "private exception"⟩

def checksTypedErrors (spec : Contract) : Bool :=
  spec.cases.all fun branch =>
    let errors := declaredErrorWitnesses branch
    (errors.isEmpty == (branch.kind == .succeeded)) && errors.all (validError branch)

def checksErrorContract (spec : Contract) : Bool :=
  let context := contextFor spec
  let trace := traceFor spec
  checksTypedErrors spec && declaresCommonErrors spec && !acceptsRequest spec (.boolean false) &&
    (sharedFailure spec context .validating badInput none).any
      (fun error => some error.cause == badInput.error &&
        error.envelope.status == 400 && error.envelope.code == "invalid_input" &&
        error.envelope.traceId.isNone && error.settlement == .refused) &&
    (sharedFailure spec context .running subsystemFailure (some trace)).any
      (fun error => some error.cause == subsystemFailure.error &&
        error.envelope.status == 500 && error.envelope.code == "internal_error" &&
        error.envelope.traceId == some trace.traceId && error.envelope.message == "Internal error" &&
        error.settlement == .failed) &&
    (sharedFailure spec context .running badInput none).isNone &&
    (sharedFailure spec context .running subsystemFailure none).isNone

def checksErrorSolution (entry : EndpointManifest) : Bool :=
  checksErrorContract entry.declaration && !entry.solution.isEmpty &&
  entry.onFailure .invalidInput == [.verifyPreconditions, .returnError] &&
  entry.onFailure .internalError == [.recordTrace, .preserveConfirmedEffects, .returnError]

#guard endpointManifests.all checksErrorSolution

#guard !checksTypedErrors { invoke_tool with cases := [{ kind := .failed }] }

#guard allComponentContracts.all (fun component =>
  component.direct.all checksErrorContract &&
    component.onFailure .invalidInput == [.verifyPreconditions, .returnError] &&
    component.onFailure .internalError == [.recordTrace, .preserveConfirmedEffects, .returnError])

#guard consoleGroups.all (fun group =>
  group.members.all checksErrorContract &&
    group.onFailure .internalError == [.recordTrace, .preserveConfirmedEffects, .returnError])

#guard bootstrapModelSeed.onFailure .invalidInput == [.verifyPreconditions, .returnError] &&
  bootstrapModelSeed.onFailure .internalError == [.recordTrace, .preserveConfirmedEffects, .returnError]

example : (sharedFailure invoke_tool (contextFor invoke_tool) .validating subsystemFailure
    (some (traceFor invoke_tool))).map (·.envelope.status) = some 500 := by decide

example :
    [compileModelAndTemplates, compileStructure, publishToBeGraph].all (fun builder =>
      let spec := endpointContract builder
      let relabeledInput := Reply.failed ⟨.invalidInput, "invalid_input", "Malformed request"⟩
      checksErrorContract spec &&
        !(observedCase spec .failed).any (fun branch => branch.faults.contains .validation) &&
        (sharedFailure spec (contextFor spec) .running relabeledInput (some (traceFor spec))).isNone) := by decide

example :
    let context := contextFor invoke_tool
    let trace := traceFor invoke_tool
    (sharedFailure invoke_tool context .running subsystemFailure
      (some { trace with context := { context with exchangeId := "another-call" } })).isNone &&
    (sharedFailure invoke_tool context .running subsystemFailure
      (some { trace with traceId := "private/host/path" })).isNone = true := by decide

example : (sharedFailure load_anechoic (contextFor load_anechoic) .running
    (.failed ⟨.sourceRead, "permission", "private fixture path"⟩)
    (some (traceFor load_anechoic))).map (fun error => (error.envelope.status, error.cause)) =
      some (500, ⟨.sourceRead, "permission", "private fixture path"⟩) := by decide

example : (sharedFailure execute_query (contextFor execute_query) .running
    (.unknown ⟨.outcomeUnknown, "lost", "commit receipt unavailable"⟩)
    (some (traceFor execute_query))).any
      (fun error => error.envelope.status == 500 && error.settlement == .unknown) = true := by decide

#guard
    let cause := DatabaseFailure.commit_outcome_unknown "tx"
    let trace := traceFor write_sql
    (sharedFailure write_sql (contextFor write_sql) .running
      (.unknown (ExplicitError.database cause "commit receipt unavailable")) (some trace)).any
        (fun error => error.envelope.status == 500 && error.envelope.code == "internal_error" &&
          error.envelope.traceId == some trace.traceId && error.settlement == .unknown &&
          error.database_failure == some cause)

example : (sharedFailure queryRebuild (contextFor queryRebuild) .running
    (.partiallySucceeded none ⟨.io, "refresh_failed", "refresh failed"⟩)
    (some (traceFor queryRebuild))).any
      (fun error => error.envelope.status == 500 &&
        error.settlement == .partiallySucceeded) = true := by decide

example :
    let failure := SharedFailure.mk .internalError .failed
      ⟨500, "internal_error", "Internal error", some "a9db7fb20633ce62"⟩
      ⟨.internalError, "private", "private exception"⟩
    (presentFailure invoke_tool.route failure).httpStatus = some 500 ∧
    (presentFailure mcp_call_tool.route failure).httpStatus = none ∧
    (presentFailure mcp_call_tool.route failure).mcpToolError = true ∧
    (presentFailure execute_query.route failure).httpStatus = none ∧
    (presentFailure open_read.route failure).httpStatus = none ∧
    [invoke_tool.route, mcp_call_tool.route, execute_query.route, open_read.route,
      apply_file_effects.route, queryRun.route, export_openapi.route].all
      (fun route => (presentFailure route failure).error == failure.envelope) = true := by decide

example :
    let failure := SharedFailure.mk .invalidInput .refused
      ⟨400, "invalid_input", "Invalid input", none⟩ ⟨.invalidInput, "legacy", "private input details"⟩
    (presentFailure invoke_tool.route failure).httpStatus = some 400 ∧
    (presentFailure open_file_write.route failure).error.status = 400 ∧
    (presentFailure mcp_call_tool.route failure).error.status = 400 ∧
    (presentFailure export_openapi.route failure).error.status = 400 := by decide

example :
    let wire := errorResponseBody ⟨500, "internal_error", "Internal error", some "a9db7fb20633ce62"⟩
    (match (workbenchField wire "error").bind (fun error => workbenchField error "status") with
    | some (.integer value) => value == 500
    | _ => false) = true := by decide

example : classifyError .validating .refused .grantDenied = some (.declaredCondition .grantDenied) ∧
    classifyError .validating .refused .unready = some (.declaredCondition .unready) := by decide

end Anechoic.Programmatic.Endpoint

def main : IO Unit := do
  let entries := Anechoic.Programmatic.Endpoint.endpointManifests
  for entry in entries do
    unless Anechoic.Programmatic.Endpoint.checksErrorSolution entry do
      throw (IO.userError s!"Missing common error rule: {entry.declaration.name}")
    IO.println s!"{repr entry.identity.owner}.{entry.identity.name} status=400 invalid_input status=500 internal_error trace_id"
  IO.println s!"PASS {entries.length} Endpoint Contracts and Solutions"
