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
  | .programmaticBeta => "Programmatic Beta"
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

structure Identity where
  key : Component
  label : String
  container : Option Component
  deriving DecidableEq, Repr

def identity (component : Component) : Identity :=
  ⟨component, displayName component, parent component⟩

def topologyAgrees : Bool :=
  components.all fun component =>
    components.all fun child =>
      (children component).contains child == (parent child == some component)

end Anechoic.Programmatic

namespace Anechoic.Programmatic.Endpoint

open Anechoic.Programmatic

inductive EntryKind where
  | endpoint | apiGroup | seed
  deriving DecidableEq, Repr

structure EntryIdentity where
  owner : Component
  name : String
  kind : EntryKind
  deriving DecidableEq, Repr

end Anechoic.Programmatic.Endpoint
