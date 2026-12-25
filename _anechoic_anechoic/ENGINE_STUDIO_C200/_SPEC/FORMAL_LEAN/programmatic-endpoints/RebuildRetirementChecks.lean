import OwnerHandoff
import ServiceRoutingChecks

namespace Anechoic.Programmatic.Endpoint

def refusedRebuildTargets : List String :=
  ["", "all", "main.all", "*", "mrt.*", "workbench_results", "main.workbench_results", "4bd0a502f013496da71f65c0b0fb0487",
   "query_4bd0a502f013496da71f65c0b0fb0487",
   "workbench_results.query_4bd0a502f013496da71f65c0b0fb0487",
   "query_template", "local_release_command", "public_release_command",
   "main.query_template", "main.local_release_command", "main.public_release_command"]

def rebuildArguments (target : String) : Value := .object [("target", .text target)]

def selectRebuild (target : String) : Option SelectedTool :=
  let scope := rebuildFixture.scope
  let project : ProjectBinding := ⟨scope, "prefix", "project-name", .shared "/project-a"⟩
  let access : PublicAccess :=
    ⟨project, some "/project-a", scope.instanceId, .component .mcp,
      ⟨scope, .component .mcp, .apiBackend, invoke_tool.name⟩, "tools-1", none⟩
  let registry : ScopedToolRegistry :=
    ⟨scope, .component .mcp, "tools-1", [⟨"query_rebuild", .workbench, [queryRebuild.name], none⟩]⟩
  let request : RequestedTool := ⟨"query_rebuild", rebuildFixture.jobId, rebuildArguments target, none, none⟩
  let grant : EndpointGrant := ⟨scope, .component .apiBackend, .workbench, queryRebuild.name⟩
  selectTool (servingFixture scope) access registry .canonical request grant

def canResolveRebuild (target resolvedTarget : String) : Bool :=
  let intent := { rebuildFixture with target := target }
  let binding := { rebuildDispatch.binding with
    target := target, resolvedTarget := resolvedTarget, implementationRequired := false }
  (resolveRebuildTarget (servingFixture rebuildFixture.scope) [binding] intent).isSome

example : !acceptsRequest queryRebuild (.object []) &&
    refusedRebuildTargets.all (fun target => !acceptsRequest queryRebuild (rebuildArguments target)) =
    true := by decide

example : refusedRebuildTargets.all (fun target => (selectRebuild target).isNone) = true := by decide

example : refusedRebuildTargets.all (fun target => !canResolveRebuild target "mrt.atoms" &&
    !canResolveRebuild "atoms" target) = true := by decide

example : (selectRebuild "atoms").isSome && canResolveRebuild "atoms" "mrt.atoms" = true := by decide

example : acceptsRequest queryPage
    (.object [("query_id", .text "4bd0a502f013496da71f65c0b0fb0487")]) = true := by decide

example : (observedCase queryRebuild .refused).any (fun outcome =>
    outcome.faults.contains .invalidInput && outcome.effects.isEmpty) = true := by decide

example :
    refusedRebuildTargets.all (fun target =>
      let dispatch := { rebuildDispatch with binding := { rebuildDispatch.binding with resolvedTarget := target } }
      (beginResultRefresh rebuildPrior (.pending dispatch) ⟨dispatch, .atomProjection, "after"⟩
        { rebuildMembership with target := target }).isNone) = true := by decide

example : refusedRebuildTargets.all (fun target =>
    !acceptsRequest request_data_rebuild (.object [
      ("scope", .object [("project", .text "project-a"), ("runtime", .text "run-a"), ("instance_id", .text "instance-a")]),
      ("job_id", .text "job-a"), ("target", .text target)])) = true := by decide

example :
    let state := servingFixture rebuildFixture.scope
    (resolveRebuildTarget state [] rebuildFixture).isNone &&
      (resolveRebuildTarget state [rebuildDispatch.binding, rebuildDispatch.binding] rebuildFixture).isNone &&
      (resolveRebuildTarget state [
        { rebuildDispatch.binding with scope := { rebuildFixture.scope with instanceId := "stale" } }]
        rebuildFixture).isNone &&
      (resolveRebuildTarget { state with foreground := none } [rebuildDispatch.binding] rebuildFixture).isNone := by decide

private def forwardRebuildCheck (replacementIds : List (String × Value)) : Bool :=
  ((selectRebuild "atoms").bind fun selected => do
    let scope := selected.binding.scope
    let grant : EndpointGrant := ⟨scope, .component .workbench, .engineRuntime, request_data_rebuild.name⟩
    let dispatch ← dispatchNamedRebuild .idle (servingFixture scope) [rebuildDispatch.binding] rebuildFixture grant
    let committed := ⟨rebuildDispatch, .atomProjection, "after"⟩
    let progress ← beginResultRefresh rebuildPrior dispatch committed
      { rebuildMembership with affected := ["r1"] }
    let progress ← advanceResultRefresh progress "r1" (.ok ⟨"r3", "run-3", "after"⟩)
    let payload : Value :=
      .object [("status", .text "ready"), ("target", .text "atoms"), ("result_ids", .object replacementIds)]
    let reply := ⟨.workbench, queryRebuild.name, selected.request.exchangeId, selected.binding.receipt, .succeeded payload⟩
    forwardDataRebuildReply selected reply progress).isSome

example : forwardRebuildCheck [("r1", .text "r3")] &&
    !forwardRebuildCheck [("r1", .text "other")] &&
    !forwardRebuildCheck [] = true := by decide

example :
    ((selectRebuild "atoms").bind fun selected => do
      let progress ← rebuildControl
      let reply := ⟨.workbench, queryRebuild.name, selected.request.exchangeId, selected.binding.receipt,
        .partiallySucceeded none resultRefreshError⟩
      forwardDataRebuildReply selected reply progress).isSome := by decide

example :
    let publication : ProcessorRebuildCommit := ⟨rebuildDispatch, .atomProjection, "after"⟩
    let mismatched := { rebuildDispatch with anechoicGeneration := "other-generation" }
    (beginResultRefresh rebuildPrior .idle publication rebuildMembership).isNone &&
      (beginResultRefresh rebuildPrior (.committed publication) publication rebuildMembership).isNone &&
      (beginResultRefresh rebuildPrior (.pending mismatched) publication rebuildMembership).isNone := by decide

example :
    let state := servingFixture rebuildFixture.scope
    let grant : EndpointGrant := ⟨rebuildFixture.scope, .component .workbench, .engineRuntime, request_data_rebuild.name⟩
    (dispatchNamedRebuild .idle state [rebuildDispatch.binding] rebuildFixture
      { grant with caller := .component .mcp }).isNone &&
      (dispatchNamedRebuild (.pending rebuildDispatch) state [rebuildDispatch.binding] rebuildFixture grant).isNone := by decide

end Anechoic.Programmatic.Endpoint
