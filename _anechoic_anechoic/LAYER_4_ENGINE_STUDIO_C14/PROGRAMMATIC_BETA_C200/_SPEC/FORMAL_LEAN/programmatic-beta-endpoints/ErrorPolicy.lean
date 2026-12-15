import EntryManifest

namespace Anechoic.Programmatic.Endpoint

inductive FailureStage where
  | validating
  | running
  deriving DecidableEq, Repr

inductive FailureClass where
  | invalidInput
  | internalError
  | declaredCondition (fault : Fault)
  deriving DecidableEq, Repr

/-- The owning boundary supplies the phase and a verified fault. A type of
    exception alone cannot establish which fault occurred. -/
def classifyError (stage : FailureStage) (outcome : ResultKind) (fault : Fault) :
    Option FailureClass :=
  match fault with
  | .invalidInput =>
    if stage == .validating && outcome == .refused then some .invalidInput else none
  | .grantDenied | .unready | .missing | .conflict | .invalidBasis =>
    if outcome != .succeeded then some (.declaredCondition fault) else none
  | .sourceRead | .validation | .sql | .io | .cleanup | .delivery | .outcomeUnknown | .internalError =>
    if [.failed, .partiallySucceeded, .unknown].contains outcome then some .internalError else none
  | .database failure =>
    if failure.valid && databaseFailureSettlement failure.kind == outcome then some .internalError else none

structure FailureContext where
  owner : Component
  endpoint : String
  exchangeId : String
  scope : Option Scope
  deriving DecidableEq, Repr

structure TraceReceipt where
  context : FailureContext
  traceId : String
  deriving DecidableEq, Repr

def acceptsTrace (expected : FailureContext) (trace : TraceReceipt) : Bool :=
  !expected.exchangeId.isEmpty && expected == trace.context &&
    trace.traceId.length >= 16 && trace.traceId.length <= 64 &&
    trace.traceId.toList.all (fun ch => ch.toNat < 128 && (ch.isAlphanum || ch == '-' || ch == '_'))

structure ErrorEnvelope where
  status : Nat
  code : String
  message : String
  traceId : Option String
  deriving DecidableEq, Repr

structure SharedFailure where
  category : FailureClass
  settlement : ResultKind
  envelope : ErrorEnvelope
  database_failure : Option DatabaseFailure := none
  deriving DecidableEq, Repr

def Reply.error : Reply → Option ExplicitError
  | .succeeded _ => none
  | .refused err | .failed err | .failedWithValue _ err
  | .partiallySucceeded _ err | .unknown err => some err

/-- Normalize the two common errors. Declared conditions retain their own
    contract. A forwarded error keeps its settlement and the source trace. -/
def sharedFailure (spec : Contract) (context : FailureContext) (stage : FailureStage)
    (reply : Reply) (trace : Option TraceReceipt) : Option SharedFailure := do
  if context.owner != spec.owner || context.endpoint != spec.name ||
      context.exchangeId.isEmpty || !acceptsReply spec reply then none else
    let error ← reply.error
    let settlement := replyKind reply
    let category ← classifyError stage settlement error.fault
    match category with
    | .invalidInput =>
      some ⟨category, settlement, ⟨400, "invalid_input", "Invalid input", none⟩, none⟩
    | .internalError =>
      let receipt ← trace
      let database_failure := match error.fault with | .database failure => some failure | _ => none
      if acceptsTrace context receipt then
        some ⟨category, settlement, ⟨500, "internal_error", "Internal error", some receipt.traceId⟩,
          database_failure⟩
      else none
    | .declaredCondition _ => none

def errorResponseBody (error : ErrorEnvelope) : Value :=
  .object [("error", .object ([("status", .integer (Int.ofNat error.status)), ("code", .text error.code), ("message", .text error.message)] ++
    (error.traceId.toList.map fun id => ("trace_id", .text id))))]

structure FailurePresentation where
  httpStatus : Option Nat
  mcpToolError : Bool
  error : ErrorEnvelope
  deriving Repr

def presentFailure (route : Route) (failure : SharedFailure) : FailurePresentation :=
  match route with
  | .http .. | .workbench .. => ⟨some failure.envelope.status, false, failure.envelope⟩
  | .mcp .. => ⟨none, true, failure.envelope⟩
  | _ => ⟨none, false, failure.envelope⟩

theorem everyRoutePreservesError (route : Route) (failure : SharedFailure) :
    (presentFailure route failure).error = failure.envelope := by
  cases route <;> rfl

/-- Each Contract provides a refusal before effects and a failure when the
    owner is unable to settle a valid invocation normally. -/
def declaresCommonErrors (spec : Contract) : Bool :=
  (observedCase spec .refused).any (fun refusal =>
    refusal.faults.contains .invalidInput && refusal.effects.isEmpty) &&
  (observedCase spec .failed).any (fun failed =>
    failed.faults.contains .internalError && failed.effects.isEmpty)

/-- The owner stops invalid requests before effects. After an operational
    error the owner reports the actual settlement and retains its diagnostic. -/
def errorSolution : FailureClass → List Step
  | .invalidInput => [.verifyPreconditions, .returnError]
  | .internalError => [.recordTrace, .preserveConfirmedEffects, .returnError]
  | .declaredCondition _ => [.returnError]

def ComponentContract.onFailure (_component : ComponentContract) : FailureClass → List Step :=
  errorSolution

def EndpointManifest.onFailure (_entry : EndpointManifest) : FailureClass → List Step :=
  errorSolution

def ApiGroupManifest.onFailure (_group : ApiGroupManifest) : FailureClass → List Step :=
  errorSolution

def SeedManifest.onFailure (_seed : SeedManifest) : FailureClass → List Step :=
  errorSolution

end Anechoic.Programmatic.Endpoint
