import DbServer
import EnabledProjects
import Mcp
import RoutePolicy

namespace Anechoic.Programmatic.Endpoint

inductive RuntimeStartupRead where
  | globalSettings | projectManifestIdentity (root : String)
  deriving DecidableEq, Repr

def runtimeStartupReads (settings : GlobalProjectSettings) : List RuntimeStartupRead :=
  .globalSettings :: (startupProjectRoots settings).map RuntimeStartupRead.projectManifestIdentity

inductive RuntimeDatabaseStart where
  | createAt (path : String) | openAt (path : String)
  deriving DecidableEq, Repr

def runtimeDatabaseStartup (path : String) (databaseExists : Except String Bool) :
    Except String (List RuntimeDatabaseStart) :=
  databaseExists.map fun present =>
    if present then [.openAt path] else [.createAt path, .openAt path]

def runtimeServiceStartup : List Component := [.dbServer, .apiBackend, .mcp]

def runtimeHealthCalls : List Contract := [db_server_health, health, mcp_health]

/-- The startup probe has service scope. Its request carries no Project binding. -/
def admitsRuntimeHealth (caller : Principal) (probe : Contract) : Bool :=
  caller == .component .engineRuntime &&
    runtimeHealthCalls.any (fun endpoint => endpoint.owner == probe.owner && endpoint.name == probe.name) &&
    probe.callers.contains caller && permitsPrincipal probe caller

inductive RuntimeChildEvent where
  | unexpectedExit | requestedStop | healthReply (ready : Bool) | probeError
  deriving DecidableEq, Repr

-- Probe the replacement. A dispatched request keeps its settled or unknown outcome.
-- On shutdown, stop the Project watcher and settle the owned services.
def restartsRuntimeChild (service : Component) (event : RuntimeChildEvent) : Bool :=
  runtimeServiceStartup.contains service && event == .unexpectedExit

example : runtimeStartupReads ⟨["/a", "/b"]⟩ =
    [.globalSettings, .projectManifestIdentity "/a", .projectManifestIdentity "/b"] := by decide

example : runtimeHealthCalls.map Contract.owner = runtimeServiceStartup := by decide

example : runtimeHealthCalls.all (admitsRuntimeHealth (.component .engineRuntime)) &&
    !admitsRuntimeHealth (.component .engineRuntime) execute_query &&
    !admitsRuntimeHealth .agent mcp_health = true := by decide

example : runtimeServiceStartup.all (restartsRuntimeChild · .unexpectedExit) &&
    !restartsRuntimeChild .dbServer (.healthReply false) &&
    !restartsRuntimeChild .apiBackend .probeError &&
    !restartsRuntimeChild .mcp .requestedStop &&
    !restartsRuntimeChild .atomLifecycle .unexpectedExit = true := by decide

end Anechoic.Programmatic.Endpoint
