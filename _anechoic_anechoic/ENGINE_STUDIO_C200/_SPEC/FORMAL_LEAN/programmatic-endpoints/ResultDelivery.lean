import SchemaChecks
import StorageContract
import FormalProcessing
import WorkbenchViewState

namespace Anechoic.Programmatic.Endpoint

structure SessionWorkspace where
  sessionId : String
  workspace : WorkbenchWorkspaceState

def endWorkspaceSession (sessionId : String) (openWorkspaces : List SessionWorkspace) :
    List SessionWorkspace :=
  openWorkspaces.filter (·.sessionId != sessionId)

#guard (endWorkspaceSession "closed"
  [⟨"closed", workbenchWorkspaceFixture⟩, ⟨"other", workbenchWorkspaceFixture⟩]).map
    (·.sessionId) == ["other"]

/-- Scope the three result readers without changing their full Studio declarations. -/
def resultReader (spec : Contract) : Bool :=
  spec.owner == .workbench && [queryRun.name, queryPage.name, viewFetch.name].contains spec.name

def deliveryInput (input : Input) : Input :=
  { input with
    optional := input.optional.map fun (name, shape) =>
      match name with
      | "result_delivery" => (name, .literal "inline")
      | "result_format" => (name, .literal "json_matrix")
      | _ => (name, shape)
    defaults := input.defaults.map fun (name, value) =>
      match name with
      | "result_delivery" => (name, .text "inline")
      | "result_format" => (name, .text "json_matrix")
      | "page_size" => (name, .number 100)
      | _ => (name, value) }

def inlinePage (added : List (String × Shape)) : Shape :=
  .record (pageFields ++ added ++ [("rows", .array (.array .json))])
    [("groups", .array (.ref "GridGroup"))]

def endpointContract (spec : Contract) : Contract :=
  if resultReader spec then
    { spec with
      input := deliveryInput spec.input
      output := inlinePage (if spec.name == viewFetch.name then workView else [])
      cases := spec.cases.filter fun branch => branch.kind != .partiallySucceeded }
  else if spec.owner == .atomLifecycle then
    { spec with callers := spec.callers.filter (· != .component .engineRuntime) }
  else processorContract (storageContract spec)

/-- Use these defaults at the admitted call boundary before forwarding the request. -/
def deliveryArguments (spec : Contract) (args : Value) : Value :=
  match resultReader spec, args with
  | true, .object fields =>
    let defaults := [("result_delivery", Value.text "inline"), ("result_format", .text "json_matrix")]
    .object (fields ++ defaults.filter (fun pair => !fields.any (fun supplied => supplied.1 == pair.1)))
  | _, _ => args

inductive ConsolePane where
  | sqlEditor | diagnostics | graphExplorer
  deriving DecidableEq, Repr

def admitsConsolePane (pane : ConsolePane) : Bool :=
  [.sqlEditor, .diagnostics].contains pane

end Anechoic.Programmatic.Endpoint
