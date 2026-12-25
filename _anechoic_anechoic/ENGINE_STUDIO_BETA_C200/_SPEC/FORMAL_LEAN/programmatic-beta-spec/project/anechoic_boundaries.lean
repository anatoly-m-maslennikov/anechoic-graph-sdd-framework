import project.anechoic_structure

namespace Anechoic.Programmatic

inductive Work where
  | admitProject | superviseRuntime | sharedWatcher | ownQueues | hotReloadManifest
  | createDatabase | openDatabase | executeSql | dbServerHealth
  | manageSourceLoaders | stageAnechoic | stageImplementation
  | setupSchema | manageRetention | publishProjectManifest | hashFormalSections
  | compileModelAndTemplates | compileStructure | publishToBeGraph
  | publishAsIsGraph | checkSpecBindings | publishAtomsAndRelations | publishAudits
  | atomLifecycle | componentLifecycle | specBindLifecycle
  | serveToolCatalog | discoverToolMetadata | dispatchHttp | exportOpenApi
  | workspace | queryRun | queryPage | queryCheck | savedViews | explicitRebuild | retainedResults
  | serveMcp | renderConsole | adaptDatabase | adaptFiles
  deriving DecidableEq, Repr

def owner : Work → Component
  | .admitProject | .superviseRuntime | .sharedWatcher | .ownQueues | .hotReloadManifest => .engineRuntime
  | .createDatabase | .openDatabase | .executeSql | .dbServerHealth => .dbServer
  | .manageSourceLoaders => .sourceLoaders
  | .stageAnechoic => .anechoicLoader
  | .stageImplementation => .implementationLoader
  | .setupSchema | .manageRetention | .publishProjectManifest | .hashFormalSections => .processors
  | .compileModelAndTemplates => .projectModel
  | .compileStructure => .projectStructure
  | .publishToBeGraph => .architecture
  | .publishAsIsGraph | .checkSpecBindings => .implementationAnalysis
  | .publishAtomsAndRelations | .publishAudits => .atomProjection
  | .atomLifecycle => .atomLifecycle
  | .componentLifecycle => .componentLifecycle
  | .specBindLifecycle => .specBindLifecycle
  | .serveToolCatalog | .discoverToolMetadata | .dispatchHttp | .exportOpenApi => .apiBackend
  | .workspace | .queryRun | .queryPage | .queryCheck | .savedViews | .explicitRebuild | .retainedResults =>
    .workbench
  | .serveMcp => .mcp
  | .renderConsole => .iweConsole
  | .adaptDatabase => .dbAdapter
  | .adaptFiles => .fileAdapter

def permitsWork (component : Component) (work : Work) : Bool :=
  owner work == component

inductive Mode where
  | ro | rw
  deriving DecidableEq, Repr

inductive Access where
  | dbRead | dbWrite | dbProvision | fileFind | fileRead | fileCreate | fileEdit | fileMove
  deriving DecidableEq, Repr

def adapterFor : Access → Component
  | .dbRead | .dbWrite | .dbProvision => .dbAdapter
  | _ => .fileAdapter

def permitsMode (mode : Mode) (access : Access) : Bool :=
  match access with
  | .dbRead | .fileFind | .fileRead => true
  | _ => mode == .rw

def permitsCaller (component : Component) (access : Access) : Bool :=
  match access with
  | .dbRead =>
    [.engineRuntime, .processors, .anechoicLoader, .implementationLoader, .projectModel,
     .projectStructure, .architecture, .implementationAnalysis, .atomProjection,
     .apiBackend, .workbench, .atomLifecycle].contains component
  | .dbWrite =>
    [.engineRuntime, .processors, .anechoicLoader, .implementationLoader, .projectModel, .projectStructure,
     .architecture, .implementationAnalysis, .atomProjection, .workbench].contains component
  | .dbProvision => component == .engineRuntime
  | .fileFind | .fileRead =>
    [.engineRuntime, .anechoicLoader, .implementationLoader,
     .atomLifecycle, .componentLifecycle, .specBindLifecycle].contains component
  | .fileCreate | .fileEdit | .fileMove =>
    [.atomLifecycle, .componentLifecycle, .specBindLifecycle].contains component

structure AccessScope where
  project : String
  runtime : String
  instanceId : String
  caller : Component
  target : String
  operation : String
  deriving DecidableEq, Repr

structure AccessRequest where
  scope : AccessScope
  through : Component
  action : Access
  deriving DecidableEq, Repr

structure Grant where
  scope : AccessScope
  through : Component
  action : Access
  mode : Mode
  deriving DecidableEq, Repr

def admits (grant : Grant) (request : AccessRequest) : Bool :=
  request.scope == grant.scope && request.through == grant.through &&
  request.action == grant.action && request.through == adapterFor request.action &&
  permitsCaller request.scope.caller request.action && permitsMode grant.mode request.action

inductive DiscoveryEffect where
  | readAdmittedProject | readToolDescriptor | startKernel | writeProjectDb
  | startWatcher | dispatchAnalysis
  deriving DecidableEq, Repr

def permitsDiscovery : DiscoveryEffect → Bool
  | .readAdmittedProject | .readToolDescriptor => true
  | _ => false

def publicToolProvider : Component → Option Component
  | .mcp | .iweConsole => some .apiBackend
  | _ => none

end Anechoic.Programmatic

namespace Anechoic.Programmatic.Endpoint

open Anechoic.Programmatic

inductive Principal where
  | component (component : Component) | operator | agent | build
  deriving DecidableEq, Repr

structure Scope where
  project : String
  runtime : String
  instanceId : String
  deriving DecidableEq, Repr

structure EndpointGrant where
  scope : Scope
  caller : Principal
  provider : Component
  endpoint : String
  deriving DecidableEq, Repr

end Anechoic.Programmatic.Endpoint
