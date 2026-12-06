import WorkbenchViewState

namespace Anechoic.Programmatic.Endpoint

def replyWitness (spec : Contract) (kind : ResultKind) : Option Reply := do
  let branch ← observedCase spec kind
  shapeCase spec branch

def witnessedValue (spec : Contract) (kind : ResultKind) : Option Value :=
  match kind with
  | .succeeded => witness 32 spec.output
  | _ => (workbenchErrorWitness spec kind).map (·.1)

def addWorkbenchField (body : Value) (name : String) (value : Value) : Value :=
  match body with
  | .object fields => .object (fields ++ [(name, value)])
  | _ => body

def replaceWorkbenchField (body : Value) (name : String) (value : Value) : Value :=
  match body with
  | .object fields => .object (fields.map (fun field => if field.1 == name then (name, value) else field))
  | _ => body

example : replyWitness viewRun .failed |>.any (acceptsReply viewRun) := by decide

example : replyWitness viewRunSaved .failed |>.any (acceptsReply viewRunSaved) := by decide

example : (witnessedValue viewRun .failed).any (fun body =>
    acceptsReply viewRun (.succeeded body)) = false := by decide

example : (witnessedValue viewRun .failed).any (fun body =>
    conforms 32 viewRun.output (replaceWorkbenchField body "query_id" (.text "stale-result"))) = false := by decide

example : [viewRun, viewRunSaved].all (fun spec =>
    (replyWitness spec .partiallySucceeded).any (acceptsReply spec)) = true := by decide

example :
    let error : ExplicitError := ⟨.sql, "statement_failed", "SQL failed"⟩
    let failed := fun id admitted =>
      settleWorkbenchViewRunFailure workbenchWorkspaceFixture "project" "workspace" id admitted error
    (failed "first" true).map (fun settlement =>
      (settlement.kind, settlement.clearedResult,
        (workspaceViewInScope settlement.workspace "project" "workspace" "first").bind WorkspaceViewState.resultId)) =
      some (.partiallySucceeded, some "result-1", none) ∧
    (failed "next" true).map (fun settlement =>
      (settlement.kind, settlement.clearedResult, settlement.workspace)) =
      some (.failed, none, workbenchWorkspaceFixture) ∧
    (failed "first" false).isNone = true := by decide

example : acceptsReply viewRun (.partiallySucceeded none ⟨.sql, "query_failed", "SQL failed"⟩) = false := by decide

example : acceptsReply queryRun (.failed ⟨.delivery, "conversion_failed", "First page conversion failed"⟩) &&
    acceptsReply queryRunSaved (.failed ⟨.delivery, "conversion_failed", "First page conversion failed"⟩) := by decide

example : (replyWitness queryPage .partiallySucceeded).any (acceptsReply queryPage) := by decide

example : (replyWitness viewFetch .partiallySucceeded).any (acceptsReply viewFetch) := by decide

example : (witnessedValue queryPage .partiallySucceeded).any (fun body =>
    acceptsReply queryPage (.succeeded body)) = false := by decide

example : (witnessedValue queryRunSaved .partiallySucceeded).any (fun body =>
    conforms 32 queryRunSaved.output (addWorkbenchField body "export_error" (.text "second error"))) =
    false := by decide

example : (witnessedValue queryRunSaved .succeeded).any (fun body =>
    acceptsReply queryRun (.succeeded body)) = false := by decide

example : (witnessedValue queryCheck .succeeded).any (fun body =>
    conforms 32 queryCheck.output (addWorkbenchField body "rows" (.array []))) = false := by decide

example : (witnessedValue viewCheck .succeeded).any (fun body =>
    conforms 32 viewCheck.output (addWorkbenchField body "saved_query_id" (.text "saved"))) = false := by decide

example : (replyWitness viewRemove .partiallySucceeded).any (acceptsReply viewRemove) := by decide

example : acceptsReply viewRemove (.partiallySucceeded none ⟨.cleanup, "value_error", "Unpin failed"⟩) =
    false := by decide

example : (witnessedValue viewRemove .partiallySucceeded).any (fun body =>
    acceptsReply viewRemove (.succeeded body)) = false := by decide

example : (witnessedValue viewRemove .partiallySucceeded).any (fun body =>
    acceptsReply viewRemove (.partiallySucceeded (some body) ⟨.cleanup, "workbench_unavailable", "different"⟩)) =
    false := by decide

example : (witnessedValue viewRemove .succeeded).any (fun body =>
    acceptsReply viewRemove (.succeeded (replaceWorkbenchField body "active_view_id" (.text "missing")))) =
    false := by decide

end Anechoic.Programmatic.Endpoint
