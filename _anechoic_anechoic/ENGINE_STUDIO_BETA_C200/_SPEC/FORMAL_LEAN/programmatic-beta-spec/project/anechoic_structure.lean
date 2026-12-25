import project.anechoic_model

namespace Anechoic.Programmatic

inductive Component where
  | programmaticBeta
  | engineRuntime | dbServer | sourceLoaders | processors
  | tools | apiBackend | mcp | iweConsole
  | anechoicLoader | implementationLoader
  | projectModel | projectStructure | architecture | implementationAnalysis
  | atomProjection | atomLifecycle | componentLifecycle | specBindLifecycle
  | workbench | dbAdapter | fileAdapter
  deriving DecidableEq, Repr

def roots : List Component :=
  [.engineRuntime, .dbServer, .sourceLoaders, .processors, .tools, .apiBackend, .mcp, .iweConsole]

def sharedLibraries : List Component := [.dbAdapter, .fileAdapter]

def children : Component → List Component
  | .programmaticBeta => roots ++ sharedLibraries
  | .sourceLoaders => [.anechoicLoader, .implementationLoader]
  | .processors =>
    [.projectModel, .projectStructure, .architecture, .implementationAnalysis, .atomProjection]
  | .tools => [.atomLifecycle, .componentLifecycle, .specBindLifecycle]
  | .apiBackend => [.workbench]
  | _ => []

def components : List Component :=
  .programmaticBeta :: (children .programmaticBeta ++ roots.flatMap children)

def parent : Component → Option Component
  | .programmaticBeta => none
  | .anechoicLoader | .implementationLoader => some .sourceLoaders
  | .projectModel | .projectStructure | .architecture | .implementationAnalysis | .atomProjection =>
    some .processors
  | .atomLifecycle | .componentLifecycle | .specBindLifecycle => some .tools
  | .workbench => some .apiBackend
  | _ => some .programmaticBeta

def displayName : Component → String
  | .programmaticBeta => "ENGINE_STUDIO_BETA"
  | .engineRuntime => "Engine Runtime"
  | .dbServer => "DB Server"
  | .sourceLoaders => "Source Loaders"
  | .processors => "Processors"
  | .tools => "Tools"
  | .apiBackend => "API Backend"
  | .mcp => "MCP"
  | .iweConsole => "IWE Console"
  | .anechoicLoader => "ANECHOIC Loader"
  | .implementationLoader => "Implementation Loader"
  | .projectModel => "Project Model"
  | .projectStructure => "Project Structure"
  | .architecture => "Architecture"
  | .implementationAnalysis => "Implementation Analysis"
  | .atomProjection => "Atom and Relation Projection"
  | .atomLifecycle => "Atom Revision Lifecycle Tools"
  | .componentLifecycle => "Component Lifecycle"
  | .specBindLifecycle => "Spec Bind Lifecycle"
  | .workbench => "IWE Console Services"
  | .dbAdapter => "DB Adapter"
  | .fileAdapter => "File Adapter"

def componentId : Component → String
  | .programmaticBeta => "C200"
  | .engineRuntime => "C201"
  | .dbServer => "C202"
  | .sourceLoaders => "C203"
  | .processors => "C204"
  | .tools => "C205"
  | .apiBackend => "C206"
  | .mcp => "C207"
  | .iweConsole => "C208"
  | .dbAdapter => "C209"
  | .fileAdapter => "C210"
  | .anechoicLoader => "C211"
  | .implementationLoader => "C212"
  | .projectModel => "C213"
  | .projectStructure => "C214"
  | .architecture => "C215"
  | .implementationAnalysis => "C216"
  | .atomProjection => "C217"
  | .atomLifecycle => "C218"
  | .componentLifecycle => "C219"
  | .specBindLifecycle => "C220"
  | .workbench => "C221"

structure Identity where
  key : Component
  id : String
  label : String
  parentId : String
  deriving DecidableEq, Repr

def identity (component : Component) : Identity :=
  let parentId := ((parent component).map componentId).getD "C00"
  ⟨component, componentId component, displayName component, parentId⟩

def topologyAgrees : Bool :=
  components.all fun component =>
    components.all fun child =>
      (children component).contains child == (parent child == some component)

end Anechoic.Programmatic

namespace Anechoic.Programmatic.Endpoint

open Anechoic.Programmatic

structure EndpointKey where
  owner : Component
  name : String
  deriving DecidableEq, Repr

inductive EndpointFlow where
  | runtime_start_stop
  | background
  | end_user_request
  | service
  deriving DecidableEq, Repr

structure EndpointIdentity where
  owner : Component
  name : String
  flow : Option EndpointFlow := none
  deriving DecidableEq, Repr

def EndpointIdentity.key (endpoint : EndpointIdentity) : EndpointKey :=
  ⟨endpoint.owner, endpoint.name⟩

structure ProjectEndpointSettings where
  require_endpoint_flow : Bool := false

def ProjectEndpointSettings.accepts (settings : ProjectEndpointSettings) (endpoint : EndpointIdentity) : Bool :=
  !settings.require_endpoint_flow || endpoint.flow.isSome

end Anechoic.Programmatic.Endpoint
