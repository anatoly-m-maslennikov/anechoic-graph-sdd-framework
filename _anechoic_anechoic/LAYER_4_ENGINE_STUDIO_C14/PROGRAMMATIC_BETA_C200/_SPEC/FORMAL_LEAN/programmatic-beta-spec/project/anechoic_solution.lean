import project.anechoic_contract

namespace Anechoic.Programmatic

inductive Language where
  | python | rust
  deriving DecidableEq, Repr

inductive Lifetime where
  | delegated | supervised | continuousAfterStart | onDemand | library | browser
  deriving DecidableEq, Repr

def lifetime : Component → Lifetime
  | .programmaticBeta | .sourceLoaders | .processors | .tools | .workbench => .delegated
  | .anechoicLoader | .implementationLoader => .continuousAfterStart
  | .engineRuntime | .dbServer | .apiBackend | .mcp => .supervised
  | .dbAdapter | .fileAdapter => .library
  | .iweConsole => .browser
  | _ => .onDemand

def implementationLanguage : Component → Option Language
  | .dbServer | .anechoicLoader | .implementationLoader => some .rust
  | .programmaticBeta | .sourceLoaders | .processors | .tools | .iweConsole => none
  | _ => some .python

inductive ProcessLifetime where
  | long_lived | short_lived
  deriving DecidableEq, Repr

inductive StartupTarget where
  | component (owner : Component)
  | watcher

-- Process lifetime classifies the execution when a process is used.
def process_lifetime : StartupTarget → Option ProcessLifetime
  | .watcher => some .long_lived
  | .component component =>
    match lifetime component with
    | .supervised => some .long_lived
    | .continuousAfterStart | .onDemand => some .short_lived
    | _ => none

structure Solution where
  language : Option Language
  lifetime : Lifetime
  process_lifetime : Option ProcessLifetime
  delegates : List Component
  deriving DecidableEq, Repr

end Anechoic.Programmatic

namespace Anechoic.Programmatic.Endpoint

inductive Step where
  | bindProject | bindExactScope | useInstalledSettings | checkAdmittedGrant
  | supervise | manageQueue | loadShippedModel | resolveActiveBasis | checkReceipts
  | subscribeWatcher | captureFiles | parseSource | parseImplementation | commitStaging
  | readStaged | validateInputs | buildOutput | inspectOutput | loadTables | commitAppliedHashes
  | recordBuildOutcome
  | lookUpFiles | readLifecycleBasis | planFileEffects | verifyPreconditions | applyFileEffects | confirmReadBack
  | createDb | openDb | executeSql | settleSql | bindDatabaseHandle | dispatchSql
  | readMetadata | useToolRegistry | dispatchToOwner | settleOwnerReply | exportOpenApi
  | readDataSnapshot | readRetainedResult | manageResult | readWorkspace | writeWorkspace
  | clearPreviousResult | saveSql | readSavedSql | readQueryLog | rebuildNamedData
  | renderConsole | forwardHttp
  | recordTrace | preserveConfirmedEffects | returnError
  deriving DecidableEq, Repr

structure EndpointDeclaration where
  declaration : Contract
  purpose : String
  solution : List Step
  deriving BEq, Repr

def EndpointDeclaration.identity (entry : EndpointDeclaration) : EntryIdentity :=
  ⟨entry.declaration.owner, entry.declaration.name, .endpoint⟩

end Anechoic.Programmatic.Endpoint
