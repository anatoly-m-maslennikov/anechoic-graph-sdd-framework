open Anechoic.BootstrapModel Anechoic.Programmatic

private def installed_framework : InstalledFramework :=
  ⟨"framework", "shipped-model", fixture_catalog.schema_version, []⟩

private def installed_bundle : InstalledModel :=
  ⟨installed_framework.version, installed_framework.bootstrapModel,
    .mkObj [("model", .str "canonical")], .mkObj [("templates", .arr #[])]⟩

private def startup : BootInput :=
  ⟨fixture_database.scope, installed_framework.version, "settings", "manifest",
    installed_framework.bootstrapModel, ["atoms"], [], ⟨"project-db", "store"⟩, "open", .existing, []⟩

private def opened_state : RuntimeState :=
  let call := startup.openingCall
  { stage := .databaseOpen, config := some startup, bootstrapManifest := some startup.manifest,
    databaseOpening := some ⟨call, ⟨"reader", startup.database, startup.scope.project,
      startup.scope.runtime, startup.scope.instanceId, .engineRuntime, .ro⟩⟩ }

private def boot_request : BootstrapRequest :=
  ⟨startup.scope, "load-model", startup.frameworkVersion, startup.shippedModel⟩

private def model_writer : WritePort InstalledModel where
  prepare := fun connection id bundle =>
    ⟨connection, id, ⟨"fixture model write", [bundle.model, bundle.templates]⟩, []⟩
  commit := fun request =>
    ⟨.done, .ok ⟨request.connection, request.transaction_id, "model-commit"⟩, []⟩

private def schema_reply :=
  _root_.prepare_schema fixture_database fixture_catalog fixture_commit "trace" fixture_request

private def publish (schema : InstalledSchema) (bundle : InstalledModel) (writer : WritePort InstalledModel) :=
  _root_.bootstrap_model fixture_database installed_framework schema bundle writer "trace" boot_request

private def opened_connections : RuntimeStart.OpenedProjectConnections :=
  ⟨⟨startup.openingCall, ⟨"reader", startup.database, startup.scope.project,
    startup.scope.runtime, startup.scope.instanceId, .engineRuntime, .ro⟩⟩,
    ⟨fixture_database.writer.database, fixture_database.writer.server_instance, "reader"⟩, fixture_database.writer⟩

private def ensure (schema : InstalledSchema) (read : ReadStartupBasis)
    (publish_bootstrap : Unit → PipelineReply BootstrapCommit) :=
  ensure_project_basis fixture_database opened_connections.reader schema "trace" read publish_bootstrap

#guard
  let accepted : Option Bool := do
    let project : RuntimeProjectAdmission.ConfiguredProject := ⟨"/project", startup, ".anechoic", "AN", "/project/atoms.duckdb"⟩
    let install_on_target := fun selected =>
      RuntimeStart.initialize_project_catalog selected opened_state opened_connections fixture_database
        (fun database => _root_.prepare_schema database fixture_catalog fixture_commit "trace" fixture_request)
        (fun database reader schema => ensure_project_basis database reader schema "trace" (fun _ _ => .ok none)
          (fun _ => publish schema installed_bundle model_writer))
        "trace"
    let (schema, initial_basis) ← (install_on_target project).result.toOption
    let foreign := install_on_target { project with database_path := "/project/other.duckdb" }
    let bootstrap := publish schema installed_bundle model_writer
    let receipt ← bootstrap.result.toOption
    let model : PipelineReply StartupBasis := .ok initial_basis
    let saved_structure : CommittedStructureBasis :=
      ⟨"committed-structure", "already-committed-project-model", "components"⟩
    let reused := ensure schema (fun selected statement =>
      if selected == opened_connections.reader && statement.sql == startup_basis_query.sql then
        .ok (some ⟨saved_structure.model_pin, some saved_structure⟩)
      else .failure (.invalid_input "Unexpected startup basis read"))
      (fun _ => .failure (.invalid_input "The test must not initialize an existing Model"))
    let reopened ← start_watcher_after_basis ⟨[startup.scope]⟩ installed_framework ⟨"/project", startup, ".anechoic", "AN", "/project/atoms.duckdb"⟩ opened_state opened_connections fixture_database
      fixture_request schema_reply reused "watcher"
    let watching ← start_watcher_after_basis ⟨[startup.scope]⟩ installed_framework ⟨"/project", startup, ".anechoic", "AN", "/project/atoms.duckdb"⟩ opened_state opened_connections fixture_database
      fixture_request schema_reply model "watcher"
    let another_schema_request := { fixture_request with invocation_id := "other-schema-attempt" }
    let another_schema := _root_.prepare_schema fixture_database fixture_catalog fixture_commit "trace" another_schema_request
    let input : FormalInput := ⟨startup.scope, "first-structure", startup.manifest, "staged",
      ⟨"no-project-model", "templates", "components", "declarations"⟩⟩
    let initial := { watching with publishedAtomStage := some input.anechoicGeneration }
    let structure_start := FormalBuild.structureNext input startup.shippedModel
    let staged : StagingReceipt :=
      ⟨startup.scope, .anechoic, "watcher", "reopened-staging", none, ["atoms"], [], [], .foreground,
        none, none, none⟩
    let loaded ← commitStaging reopened staged
    let projection : Anechoic.Programmatic.Endpoint.AtomProjectionCommit :=
      ⟨⟨startup.scope, "reopen-projection", staged.generation, startup.manifest, saved_structure.model_pin,
        some startup.frameworkVersion⟩, .atomProjection, "active-atoms"⟩
    let foreground ← Anechoic.Programmatic.Endpoint.foregroundPublication loaded staged projection.request projection
    let ready ← commitForeground loaded foreground
    let edited : Anechoic.Programmatic.Endpoint.FormalSectionRow :=
      { key := ⟨"AN-S-100", .contract⟩, hash := "updated-contract", updatedAt := "now", atomVersion := 2 }
    let snapshot : Anechoic.Programmatic.RuntimeHashDiscovery.HashSnapshot :=
      ⟨startup.scope, startup.database, [edited], [{ edited with hash := "prior-contract" }]⟩
    let triggers ← (Anechoic.Programmatic.RuntimeHashDiscovery.discover_owned_triggers ready
      (fun _ statement => .ok ⟨snapshot.scope, snapshot.database,
        statement.sql == Anechoic.Programmatic.RuntimeHashDiscovery.pending_formal_work_sql.sql,
        Anechoic.Programmatic.RuntimeHashDiscovery.changed_builders snapshot⟩) "trace" startup.scope).toOption
    let queue ← Anechoic.Programmatic.RuntimeFormalDispatch.enqueue_discovered_triggers
      { scope := startup.scope } triggers
    let changed := { input with invocationId := "contract-only", anechoicGeneration := staged.generation }
    let architecture := FormalBuild.architectureNext changed saved_structure.model_pin saved_structure.structure_pin
    let formal ← beginFormal ready changed (some staged.generation) (some architecture)
    let owner_store := CanonAttemptFixtures.store startup.scope startup.database
    let handoff := fun owner (issued : Anechoic.Programmatic.RuntimeFormalDispatch.IssuedTrigger) =>
      let call := CanonAttemptFixtures.invocation startup.scope owner issued.attempt_id
      let basis := { call.basis with
        generationPins := [staged.generation]
        formalInputs := some ⟨startup.manifest, issued.work⟩ }
      match (Anechoic.CanonAttempt.start owner_store "trace" { call with basis }).result with
      | .ok started => Anechoic.Programmatic.RuntimeFormalDispatch.Handoff.accepted started
      | .error _ => .unknown
    let dispatched := Anechoic.Programmatic.RuntimeFormalDispatch.dispatch_owned_trigger
      formal projection queue handoff "trace" ⟨startup.scope, .architecture⟩
    let stale := { ready with startupStructure := some { saved_structure with identity_pin := "prior-components" } }
    pure (foreign.confirmed_effects.isEmpty && !foreign.result.isOk &&
      (beginFormal initial input (some input.anechoicGeneration) (some structure_start)).isSome &&
      (beginFormal stale changed (some staged.generation) (some architecture)).isNone &&
      queue.pending == [.architecture] &&
      dispatched.result.isOk && dispatched.queue.pending.isEmpty &&
      receipt.schema_commit_id == schema.database_commit.commit_id &&
      receipt.database_commit.transaction_id == "load-model/bootstrap" &&
      watching.watcher.any (·.id == "watcher") && !watching.apiReady &&
      (start_watcher_after_basis {} installed_framework ⟨"/project", startup, ".anechoic", "AN", "/project/atoms.duckdb"⟩ opened_state opened_connections fixture_database
        fixture_request schema_reply model "watcher").isNone &&
      (start_watcher_after_basis ⟨[startup.scope]⟩ installed_framework ⟨"/project", startup, ".anechoic", "AN", "/project/atoms.duckdb"⟩ opened_state opened_connections fixture_database
        another_schema_request another_schema model "watcher").isNone &&
      (start_watcher_after_basis ⟨[startup.scope]⟩ installed_framework
        ⟨"/project", startup, ".anechoic", "AN", "/project/other.duckdb"⟩
        opened_state opened_connections fixture_database fixture_request schema_reply model "watcher").isNone &&
      (start_watcher_after_basis ⟨[startup.scope]⟩ installed_framework
        ⟨"/project", startup, ".anechoic", "AN", "/project/atoms.duckdb"⟩
        opened_state { opened_connections with writer := { fixture_database.writer with server_instance := "other" } }
        fixture_database fixture_request schema_reply model "watcher").isNone &&
      reopened.projectionModel == some "already-committed-project-model" &&
      watching.projectionModel == some startup.shippedModel && watching.startupStructure.isNone)
  accepted.getD false

#guard
  match schema_reply.result with
  | .error _ => false
  | .ok schema =>
    let foreign := { installed_bundle with model_pin := "other-model" }
    let wrong := publish schema foreign model_writer
    let missing := publish schema installed_bundle { model_writer with
      commit := fun request => model_writer.commit { request with transaction_id := "old-commit" } }
    !wrong.result.isOk && wrong.confirmed_effects.isEmpty && missing.is_unknown &&
      (start_watcher_after_basis ⟨[startup.scope]⟩ installed_framework ⟨"/project", startup, ".anechoic", "AN", "/project/atoms.duckdb"⟩ opened_state opened_connections fixture_database
        fixture_request schema_reply (ensure schema (fun _ _ => .ok none) (fun _ => missing)) "watcher").isNone
