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
  | starting | ready | unavailable | stopped
  deriving DecidableEq, Repr

structure RuntimeChild where
  service : Component
  launchId : String
  status : RuntimeServiceStatus
  deriving DecidableEq, Repr

/-- Only events correlated with the current launch can change its status. -/
def reportRuntimeChild (child : RuntimeChild) (service : Component) (launchId : String)
    (event : RuntimeChildEvent) : Option RuntimeServiceStatus :=
  if !runtimeServiceStartup.contains service || child.service != service ||
      launchId.trimAscii.isEmpty || child.launchId != launchId || child.status == .stopped then none
  else match event with
    | .unexpectedExit | .healthReply false | .probeError => some .unavailable
    | .requestedStop => some .stopped
    | .healthReply true =>
      if child.status == .starting || child.status == .ready then some .ready else none

example : runtimeStartupReads ⟨["/a", "/b"]⟩ =
    [.globalSettings, .projectManifestIdentity "/a", .projectManifestIdentity "/b"] := by decide

example : runtimeHealthCalls.map Contract.owner = runtimeServiceStartup := by decide

example : runtimeHealthCalls.all (admitsRuntimeHealth (.component .engineRuntime)) &&
    !admitsRuntimeHealth (.component .engineRuntime) execute_query &&
    !admitsRuntimeHealth .agent mcp_health = true := by decide

#guard runtimeServiceStartup.all (fun service =>
    reportRuntimeChild ⟨service, "current", .ready⟩ service "current" .unexpectedExit == some .unavailable) &&
    reportRuntimeChild ⟨.mcp, "current", .ready⟩ .mcp "current" .requestedStop == some .stopped

#guard
    let probe := RuntimeChildEvent.healthReply true
    reportRuntimeChild ⟨.mcp, "current", .starting⟩ .mcp "current" probe == some .ready &&
    (reportRuntimeChild ⟨.mcp, "current", .starting⟩ .mcp "old" probe).isNone &&
    (reportRuntimeChild ⟨.mcp, "current", .unavailable⟩ .mcp "current" probe).isNone &&
    (reportRuntimeChild ⟨.mcp, "current", .stopped⟩ .mcp "current" probe).isNone &&
    (reportRuntimeChild ⟨.apiBackend, "current", .starting⟩ .mcp "current" probe).isNone

end Anechoic.Programmatic.Endpoint
