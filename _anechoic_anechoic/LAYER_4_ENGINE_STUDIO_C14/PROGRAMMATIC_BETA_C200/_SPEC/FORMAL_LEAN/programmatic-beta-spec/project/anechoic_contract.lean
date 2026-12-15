import project.anechoic_boundaries
import DatabaseFailure

namespace Anechoic.Programmatic

inductive ContractKind where
  | delegation | runtimeTransition | sqlRequest | loaderCommit | processorCommit
  | fileEffect | httpExchange | snapshotQuery | protocolExchange | browserAction | adapterAccess
  deriving DecidableEq, Repr

def contractKind : Component → ContractKind
  | .programmaticBeta | .sourceLoaders | .tools => .delegation
  | .engineRuntime => .runtimeTransition
  | .dbServer => .sqlRequest
  | .anechoicLoader | .implementationLoader => .loaderCommit
  | .processors | .projectModel | .projectStructure | .architecture
  | .implementationAnalysis | .atomProjection => .processorCommit
  | .atomLifecycle | .componentLifecycle | .specBindLifecycle => .fileEffect
  | .apiBackend => .httpExchange
  | .workbench => .snapshotQuery
  | .mcp => .protocolExchange
  | .iweConsole => .browserAction
  | .dbAdapter | .fileAdapter => .adapterAccess

end Anechoic.Programmatic

namespace Anechoic.Programmatic.Endpoint

open Anechoic.Programmatic

inductive Default where
  | number (value : Nat) | text (value : String) | boolean (value : Bool)
  | nullValue | emptyObject | emptyArray | autoPageSize
  deriving BEq, Repr

structure Input where
  required : List (String × Shape) := []
  optional : List (String × Shape) := []
  defaults : List (String × Default) := []
  deriving BEq, Repr

inductive Route where
  | internal | library | mcp (method : String)
  | http (method path : String) | workbench (operation : String) (directPath : Option String)
  | build
  deriving DecidableEq, Repr

inductive Effect where
  | none | runtime | projectBinding | queue | serving | watcher | staging
  | database | derived | appliedHash | diagnostics | buildRecords | file | result | savedSql
  | workspace | graph | metadata | exportArtifact
  deriving DecidableEq, Repr

inductive ResultKind where
  | succeeded | refused | failed | partiallySucceeded | unknown
  deriving DecidableEq, Repr

def databaseFailureSettlement : DatabaseFailureKind → ResultKind
  | .commit_outcome_unknown => .unknown
  | _ => .failed

inductive Fault where
  | invalidInput | grantDenied | unready | invalidBasis | missing | conflict
  | sourceRead | validation | sql | io | cleanup | delivery | outcomeUnknown | internalError
  | database (failure : DatabaseFailure)
  deriving DecidableEq, Repr

structure OutcomeCase where
  kind : ResultKind
  faults : List Fault := []
  effects : List Effect := []
  database_failures : List DatabaseFailureKind := []
  deriving DecidableEq, Repr

structure SuccessEffectCase where
  output : Shape
  effects : List Effect
  deriving BEq, Repr

structure Contract where
  owner : Component
  name : String
  work : Work
  route : Route
  callers : List Principal
  input : Input
  output : Shape
  cases : List OutcomeCase
  success_effects : List SuccessEffectCase := []
  deriving BEq, Repr

def observedCase (spec : Contract) (kind : ResultKind) : Option OutcomeCase :=
  spec.cases.find? fun outcome => outcome.kind == kind

def success (effects : List Effect := []) : OutcomeCase := ⟨.succeeded, [], effects, []⟩

def refusal (faults : List Fault) : OutcomeCase := ⟨.refused, faults, [], []⟩

def failure (faults : List Fault) : OutcomeCase := ⟨.failed, faults, [], []⟩

def partialResult (faults : List Fault) (effects : List Effect) : OutcomeCase :=
  ⟨.partiallySucceeded, faults, effects, []⟩

def uncertainty : OutcomeCase := ⟨.unknown, [.outcomeUnknown], [], []⟩

def baseRefusal : OutcomeCase := refusal [.invalidInput, .grantDenied, .unready]

def contract (provider : Component) (name : String) (work : Work) (route : Route)
    (callers : List Principal) (input : Input) (output : Shape) (cases : List OutcomeCase) :
    Contract :=
  let admission := if ["discover_tool_metadata", "tool_catalog", "mcp_list_tools", "project_selection", "health"].contains name then
    refusal [.invalidInput, .grantDenied]
  else baseRefusal
  let withInternalError := if cases.any (fun branch => branch.kind == .failed) then
    cases.map fun branch =>
      if branch.kind == .failed then { branch with faults := branch.faults ++ [.internalError] }
      else branch
  else cases ++ [failure [.internalError]]
  ⟨provider, name, work, route, callers, input, output, admission :: withInternalError, []⟩

end Anechoic.Programmatic.Endpoint
