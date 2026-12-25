import ReplyChecks
import CurrentBindings
import CompleteInventory

namespace Anechoic.Programmatic.Endpoint

def sameSet [BEq α] (expected actual : List α) : Bool :=
  expected.length == actual.length &&
  expected.all (fun item => actual.contains item) && actual.all (fun item => expected.contains item)

def apiRoutes : List (String × String) :=
  apiBackendEndpoints.filterMap fun endpoint => match endpoint.route with
  | .http method path => if endpoint.name == "route_workbench" then none else some (method, path)
  | _ => none

def testScope : Scope := ⟨"project-a", "runtime-a", "instance-a"⟩

def runGrant : EndpointGrant :=
  ⟨testScope, .component .apiBackend, .workbench, "query_run"⟩

example : admits queryRun runGrant testScope (.component .apiBackend) .workbench "query_run" = true := by decide
example : admits queryRun runGrant { testScope with instanceId := "other" }
    (.component .apiBackend) .workbench "query_run" = false := by decide
example : admits queryRun runGrant testScope (.component .mcp) .workbench "query_run" = false := by decide
example : admits queryRun runGrant testScope (.component .apiBackend) .workbench "query_page" = false := by decide

example : conforms 32 (inputShape queryRun.input) (.object [("sql", .text "SELECT 1")]) = true := by decide
example : conforms 32 (inputShape queryRun.input)
    (.object [("sql", .text "SELECT 1"), ("save", .boolean true)]) = false := by decide
example : conforms 32 (inputShape queryRunSaved.input)
    (.object [("sql", .text "SELECT 1"), ("save", .boolean true)]) = true := by decide
example : conforms 32 (inputShape queryPage.input)
    (.object [("query_id", .text "result"), ("offset", .boolean true)]) = false := by decide
example : conforms 32 (inputShape queryPage.input)
    (.object [("query_id", .text "result"), ("query_id", .text "other")]) = false := by decide
example : conforms 32 (inputShape queryPage.input)
    (.object [("query_id", .text "result"), ("page_size", .integer 1001)]) = false := by decide
example : runPageSize "auto" "json_matrix" = 1000 := by decide
example : runPageSize "auto" "toon" = 100 := by decide
example : (observedCase queryRebuild .partiallySucceeded).map OutcomeCase.effects = some [.result, .workspace] := by decide
example : (observedCase viewRemove .partiallySucceeded).map OutcomeCase.effects = some [.workspace] := by decide
example : (observedCase execute_query .unknown).map OutcomeCase.effects = some [] := by decide

example :
    let body : Option Value := some (.object [
      ("result", .object [("confirmed_effects", .array [.text "edited-path"])]),
      ("project", .object [("prefix", .text "project-a"), ("instance_id", .text "instance-a")])])
    [invoke_tool, route_workbench, mcp_call_tool, submit_workspace_action].all
      (fun proxy => acceptsReply proxy (.partiallySucceeded body
          ⟨.outcomeUnknown, "outcome_unknown", "Later edit outcome is unknown"⟩) &&
        acceptsReply proxy (.partiallySucceeded body
          ⟨.conflict, "conflict", "Later edit conflicted"⟩)) = true := by decide

def audit : List (String × Bool) := [
  ("Topology and exact Endpoint ownership", topologyAgrees &&
    components.all (fun component => (endpoints component).all (fun entry => entry.owner == component))),
  ("At most fifteen entries in each Workbench API group",
    ([.queries, .workspaces, .savedSql, .queryLogs] : List WorkbenchGroup).all
      (fun group => (entriesOfGroup group).length <= 15)),
  ("Qualified Endpoint names are unique", uniqueNames (allEndpoints.map
    (fun entry => displayName entry.owner ++ "." ++ entry.name))),
  ("Typed request, reply, defaults, grant owner and outcome declarations", allEndpoints.all validContract),
  ("Constructed accepted request and response shape for every Endpoint", allEndpoints.all schemaWitnesses),
  ("One typed reply witness for each declared outcome", allEndpoints.all coveredShapeCases),
  ("Current Workbench operations in both directions", sameSet expectedOperations bindingOperations),
  ("Current dedicated Workbench routes in both directions", sameSet expectedDirectPaths bindingPaths),
  ("Current primary Tool HTTP routes in both directions", sameSet expectedApi apiRoutes),
  ("Two approved Atom lifecycle operations", sameSet expectedAtomTools (atomLifecycleEndpoints.map (·.name))),
  ("Current public Atom lifecycle request keys and create copy alias",
    sameSet expectedCreateFields ((createAtomInput.required ++ createAtomInput.optional).map Prod.fst) &&
    sameSet expectedStatusFields ((changeAtomInput.required ++ changeAtomInput.optional).map Prod.fst))]

def checkInventory : IO Unit := do
  for (label, valid) in audit do
    unless valid do
      for entry in allEndpoints.filter (fun entry => !validContract entry || !schemaWitnesses entry) do
        IO.eprintln s!"Review {displayName entry.owner}.{entry.name}, valid={validContract entry}, witness={schemaWitnesses entry}"
      throw (IO.userError label)
    IO.println s!"PASS {label}"
  let replyCases := allEndpoints.foldl (fun count entry => count + entry.cases.length) 0
  IO.println s!"{allEndpoints.length} qualified Endpoint contracts, {replyCases} declared reply cases, {bindingOperations.length} Current Workbench bindings."

end Anechoic.Programmatic.Endpoint

def main : IO Unit := do
  Anechoic.Programmatic.Endpoint.checkInventory
  Anechoic.Programmatic.Endpoint.checkCompleteInventory
