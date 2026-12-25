import ReleaseCandidateRouting
import ServiceRoutingChecks

namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

open FormalSpec

private def context (endpoint : String) : BackendContext :=
  ⟨servingProject, publicAccess .mcp endpoint, { toolRegistry .mcp with tools := publicTools }⟩

private def request : InvokeRequest := ⟨⟨some "/a", "instance-a"⟩, { modelRequest with
  name := queryRun.name, arguments := .object [("sql", .text "SELECT 1")] }⟩

private def grant : EndpointGrant := ⟨sharedProject.scope, .component .apiBackend, .workbench, queryRun.name⟩

#guard match readCatalog (context "tool_catalog") request.target "trace" with
  | .ok (project, tools) => project == sharedProject.receipt && complete tools
  | _ => false

#guard (selectQuery (context "invoke_tool") request grant).any fun selected =>
  selected.owner.owner == .workbench && selected.request.exchangeId == request.request.exchangeId &&
  workbenchText selected.request.arguments "result_format" == some "json_matrix"

#guard (selectQuery (context "invoke_tool") request { grant with provider := .atomLifecycle }).isNone
#guard (selectQuery (context "invoke_tool") { request with target := ⟨some "/other", "instance-a"⟩ } grant).isNone
#guard (selectQuery (context "invoke_tool") { request with target := ⟨some "/a", "other"⟩ } grant).isNone
#guard (selectQuery (context "invoke_tool") { request with request := { request.request with
  arguments := .object [("sql", .text "SELECT 1"), ("save", .boolean true)] } } grant).isNone

#guard let ctx := context "invoke_tool";
  (selectQuery { ctx with runtime := { ctx.runtime with foreground := none } } request grant).isNone

private def pinned : WorkbenchRunBasis := ⟨sharedProject.scope, request.request.exchangeId, "data-1"⟩

private def failedQuery (exchange : String) : QueryOwnerEnvelope :=
  ⟨.workbench, queryRun.name, sharedProject.receipt, sharedProject.scope, exchange,
   .ok ⟨sharedProject.scope, exchange, ⟨.failed ⟨.sql, "query_failed", "Query failed"⟩, by decide⟩⟩⟩

#guard match forwardQuery (context "invoke_tool") request grant pinned
    (fun selected => .received (failedQuery selected.request.exchangeId)) "trace" with
  | .terminal response => replyKind response.reply == .failed
  | _ => false

#guard match forwardQuery (context "invoke_tool") request grant pinned
    (fun _ => .received (failedQuery "foreign-exchange")) "trace" with
  | .failed (.internal_error (.outcome_unknown "exchange-a") "trace") => true
  | _ => false

#guard (witness 32 ReleaseQuery.admittedQuery.output).any fun raw =>
  let payload := match raw with
    | .object fields => .object (("query_id", .text "release-result") :: fields.filter (fun f => f.1 != "query_id"))
    | other => other
  if valid : acceptsReply ReleaseQuery.admittedQuery (.succeeded payload) then
    let outcome : ReleaseQuery.QueryOutcome := ⟨sharedProject.scope, pinned.run, ⟨.succeeded payload, valid⟩⟩
    let envelope : QueryOwnerEnvelope := ⟨.workbench, queryRun.name, sharedProject.receipt,
      sharedProject.scope, pinned.run, .ok outcome⟩
    match forwardQuery (context "invoke_tool") request grant pinned (fun _ => .received envelope) "trace" with
    | .terminal reply => replyKind reply.reply == .succeeded
    | _ => false
  else false

#guard match forwardQuery (context "invoke_tool") request grant pinned
    (fun _ => .received { failedQuery pinned.run with
      result := .error (.internal_error (.outcome_unknown "foreign") "owner") }) "trace" with
  | .failed (.internal_error (.outcome_unknown "exchange-a") "trace") => true
  | _ => false

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate
