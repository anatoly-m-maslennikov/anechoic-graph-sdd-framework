import EngineRuntime
import DbServer
import AnechoicLoader
import ImplementationLoader
import Processors
import ProjectModel
import ProjectStructure
import Architecture
import ImplementationAnalysis
import AtomProjection
import AtomLifecycle
import ComponentLifecycle
import SpecBindLifecycle
import ApiBackend
import WorkbenchWorkspace
import Mcp
import IweConsole
import DbAdapter
import FileAdapter

namespace Anechoic.Programmatic.Endpoint

def workbenchEndpoints : List Contract := workbenchQueryEndpoints ++ workbenchWorkspaceEndpoints

inductive WorkbenchGroup where
  | queries | workspaces | savedSql | queryLogs
  deriving DecidableEq, Repr

def workbenchGroup (entry : Contract) : WorkbenchGroup :=
  match entry.work with
  | .workspace => .workspaces
  | .savedViews => .savedSql
  | .retainedResults => .queryLogs
  | _ => .queries

def entriesOfGroup (group : WorkbenchGroup) : List Contract :=
  workbenchEndpoints.filter (fun entry => workbenchGroup entry == group)

def endpoints : Component → List Contract
  | .programmaticBeta | .tools => []
  | .sourceLoaders => [start_loaders, stop_loaders]
  | .engineRuntime => engineRuntimeEndpoints
  | .dbServer => dbServerEndpoints
  | .processors => processorsEndpoints
  | .anechoicLoader => anechoicLoaderEndpoints
  | .implementationLoader => implementationLoaderEndpoints
  | .projectModel => projectModelEndpoints
  | .projectStructure => projectStructureEndpoints
  | .architecture => architectureEndpoints
  | .implementationAnalysis => implementationAnalysisEndpoints
  | .atomProjection => atomProjectionEndpoints
  | .atomLifecycle => atomLifecycleEndpoints
  | .componentLifecycle => componentLifecycleEndpoints
  | .specBindLifecycle => specBindLifecycleEndpoints
  | .apiBackend => apiBackendEndpoints
  | .workbench => workbenchEndpoints
  | .mcp => mcpEndpoints
  | .iweConsole => iweConsoleEndpoints
  | .dbAdapter => dbAdapterEndpoints
  | .fileAdapter => fileAdapterEndpoints

def allEndpoints : List Contract := components.flatMap endpoints

def findEndpoint (component : Component) (name : String) : Option Contract :=
  (endpoints component).find? (fun entry => entry.name == name)

def bindingOperations : List String :=
  (workbenchEndpoints.filterMap fun entry => match entry.route with
    | .workbench operation _ => some operation
    | _ => none).eraseDups

def bindingPaths : List (String × String) :=
  (workbenchEndpoints.filterMap fun entry => match entry.route with
    | .workbench operation (some path) => some (path, operation)
    | _ => none).eraseDups

end Anechoic.Programmatic.Endpoint
