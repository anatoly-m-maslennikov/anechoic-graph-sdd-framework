import EndpointAdmission
import LoaderContracts
import RuntimeSupervision
import PipelineDataFlow

namespace Anechoic.Programmatic.Endpoint

/-- These are logical call edges. Existing host placement can serve them. -/
structure RequiredCall where
  caller : Component
  provider : Component
  name : String
  deriving Repr

def requiredCalls : List RequiredCall := [
  ⟨.mcp, .apiBackend, "tool_catalog"⟩, ⟨.mcp, .apiBackend, "invoke_tool"⟩,
  ⟨.iweConsole, .apiBackend, "route_workbench"⟩,
  ⟨.apiBackend, .atomLifecycle, "atom_lifecycle_create_update_atom"⟩,
  ⟨.apiBackend, .atomLifecycle, "atom_lifecycle_change_atom_status"⟩,
  ⟨.atomLifecycle, .dbAdapter, "read_sql"⟩,
  ⟨.atomLifecycle, .fileAdapter, "read_file"⟩, ⟨.atomLifecycle, .fileAdapter, "apply_file_effects"⟩,
  ⟨.engineRuntime, .fileAdapter, "open_file_read"⟩, ⟨.engineRuntime, .fileAdapter, "read_file"⟩,
  ⟨.engineRuntime, .fileAdapter, "find_files"⟩,
  ⟨.engineRuntime, .dbAdapter, "provision_database"⟩, ⟨.engineRuntime, .dbAdapter, "open_read"⟩,
  ⟨.dbAdapter, .dbServer, "create_database"⟩, ⟨.dbAdapter, .dbServer, "open_database"⟩,
  ⟨.dbAdapter, .dbServer, "execute_query"⟩,
  ⟨.anechoicLoader, .engineRuntime, "attach_shared_watcher"⟩,
  ⟨.implementationLoader, .engineRuntime, "attach_shared_watcher"⟩,
  ⟨.engineRuntime, .sourceLoaders, "start_loaders"⟩,
  ⟨.engineRuntime, .sourceLoaders, "stop_loaders"⟩,
  ⟨.sourceLoaders, .anechoicLoader, "load_anechoic"⟩,
  ⟨.engineRuntime, .anechoicLoader, "load_anechoic"⟩,
  ⟨.engineRuntime, .implementationLoader, "load_implementation"⟩,
  ⟨.anechoicLoader, .dbAdapter, "write_sql"⟩, ⟨.implementationLoader, .dbAdapter, "write_sql"⟩,
  ⟨.engineRuntime, .processors, "prepare_schema"⟩,
  ⟨.engineRuntime, .projectModel, "build_model"⟩,
  ⟨.apiBackend, .projectModel, "build_model"⟩,
  ⟨.engineRuntime, .projectStructure, "compileStructure"⟩,
  ⟨.engineRuntime, .architecture, "publishToBeGraph"⟩,
  ⟨.engineRuntime, .atomProjection, "publish_atoms_and_relations"⟩,
  ⟨.apiBackend, .workbench, "query_run"⟩, ⟨.apiBackend, .workbench, "query_page"⟩,
  ⟨.apiBackend, .workbench, "workspace_open"⟩, ⟨.apiBackend, .workbench, "workspace_get"⟩,
  ⟨.apiBackend, .workbench, "view_update"⟩, ⟨.apiBackend, .workbench, "view_run"⟩,
  ⟨.apiBackend, .workbench, "view_fetch"⟩,
  ⟨.apiBackend, .engineRuntime, "project_readiness"⟩,
  ⟨.engineRuntime, .dbServer, "health"⟩, ⟨.engineRuntime, .apiBackend, "health"⟩,
  ⟨.engineRuntime, .mcp, "health"⟩,
  ⟨.engineRuntime, .implementationAnalysis, "publish_as_is"⟩,
  ⟨.atomLifecycle, .dbAdapter, "open_read"⟩, ⟨.atomLifecycle, .fileAdapter, "open_file_write"⟩] ++
  ([Component.engineRuntime, .processors, .anechoicLoader, .implementationLoader, .projectModel,
    .projectStructure, .architecture, .implementationAnalysis, .atomProjection, .workbench].flatMap fun caller =>
    [⟨caller, .dbAdapter, "open_write"⟩, ⟨caller, .dbAdapter, "write_sql"⟩]) ++
  ([Component.engineRuntime, .processors, .projectModel, .projectStructure, .architecture,
    .implementationAnalysis, .atomProjection, .workbench].flatMap fun caller =>
    [⟨caller, .dbAdapter, "open_read"⟩, ⟨caller, .dbAdapter, "read_sql"⟩])

def edgeDeclared (edge : RequiredCall) : Bool :=
  (admittedEndpoints.find? (fun endpoint => endpoint.owner == edge.provider && endpoint.name == edge.name)).any fun endpoint =>
    endpoint.callers.contains (.component edge.caller) &&
      permitsComponentEdge edge.caller edge.provider edge.name

example : requiredCalls.all edgeDeclared = true := by decide

/-- C203's call into C211 must be both listed and admitted for this caller. -/
def c203C211LoadEdge : RequiredCall := ⟨.sourceLoaders, .anechoicLoader, "load_anechoic"⟩

def sameCall (edge target : RequiredCall) : Bool :=
  edge.caller == target.caller && edge.provider == target.provider && edge.name == target.name

def requiredAndDeclared (calls : List RequiredCall) (target : RequiredCall) : Bool :=
  calls.any (sameCall · target) && edgeDeclared target

theorem c203C211LoadWired : requiredAndDeclared requiredCalls c203C211LoadEdge = true := by decide

/-- Deleting that one required edge makes the guard fail, even though admission remains. -/
example : requiredAndDeclared (requiredCalls.filter (fun edge => !sameCall edge c203C211LoadEdge))
    c203C211LoadEdge = false := by decide

example : requiredAndDeclared requiredCalls ⟨.engineRuntime, .sourceLoaders, "start_loaders"⟩ &&
    requiredAndDeclared requiredCalls ⟨.engineRuntime, .sourceLoaders, "stop_loaders"⟩ = true := by decide

example :
    let canon : List Component := [.projectModel, .projectStructure, .architecture]
    (pipelineData.filter (fun flow => canon.contains flow.component)).all (fun flow =>
      edgeDeclared ⟨flow.component, .dbAdapter, "open_read"⟩ &&
      edgeDeclared ⟨flow.component, .dbAdapter, "read_sql"⟩ &&
      edgeDeclared ⟨flow.component, .dbAdapter, "open_write"⟩ &&
      edgeDeclared ⟨flow.component, .dbAdapter, "write_sql"⟩ &&
      !permitsComponentEdge flow.component .fileAdapter "open_file_read" &&
      !permitsComponentEdge flow.component .dbServer "execute_query")
    = true := by decide

example : pipelineData.all (fun flow =>
    admittedEndpoints.any (fun endpoint => endpoint.owner == flow.component && endpoint.name == flow.endpoint)) = true := by decide

example : publicTools.length = 10 ∧ fitsRegistry publicTools = true ∧
    (bindToolFrontier publicTools).isSome = true := by decide

example : fitsAdmittedScope (publicTools.filter (·.publicName != "view_run")) = true := by decide

example : !fitsRegistry (publicTools.filter (·.publicName != "view_run")) &&
    !fitsRegistry (publicTools ++ [⟨"query_run", .workbench, ["query_run_saved"], none⟩]) &&
    !fitsRegistry (publicTools ++ [⟨"workspace_list", .workbench, ["workspace_list"], none⟩]) =
      true := by decide

example : (dbServerEndpoints.filter (·.work != .dbServerHealth)).all
    (fun endpoint => endpoint.route == .internal && endpoint.callers == [.component .dbAdapter]) = true := by decide

example : runtimeHealthCalls.all (fun probe =>
    validContract probe && probe.callers.contains (.component .engineRuntime) &&
      permitsComponentEdge .engineRuntime probe.owner probe.name) &&
    !permitsComponentEdge .apiBackend .dbServer "health" &&
    !permitsComponentEdge .apiBackend .mcp "health" &&
    !permitsPrincipal mcp_health .agent &&
    !(endpointContract atom_lifecycle_change_atom_status).callers.contains (.component .engineRuntime) =
      true := by decide

example : parserScope .anechoic = .sourceFormat ∧ parserScope .implementation = .implementationSchema ∧
    loaderIssueRole .anechoic ≠ loaderIssueRole .implementation ∧
    owner .stageAnechoic = .anechoicLoader ∧ owner .stageImplementation = .implementationLoader ∧
    owner .publishAsIsGraph = .implementationAnalysis := by decide

example : (!permitsComponentEdge .mcp .dbServer "execute_query" &&
    !permitsComponentEdge .iweConsole .dbAdapter "read_sql" &&
    !permitsComponentEdge .atomLifecycle .dbAdapter "write_sql") = true := by decide

end Anechoic.Programmatic.Endpoint
