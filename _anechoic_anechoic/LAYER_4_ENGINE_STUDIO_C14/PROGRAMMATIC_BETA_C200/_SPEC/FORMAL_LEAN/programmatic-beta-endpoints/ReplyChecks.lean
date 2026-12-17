import WorkbenchReplySemantics

namespace Anechoic.Programmatic.Endpoint

structure ExplicitError where
  fault : Fault
  code : String
  message : String
  deriving DecidableEq, Repr

inductive Reply where
  | succeeded (value : Value)
  | refused (error : ExplicitError)
  | failed (error : ExplicitError)
  | failedWithValue (value : Value) (error : ExplicitError)
  | partiallySucceeded (value : Option Value) (error : ExplicitError)
  | unknown (error : ExplicitError)
  deriving Repr

def replyKind : Reply → ResultKind
  | .succeeded _ => .succeeded
  | .refused _ => .refused
  | .failed _ | .failedWithValue .. => .failed
  | .partiallySucceeded _ _ => .partiallySucceeded
  | .unknown _ => .unknown

def Reply.payload : Reply → Option Value
  | .succeeded value | .failedWithValue value _ => some value
  | .partiallySucceeded value _ => value
  | _ => none

def validError (branch : OutcomeCase) (error : ExplicitError) : Bool :=
  !error.code.isEmpty && !error.message.isEmpty &&
    match error.fault with
    | .database failure =>
      failure.valid && error.code == failure.kind.code &&
        databaseFailureSettlement failure.kind == branch.kind && branch.database_failures.contains failure.kind
    | fault => branch.faults.contains fault

def ExplicitError.database (failure : DatabaseFailure) (message : String) : ExplicitError :=
  ⟨.database failure, failure.kind.code, message⟩

def ExplicitError.fields (error : ExplicitError) : Fault × String × String :=
  (error.fault, error.code, error.message)

def partialBodyShape (spec : Contract) : Shape :=
  if spec.owner == .atomLifecycle && spec.name == atom_lifecycle_create_update_atom.name then
    lifecycleReceipt ["create", "edit", "move"]
  else spec.output

def canCarryFailedValue (spec : Contract) : Bool :=
  spec.owner == .workbench ||
    match spec.owner with
    | .apiBackend => ["invoke_tool", "route_workbench"].contains spec.name
    | .mcp => spec.name == "mcp_call_tool"
    | .iweConsole => spec.name == "submit_workspace_action"
    | _ => false

def isCreationCleanupFailure (spec : Contract) (error : ExplicitError) : Bool :=
  isDatabaseCreation spec && error.code == "create_cleanup_failed"

def acceptsReply (spec : Contract) (reply : Reply) : Bool :=
  let kind := replyKind reply
  (observedCase spec kind).any fun branch =>
    match reply with
    | .succeeded value => (confirmedSuccessEffects spec value).isSome &&
        validWorkbenchReplyBody spec kind (some value) none
    | .refused error | .failed error | .unknown error =>
      !isCreationCleanupFailure spec error && validError branch error
    | .failedWithValue value error =>
      if isDatabaseCreation spec then
        isCreationCleanupFailure spec error && error.fault == .io &&
          conforms 32 creationReceiptShape value && validError branch error
      else canCarryFailedValue spec && conforms 32 spec.output value &&
        validError branch error && validWorkbenchReplyBody spec kind (some value) (some error.fields)
    | .partiallySucceeded value error =>
        (!branch.effects.contains .file || value.isSome) &&
        !isCreationCleanupFailure spec error &&
        value.all (conforms 32 (partialBodyShape spec)) && validError branch error &&
        validWorkbenchReplyBody spec kind value (some error.fields)

private def databaseWitness : DatabaseFailureKind → DatabaseFailure
  | .database_unavailable => .database_unavailable ⟨"database", "storage"⟩
  | .table_read_failed => .table_read_failed ⟨"schema", "table"⟩
  | .unexpected_table_structure => .unexpected_table_structure ⟨"schema", "table"⟩ ⟨"expected", "observed"⟩
  | .table_write_failed => .table_write_failed ⟨"schema", "table"⟩ "transaction"
  | .commit_outcome_unknown => .commit_outcome_unknown "transaction"

def declaredErrorWitnesses (branch : OutcomeCase) : List ExplicitError :=
  branch.faults.map (fun fault => ⟨fault, "test_case", "Bounded contract witness"⟩) ++
    branch.database_failures.map (fun kind =>
      ExplicitError.database (databaseWitness kind) "Bounded database failure witness")

def shapeCase (spec : Contract) (branch : OutcomeCase) : Option Reply :=
  let diagnostic := (declaredErrorWitnesses branch).head?
  let embedded := workbenchErrorWitness spec branch.kind |>.map fun (body, fault, code, message) =>
    (body, ExplicitError.mk fault code message)
  match branch.kind with
  | .succeeded => (witness 32 spec.output).map Reply.succeeded
  | .refused => diagnostic.map Reply.refused
  | .failed => (embedded.map fun (body, error) => Reply.failedWithValue body error) <|> diagnostic.map Reply.failed
  | .partiallySucceeded => (embedded.map fun (body, error) => Reply.partiallySucceeded (some body) error) <|>
      (if branch.effects.contains .file then do
        let error ← diagnostic
        let value ← witness 32 (partialBodyShape spec)
        some (.partiallySucceeded (some value) error)
      else diagnostic.map (Reply.partiallySucceeded none))
  | .unknown => diagnostic.map Reply.unknown

def coveredShapeCases (spec : Contract) : Bool :=
  spec.cases.all fun branch => (shapeCase spec branch).any (acceptsReply spec)

example : acceptsReply queryRebuild (.partiallySucceeded none ⟨.sql, "refresh_failed", "Query refused"⟩) =
    true := by decide

example : acceptsReply queryRebuild (.partiallySucceeded none ⟨.sql, "", "Query refused"⟩) =
    false := by decide

example : acceptsReply queryPage (.unknown ⟨.outcomeUnknown, "lost", "Reply unavailable"⟩) =
    false := by decide

example : acceptsReply execute_query (.unknown ⟨.outcomeUnknown, "lost", "Reply unavailable"⟩) =
    true := by decide

end Anechoic.Programmatic.Endpoint
