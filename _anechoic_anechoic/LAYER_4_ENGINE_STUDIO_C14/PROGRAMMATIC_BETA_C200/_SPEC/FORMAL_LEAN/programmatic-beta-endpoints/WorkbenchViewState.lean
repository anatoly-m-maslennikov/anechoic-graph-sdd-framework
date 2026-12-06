import ReplyChecks

namespace Anechoic.Programmatic.Endpoint

structure WorkspaceViewState where
  id : String
  sql : String
  cursor : Nat
  revision : Nat
  resultId : Option String
  deriving DecidableEq, Repr

structure WorkbenchWorkspaceState where
  project : String
  id : String
  activeViewId : String
  views : List WorkspaceViewState
  deriving DecidableEq, Repr

def workspaceViewInScope (state : WorkbenchWorkspaceState) (project workspace id : String) :
    Option WorkspaceViewState :=
  if project == state.project && workspace == state.id then
    state.views.find? (fun view => view.id == id)
  else none

def updateWorkbenchView (state : WorkbenchWorkspaceState) (project workspace id sql : String)
    (expectedRevision : Nat) (cursor : Option Nat) : Option WorkbenchWorkspaceState := do
  let current ← workspaceViewInScope state project workspace id
  if current.revision != expectedRevision then none
  else
    let edited := { current with
      sql := sql
      cursor := cursor.getD current.cursor
      revision := current.revision + 1 }
    some { state with views := state.views.map (fun view => if view.id == id then edited else view) }


/-- A validated rerun detaches the prior Result from its View. The target ID
    identifies the Result pin to release even if the new query later fails. -/
def beginWorkbenchViewRun (state : WorkbenchWorkspaceState) (project workspace id : String)
    (validated : Bool) : Option (WorkbenchWorkspaceState × Option String) := do
  let current ← workspaceViewInScope state project workspace id
  if !validated then none
  else
    let views := state.views.map fun view => if view.id == id then { view with resultId := none } else view
    some ({ state with views := views }, current.resultId)

structure ViewRunFailureSettlement where
  workspace : WorkbenchWorkspaceState
  clearedResult : Option String
  kind : ResultKind
  error : ExplicitError

/-- A query failure settles the cleared View. Only an actual detachment
    makes this a failure with a confirmed Workspace effect. -/
def settleWorkbenchViewRunFailure (state : WorkbenchWorkspaceState) (project workspace id : String)
    (validated : Bool) (error : ExplicitError) : Option ViewRunFailureSettlement := do
  let (cleared, prior) ← beginWorkbenchViewRun state project workspace id validated
  let kind := if prior.isSome then ResultKind.partiallySucceeded else .failed
  let branch ← observedCase viewRun kind
  if [.sql, .io].contains error.fault && validError branch error then
    some ⟨cleared, prior, kind, error⟩
  else none

structure PersistedViewRemoval where
  workspace : WorkbenchWorkspaceState
  resultToUnpin : Option String
  deriving DecidableEq, Repr

/-- The admitted Workspace write grants one cleanup attempt for the removed View.
    Active View selection is supplied by the owning Workspace policy. -/
def persistedViewRemoval (before : WorkbenchWorkspaceState) (project workspace id active : String) :
    Option PersistedViewRemoval := do
  let removed ← workspaceViewInScope before project workspace id
  let surviving := before.views.filter (fun view => view.id != id)
  if (before.activeViewId != id && active != before.activeViewId) ||
      !(surviving.any (fun view => view.id == active)) then none
  else some ⟨{ before with activeViewId := active, views := surviving }, removed.resultId⟩

structure ViewCleanupFailure where
  code : String
  message : String
  deriving DecidableEq, Repr

inductive ViewUnpinObservation where
  | unnecessary | unpinned (resultId : String) | failed (resultId : String) (error : ViewCleanupFailure)
  deriving DecidableEq, Repr

inductive ViewRemovalSettlement where
  | removed (workspace : WorkbenchWorkspaceState)
  | removedWithCleanupError (workspace : WorkbenchWorkspaceState) (error : ViewCleanupFailure)
  deriving DecidableEq, Repr

def settleWorkbenchViewRemoval (persisted : PersistedViewRemoval) (unpin : ViewUnpinObservation) :
    Option ViewRemovalSettlement :=
  match persisted.resultToUnpin, unpin with
  | none, .unnecessary => some (.removed persisted.workspace)
  | some expected, .unpinned actual =>
    if expected == actual then some (.removed persisted.workspace) else none
  | some expected, .failed actual error =>
    if expected == actual && ["value_error", "workbench_unavailable"].contains error.code &&
        !error.message.isEmpty then some (.removedWithCleanupError persisted.workspace error) else none
  | _, _ => none

def workbenchWorkspaceFixture : WorkbenchWorkspaceState := ⟨"project", "workspace", "first",
  [⟨"first", "SELECT 1", 2, 3, some "result-1"⟩, ⟨"next", "SELECT 2", 4, 5, none⟩]⟩

def removedViewFixture : Option PersistedViewRemoval :=
  persistedViewRemoval workbenchWorkspaceFixture "project" "workspace" "first" "next"

def cleanupFailureFixture : ViewCleanupFailure := ⟨"workbench_unavailable", "Unpin failed"⟩

example : (updateWorkbenchView workbenchWorkspaceFixture "project" "workspace" "first" "unfinished SQL" 3 none
    |>.bind (fun state => workspaceViewInScope state "project" "workspace" "first")) =
    some ⟨"first", "unfinished SQL", 2, 4, some "result-1"⟩ := by decide

example : updateWorkbenchView workbenchWorkspaceFixture "project" "other" "first" "SELECT 3" 3 none
    = none := by decide

example : updateWorkbenchView workbenchWorkspaceFixture "project" "workspace" "first" "SELECT 3" 2 none
    = none := by decide

example : removedViewFixture.bind (fun phase =>
    settleWorkbenchViewRemoval phase (.failed "result-1" cleanupFailureFixture)) =
    some (.removedWithCleanupError ⟨"project", "workspace", "next",
      [⟨"next", "SELECT 2", 4, 5, none⟩]⟩ cleanupFailureFixture) := by decide

example : removedViewFixture.bind (fun phase => settleWorkbenchViewRemoval phase (.unpinned "other"))
    = none := by decide

example : removedViewFixture.bind (fun phase => persistedViewRemoval phase.workspace
    "project" "workspace" "next" "next") = none := by decide

example : removedViewFixture.bind (fun phase => persistedViewRemoval phase.workspace
    "project" "workspace" "first" "next") = none := by decide


example : (beginWorkbenchViewRun workbenchWorkspaceFixture "project" "workspace" "first" true).map
    (fun (next, released) => ((workspaceViewInScope next "project" "workspace" "first").bind
      WorkspaceViewState.resultId, released)) = some (none, some "result-1") := by decide

example : beginWorkbenchViewRun workbenchWorkspaceFixture "project" "workspace" "first" false
    = none := by decide

end Anechoic.Programmatic.Endpoint
