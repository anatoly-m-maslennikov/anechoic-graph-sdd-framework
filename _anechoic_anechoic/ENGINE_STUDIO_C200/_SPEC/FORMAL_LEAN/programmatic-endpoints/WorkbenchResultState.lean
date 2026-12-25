import WorkbenchWorkspace

namespace Anechoic.Programmatic.Endpoint

structure WorkbenchResultState where
  scope : Scope
  retained : WorkbenchState
  deriving DecidableEq, Repr

def readWorkbenchPage (state : WorkbenchResultState) (scope : Scope) (id : String) :
    Option RetainedResult :=
  if scope == state.scope then pageSnapshot state.retained id else none

structure WorkbenchRunBasis where
  scope : Scope
  run : String
  dataPin : String
  deriving DecidableEq, Repr

def captureWorkbenchRun (state : WorkbenchResultState) (scope : Scope) (run : String) :
    Option WorkbenchRunBasis :=
  if scope == state.scope && !run.isEmpty then some ⟨scope, run, state.retained.dataPin⟩ else none

/-- Workbench retains the data generation captured at Run admission. A refresh
    before materialization settles cannot change that provenance. -/
def retainWorkbenchRun (state : WorkbenchResultState) (basis : WorkbenchRunBasis) (id : String) :
    Option WorkbenchResultState :=
  if basis.scope != state.scope || id.isEmpty || basis.run.isEmpty ||
      state.retained.results.any (fun item => item.id == id || item.originalRun == basis.run) then none
  else some { state with retained := { state.retained with
    results := state.retained.results ++ [⟨id, basis.run, basis.dataPin⟩] } }

def publishedWorkbenchData (state : WorkbenchResultState) (dataPin : String) :
    WorkbenchResultState :=
  { state with retained := sourceRefresh state.retained dataPin }

def workbenchCheckState (state : WorkbenchResultState) : WorkbenchResultState := state

theorem publishedDataPreservesPage (state : WorkbenchResultState) (scope : Scope) (pin id : String) :
    readWorkbenchPage (publishedWorkbenchData state pin) scope id = readWorkbenchPage state scope id := rfl

def resultTestScope : Scope := ⟨"project-a", "runtime-a", "instance-a"⟩

def retainedTestState : WorkbenchResultState := ⟨resultTestScope, ⟨"data-1",
  [⟨"result-1", "run-1", "data-1"⟩], [⟨"view-1", "result-1"⟩]⟩⟩

def newRunOnPublishedData : Option WorkbenchResultState := do
  let published := publishedWorkbenchData retainedTestState "data-2"
  let basis ← captureWorkbenchRun published resultTestScope "run-2"
  retainWorkbenchRun (publishedWorkbenchData published "data-3") basis "result-2"

example : (newRunOnPublishedData.bind (fun state => readWorkbenchPage state resultTestScope "result-2"))
    = some ⟨"result-2", "run-2", "data-2"⟩ := by decide

example : (newRunOnPublishedData.bind (fun state => readWorkbenchPage state resultTestScope "result-1"))
    = some ⟨"result-1", "run-1", "data-1"⟩ := by decide

example : readWorkbenchPage retainedTestState { resultTestScope with project := "project-b" } "result-1"
    = none := by decide

example : readWorkbenchPage retainedTestState { resultTestScope with instanceId := "new-instance" } "result-1"
    = none := by decide

example : retainWorkbenchRun retainedTestState ⟨resultTestScope, "run-2", "data-1"⟩ "result-1" = none := by decide

example : retainWorkbenchRun retainedTestState ⟨resultTestScope, "run-1", "data-1"⟩ "result-2" = none := by decide

example : retainWorkbenchRun retainedTestState
    ⟨{ resultTestScope with instanceId := "other" }, "run-2", "data-1"⟩ "result-2" = none := by decide

example : workbenchCheckState retainedTestState = retainedTestState := by decide

end Anechoic.Programmatic.Endpoint
