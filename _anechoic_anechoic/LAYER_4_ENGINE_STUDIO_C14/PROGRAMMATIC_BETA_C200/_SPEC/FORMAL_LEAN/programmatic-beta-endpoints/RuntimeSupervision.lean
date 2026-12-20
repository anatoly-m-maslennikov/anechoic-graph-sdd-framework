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

inductive RuntimeServiceStatus where
  | ready | unavailable | stopped
  deriving DecidableEq, Repr

/-- A service exit updates its reported status. An operator starts the service again. -/
def reportRuntimeChild (service : Component) (event : RuntimeChildEvent) : Option RuntimeServiceStatus :=
  if !runtimeServiceStartup.contains service then none
  else some (match event with
    | .unexpectedExit | .healthReply false | .probeError => .unavailable
    | .requestedStop => .stopped
    | .healthReply true => .ready)

example : runtimeStartupReads ⟨["/a", "/b"]⟩ =
    [.globalSettings, .projectManifestIdentity "/a", .projectManifestIdentity "/b"] := by decide

example : runtimeHealthCalls.map Contract.owner = runtimeServiceStartup := by decide

example : runtimeHealthCalls.all (admitsRuntimeHealth (.component .engineRuntime)) &&
    !admitsRuntimeHealth (.component .engineRuntime) execute_query &&
    !admitsRuntimeHealth .agent mcp_health = true := by decide

example : runtimeServiceStartup.all (fun service =>
    reportRuntimeChild service .unexpectedExit == some .unavailable) &&
    reportRuntimeChild .dbServer (.healthReply false) == some .unavailable &&
    reportRuntimeChild .apiBackend .probeError == some .unavailable &&
    reportRuntimeChild .mcp .requestedStop == some .stopped &&
    reportRuntimeChild .mcp (.healthReply true) == some .ready &&
    (reportRuntimeChild .atomLifecycle .unexpectedExit).isNone = true := by decide

end Anechoic.Programmatic.Endpoint
