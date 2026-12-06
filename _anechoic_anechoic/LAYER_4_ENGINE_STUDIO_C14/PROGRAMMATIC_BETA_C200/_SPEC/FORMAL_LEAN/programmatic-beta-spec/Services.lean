import Processing

namespace Anechoic.Programmatic

inductive GraphWork where
  | asIs | toBe | specBind | comparison
  deriving DecidableEq, Repr

inductive GraphInput where
  | implementation (path : String)
  | model (key : String) | structurePart (key : String)
  | architecture (key : String) | specBind (key : String)
  deriving DecidableEq, Repr

structure GraphKey where
  work : GraphWork
  recordId : String
  deriving DecidableEq, Repr

/-- The input list includes upstream dependencies reached through other graph records. -/
structure GraphCoverage where
  key : GraphKey
  inputs : List GraphInput
  deriving DecidableEq, Repr

structure GraphChange where
  inputs : List GraphInput := []
  previous : List GraphCoverage := []
  current : List GraphCoverage := []
  deriving DecidableEq, Repr

def affectedGraphKeys (change : GraphChange) : List GraphKey :=
  let candidates := ((change.previous ++ change.current).map GraphCoverage.key).eraseDups
  candidates.filter fun key =>
    match change.previous.find? (·.key == key), change.current.find? (·.key == key) with
    | some prior, some current =>
      prior.inputs.any (fun input => !current.inputs.contains input || change.inputs.contains input) ||
        current.inputs.any (fun input => !prior.inputs.contains input)
    | _, _ => true

def graphWorkNeeded (change : GraphChange) : List GraphWork :=
  ((affectedGraphKeys change).map GraphKey.work).eraseDups

inductive FileObservation where
  | present (digest : String) | absent
  deriving DecidableEq, Repr

structure FileEffect where
  path : String
  observation : FileObservation
  deriving DecidableEq, Repr

inductive FileOutcome where
  | verified (effects : List FileEffect) | failed (error : String) | unknown (error : String)
  deriving DecidableEq, Repr

structure FileEditReceipt where
  readBack : Option (List FileEffect)
  outcome : FileOutcome
  deriving DecidableEq, Repr

def confirmsEdit (receipt : FileEditReceipt) : Bool :=
  match receipt.outcome with
  | .verified effects => !effects.isEmpty && receipt.readBack == some effects
  | _ => false

inductive IndexTrigger where
  | sharedWatcher | toolReply
  deriving DecidableEq, Repr

def triggersIndex (trigger : IndexTrigger) : Bool := trigger == .sharedWatcher

structure RetainedResult where
  id : String
  originalRun : String
  dataPin : String
  deriving DecidableEq, Repr

structure SavedView where
  id : String
  resultId : String
  deriving DecidableEq, Repr

structure WorkbenchState where
  dataPin : String
  results : List RetainedResult
  views : List SavedView
  deriving DecidableEq, Repr

def sourceRefresh (state : WorkbenchState) (dataPin : String) : WorkbenchState :=
  { state with dataPin := dataPin }

def pageSnapshot (state : WorkbenchState) (resultId : String) : Option RetainedResult :=
  state.results.find? (fun result => result.id == resultId)

inductive ResultRefresh where
  | replaced (result : RetainedResult) | failed (error : String)
  deriving DecidableEq, Repr

inductive RebuildOutcome where
  | succeeded (state : WorkbenchState) | failed (state : WorkbenchState) (error : String)
  deriving DecidableEq, Repr

def settleResultRefresh (state : WorkbenchState) (priorId : String)
    (refresh : ResultRefresh) : RebuildOutcome :=
  match refresh with
  | .failed error => .failed state error
  | .replaced replacement =>
    if replacement.dataPin != state.dataPin ||
        !(state.results.any fun result => result.id == priorId) ||
        (state.results.any fun result => result.id == replacement.id) then
      .failed state "Invalid Result replacement"
    else
      .succeeded { state with
        results := state.results.map fun result =>
          if result.id == priorId then replacement else result
        views := state.views.map fun view =>
          if view.resultId == priorId then { view with resultId := replacement.id } else view }

inductive RetiredSurface where
  | offlineProjectModel | browserCodex | embeddedMcpConsole | consoleSnapshotCli | projectReleaseCommands
  deriving DecidableEq, Repr

def admitsRetiredSurface (_ : RetiredSurface) : Bool := false

end Anechoic.Programmatic
