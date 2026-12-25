import ReleaseCandidateGateway
import ServiceRoutingChecks

namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

open FormalSpec

private def context (endpoint : String) : BackendContext :=
  ⟨servingProject, publicAccess .mcp endpoint, { toolRegistry .mcp with tools := publicTools }⟩

private def mcpCtx : McpContext := ⟨"/a", "session-a"⟩
private def target : McpBackendTarget := ⟨⟨some "/a", "instance-a"⟩, some "https://browser.test"⟩
private def request : McpRequest := ⟨mcpCtx, queryRun.name, .object [("sql", .text "SELECT 1")]⟩

#guard match listTools target mcpCtx "exchange-a" "trace" (fun selected =>
    .received ⟨mcpCtx, "exchange-a", readCatalog (context "tool_catalog") selected "trace"⟩) with
  | .ok tools => complete tools
  | _ => false

private def throughBoth (exchange : String) (ports : OwnerPorts) : InvocationReply :=
  let grant : EndpointGrant := ⟨sharedProject.scope, .component .apiBackend, .workbench, queryRun.name⟩
  callTool target request "exchange-a" "trace" (fun input =>
    .received ⟨mcpCtx, exchange, invoke (context "invoke_tool") input grant ports "trace"⟩)

private def pinned : WorkbenchRunBasis := ⟨sharedProject.scope, "exchange-a", "data-1"⟩

private def ownerFailure : OwnerPorts := ⟨fun _ => .terminal_unavailable, fun selected =>
    .received ⟨.workbench, queryRun.name, selected.binding.receipt, sharedProject.scope, pinned.run,
      .ok ⟨sharedProject.scope, pinned.run, ⟨.failed ⟨.sql, "query_failed", "Query failed"⟩, by decide⟩⟩⟩, pinned⟩

#guard match throughBoth "exchange-a" ownerFailure with
  | .terminal reply => replyKind reply.reply == .failed && reply.exchangeId == "exchange-a"
  | _ => false

#guard match throughBoth "foreign-exchange" ownerFailure with
  | .failed (.internal_error (.outcome_unknown "exchange-a") "trace") => true
  | _ => false

#guard match callTool target { request with name := queryPage.name } "exchange-a" "trace"
    (fun _ => .terminal_unavailable) with
  | .failed (.invalid_input _) => true
  | _ => false

private def ownerUnknown : OwnerPorts := { ownerFailure with
  query := fun selected => .received ⟨.workbench, queryRun.name, selected.binding.receipt, sharedProject.scope,
    pinned.run, .error (.internal_error (.outcome_unknown "exchange-a") "owner")⟩ }

#guard match throughBoth "exchange-a" ownerUnknown with
  | .failed (.internal_error (.outcome_unknown "exchange-a") "owner") => true
  | _ => false

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate
