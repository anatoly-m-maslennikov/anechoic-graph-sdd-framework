import ReplyChecks

namespace Anechoic.Programmatic.Endpoint

private def testScope : RuntimeScope := ⟨"project", "runtime", "instance"⟩

private def startup : BootInput :=
  ⟨testScope, "framework", "settings", "manifest", "shipped-model",
   ["atoms"], ["src"], ⟨"project-db", "store"⟩, "open", .existing, []⟩

private def running : RuntimeState :=
  { stage := .anechoicRunning, config := some startup, bootstrapManifest := some startup.manifest,
    watcher := some ⟨testScope, "watcher", ["atoms"], ["src"]⟩ }

private def stagedForeground : StagingReceipt :=
  ⟨testScope, .anechoic, "watcher", "foreground", none, ["atoms"], [], [], .foreground, none, none, none⟩

private def stagedRuntime : RuntimeState :=
  let batch : LoaderBatch :=
    ⟨testScope, "watcher", stagedForeground.generation, none, .foreground, ["atoms"], none, none, none, []⟩
  let assigned : LoaderIssueTable := ⟨testScope, ⟨"atom-issues", .anechoicParseIssues, false⟩⟩
  (settleAnechoicLoad running batch assigned ⟨stagedForeground, assigned.table.id⟩).getD {}

private def bootRequest : AtomProjectionRequest :=
  ⟨testScope, "first-atoms", stagedForeground.generation, startup.manifest, startup.shippedModel, some startup.frameworkVersion⟩

private def bootCommit : AtomProjectionCommit := ⟨bootRequest, .atomProjection, "published-atoms"⟩

private def formal : FormalBasis :=
  ⟨⟨testScope, "formal-job", startup.manifest, stagedForeground.generation,
    ⟨"models", "templates", "identities", "declarations"⟩⟩,
    "compiled-model", "structure", "to-be"⟩

private def stagedCode : StagingReceipt :=
  ⟨testScope, .implementation, "watcher", "code", none, ["src"],
    [.renamed "src/old" "src/new", .removed "src/removed"], ["loader-parse-issue"],
    .continuous, some formal, some "before", some "after"⟩

private def analysisRuntime : RuntimeState :=
  let ready := ((foregroundPublication stagedRuntime stagedForeground bootRequest bootCommit).bind
    (commitForeground stagedRuntime)).getD {}
  let installed : InstalledFramework := ⟨startup.frameworkVersion, startup.shippedModel, "schema", []⟩
  let started := (step installed startup { ready with activeBasis := some formal, activeManifest := some startup.manifest }
    (.startImplementation ⟨testScope, "watcher", formal, "before"⟩)).getD {}
  let batch : LoaderBatch := ⟨testScope, "watcher", stagedCode.generation, none, .continuous, ["src"], some formal,
    stagedCode.coveredSince, stagedCode.coveredThrough, stagedCode.effects⟩
  let assigned : LoaderIssueTable := ⟨testScope, ⟨"code-issues", .implementationParseIssues, false⟩⟩
  (settleImplementationLoad started batch assigned ⟨stagedCode, assigned.table.id⟩).getD {}

private def basis : AnalysisBasis := ⟨stagedCode.generation, formal⟩

private def comparison : ComparisonRequest := ⟨"comparison-job", basis, "committed-as-is", "bind", none⟩

example :
    admitsAnalysisBasis analysisRuntime stagedCode basis = true ∧
    admitsAnalysisBasis analysisRuntime stagedCode { basis with implementationGeneration := "different" } = false ∧
    admitsAnalysisBasis analysisRuntime { stagedCode with schemaBasis := none } basis = false ∧
    admitsAnalysisBasis analysisRuntime { stagedCode with coveredThrough := some "stale-cursor" } basis = false ∧
    admitsAnalysisBasis { analysisRuntime with implementationSchemaBasis := none } stagedCode basis = false ∧
    admitsAnalysisBasis { analysisRuntime with activeBasis := none } stagedCode basis = false ∧
    admitsAnalysisBasis analysisRuntime { stagedCode with scope := { testScope with instanceId := "elsewhere" } } basis = false := by decide

example :
    implementationChanges stagedCode = [.implementation "src/old", .implementation "src/new", .implementation "src/removed"] ∧
    implementationChanges { stagedCode with effects := [] } = [] := by decide

example :
    let asIsRequest : AsIsRequest := ⟨"as-is-job", basis, some "prior-graph"⟩
    let asIsCommit : AsIsCommit := ⟨asIsRequest, .implementationAnalysis, "committed-as-is"⟩
    acceptsAsIsCommit asIsRequest asIsCommit = true ∧
    admitsComparison asIsCommit testScope "bind" comparison = true ∧
    admitsComparison asIsCommit { testScope with instanceId := "other" } "bind" comparison = false ∧
    admitsComparison asIsCommit testScope "other" comparison = false ∧
    admitsComparison { asIsCommit with publisher := .architecture } testScope "bind" comparison = false ∧
    admitsComparison asIsCommit testScope "bind" { comparison with asIsGeneration := "stale" } = false ∧
    acceptsComparisonCommit comparison ⟨comparison, .atomProjection, "checked"⟩ = false := by decide

example :
    let policy := fun (toBe specBind asIs : String) (site : AsIsSite) =>
      if toBe != "to-be" || specBind != "bind" || asIs != "committed-as-is" then
        AccessEvidence.unresolved
      else match site with
        | .importSite "src/new" "known" => .governed false
        | .callSite "src/new" "allowed" => .governed true
        | .callSite "src/new" "skipped" => .skippedFormalSpec "EP2" ⟨formal, "EP2", "Invalid declaration"⟩
        | .callSite "src/new" "foreign-endpoint" =>
          .skippedFormalSpec "EP2" ⟨formal, "EP3", "Invalid declaration"⟩
        | .callSite "src/new" "foreign-basis" =>
          .skippedFormalSpec "EP2" ⟨{ formal with architecturePin := "other" }, "EP2", "Invalid declaration"⟩
        | _ => .unresolved
    evaluateAccess policy comparison (.importSite "src/new" "known") =
      .evaluated (.importSite "src/new" "known") false ∧
    evaluateAccess policy comparison (.callSite "src/new" "allowed") =
      .evaluated (.callSite "src/new" "allowed") true ∧
    evaluateAccess policy comparison (.callSite "src/new" "skipped") =
      .unverified (.callSite "src/new" "skipped") "EP2" ∧
    evaluateAccess policy comparison (.callSite "src/new" "foreign-endpoint") =
      .unresolved (.callSite "src/new" "foreign-endpoint") ∧
    evaluateAccess policy comparison (.callSite "src/new" "foreign-basis") =
      .unresolved (.callSite "src/new" "foreign-basis") ∧
    evaluateAccess policy comparison (.callSite "src/new" "unresolved") =
      .unresolved (.callSite "src/new" "unresolved") ∧
    evaluateAccess policy { comparison with specBindPin := "wrong-basis" } (.callSite "src/new" "skipped") =
      .unresolved (.callSite "src/new" "skipped") := by decide

example :
    let replaced : GraphKey := ⟨.asIs, "moved import"⟩
    let removed : GraphKey := ⟨.asIs, "removed call"⟩
    let reused : GraphKey := ⟨.asIs, "unchanged call"⟩
    let reuse : GraphCoverage := ⟨reused, [.implementation "src/independent"]⟩
    let change : GraphChange :=
      ⟨implementationChanges stagedCode,
        [⟨replaced, [.implementation "src/old"]⟩, ⟨removed, [.implementation "src/removed"]⟩, reuse],
        [⟨replaced, [.implementation "src/new"]⟩, reuse]⟩
    let previous : List GraphRow := [⟨replaced, "old"⟩, ⟨removed, "old"⟩, ⟨reused, "keep"⟩]
    let isPrepared (actual : Except String (List GraphRow)) :=
      match actual with
      | .ok rows => rows == [⟨reused, "keep"⟩, ⟨replaced, "new"⟩]
      | .error _ => false
    let isError (message : String) (actual : Except String (List GraphRow)) :=
      match actual with
      | .ok _ => false
      | .error error => error == message
    affectedGraphKeys change = [replaced, removed] ∧
    isPrepared (prepareGraphRows .asIs change previous (.ok [⟨replaced, "new"⟩])) = true ∧
    isError "unreadable" (prepareGraphRows .asIs change previous (.error "unreadable")) = true ∧
    isError "Graph output disagrees with affected coverage"
      (prepareGraphRows .asIs change previous (.ok [⟨replaced, "new"⟩, ⟨reused, "overwritten"⟩])) = true ∧
    isError "Graph output disagrees with affected coverage"
      (prepareGraphRows .asIs { change with inputs := [] } previous (.ok [⟨replaced, "new"⟩])) = true ∧
    isError "Graph output disagrees with affected coverage"
      (prepareGraphRows .comparison change [] (.ok [⟨⟨.toBe, "foreign"⟩, "new"⟩])) = true := by decide

example :
    let binding : GraphKey := ⟨.specBind, "binding"⟩
    let check : GraphKey := ⟨.comparison, "access check"⟩
    let unrelated : GraphKey := ⟨.comparison, "unrelated check"⟩
    let dependency := GraphInput.architecture "export"
    let index : List GraphCoverage :=
      [⟨binding, [dependency]⟩, ⟨check, [dependency]⟩, ⟨unrelated, [.implementation "src/other"]⟩]
    let rows : List GraphRow := [⟨binding, "old binding"⟩, ⟨check, "old result"⟩, ⟨unrelated, "reuse"⟩]
    let updates : List GraphRow := [⟨binding, "new binding"⟩, ⟨check, "new result"⟩]
    let change : GraphChange := ⟨[dependency], index, index⟩
    affectedGraphKeys change = [binding, check] ∧
    (match prepareGraphRows .comparison change rows (.ok updates) with
      | .ok published => published == ⟨unrelated, "reuse"⟩ :: updates
      | .error _ => false) = true := by decide

example :
    let receipt := foregroundPublication stagedRuntime stagedForeground bootRequest bootCommit
    receipt = some ⟨testScope, .atomProjection, startup.frameworkVersion, startup.shippedModel,
      startup.manifest, stagedForeground.generation, "published-atoms"⟩ ∧
    ((receipt.bind (commitForeground stagedRuntime)).map (fun state => (state.apiReady, state.archiveComplete))) =
      some (true, false) := by decide

example :
    let fields : List (String × Value) :=
      [("scope", loaderScopeValue testScope), ("job_id", .text bootRequest.jobId),
        ("anechoic_generation", .text bootRequest.anechoicGeneration),
        ("manifest_sha256", .text bootRequest.manifest), ("model_sha256", .text bootRequest.model),
        ("bootstrap_framework_version", .text startup.frameworkVersion),
        ("publisher", .text "atom_projection"), ("data_generation", .text bootCommit.generation),
        ("settlement", .text "committed")]
    acceptsReply publish_atoms_and_relations (.succeeded (.object fields)) = true ∧
    acceptsReply publish_atoms_and_relations
      (.succeeded (.object (fields.filter (·.1 != "job_id")))) = false := by decide

example :
    let reload : ManifestCommit :=
      ⟨testScope, .processors, startup.manifest, "new-manifest", stagedForeground.generation, "manifest-commit"⟩
    let settlesAfterReload := do
      let next ← acceptManifest stagedRuntime reload
      let receipt ← foregroundPublication next stagedForeground bootRequest bootCommit
      let ready ← commitForeground next receipt
      pure (ready.apiReady, ready.config.map BootInput.manifest, ready.bootstrapManifest)
    let reloaded := (acceptManifest stagedRuntime reload).getD {}
    let wrong := { bootRequest with manifest := reload.manifest }
    settlesAfterReload = some (true, some reload.manifest, some startup.manifest) ∧
    foregroundPublication reloaded stagedForeground wrong { bootCommit with request := wrong } = none ∧
    admitsAtomProjection reloaded stagedForeground { wrong with bootstrapVersion := none } = true ∧
    admitsAtomProjection reloaded stagedForeground { bootRequest with bootstrapVersion := none } = false := by decide

example :
    foregroundPublication running stagedForeground bootRequest bootCommit = none ∧
    foregroundPublication stagedRuntime { stagedForeground with phase := .archiveComplete } bootRequest bootCommit = none ∧
    foregroundPublication { stagedRuntime with activeBasis := some formal } stagedForeground bootRequest bootCommit = none ∧
    foregroundPublication stagedRuntime stagedForeground bootRequest { bootCommit with publisher := .implementationAnalysis } =
      none ∧
    foregroundPublication stagedRuntime stagedForeground bootRequest
      { bootCommit with request := { bootRequest with jobId := "unrelated-job" } } = none ∧
    foregroundPublication stagedRuntime stagedForeground bootRequest
      { bootCommit with request := { bootRequest with anechoicGeneration := "other" } } = none := by decide

example :
    let request := { bootRequest with bootstrapVersion := none }
    let building := { stagedRuntime with formalBuild := .staged formal }
    let prior := { formal with model := "prior-active" }
    admitsAtomProjection building stagedForeground request = false ∧
    admitsAtomProjection { stagedRuntime with activeBasis := some prior } stagedForeground
      { request with model := prior.model } = true ∧
    admitsAtomProjection stagedRuntime stagedForeground { request with model := formal.model } = false ∧
    admitsAtomProjection { stagedRuntime with activeBasis := some formal } stagedForeground
      { request with model := formal.model } = true := by decide

example :
    let request : AuditRequest := ⟨testScope, "audit-job", "published-atoms", "audit-rules", ["atoms"]⟩
    admitsAudit bootCommit testScope "audit-rules" request = true ∧
    admitsAudit bootCommit testScope "unknown" request = false ∧
    admitsAudit bootCommit testScope "audit-rules" { request with atomGeneration := "staging-only" } = false ∧
    acceptsAuditCommit request ⟨request, .implementationAnalysis, "audit"⟩ = false := by decide

example :
    (implementationAnalysisEndpoints ++ atomProjectionEndpoints).all
      (fun endpoint =>
        endpoint.callers == [.component .engineRuntime] &&
        (observedCase endpoint .failed).any (·.effects.isEmpty) &&
        (observedCase endpoint .unknown).any (·.effects.isEmpty)) = true ∧
    !permitsCaller .implementationAnalysis .fileRead ∧
    !permitsCaller .atomProjection .fileRead := by decide

end Anechoic.Programmatic.Endpoint
