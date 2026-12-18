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

private def reader : Anechoic.LocalDatabase.Connection .ro :=
  ⟨fixture_database.writer.database, fixture_database.writer.server_instance, "startup-reader"⟩

private def ensure (schema : InstalledSchema) (read : ReadStartupModel)
    (publish_bootstrap : Unit → PipelineReply BootstrapCommit) :=
  ensure_project_model fixture_database reader schema "trace" read publish_bootstrap

#guard
  let accepted : Option Bool := do
    let schema ← schema_reply.result.toOption
    let bootstrap := publish schema installed_bundle model_writer
    let receipt ← bootstrap.result.toOption
    let model := ensure schema (fun _ _ => .ok none) (fun _ => bootstrap)
    let reused := ensure schema (fun selected statement =>
      if selected == reader && statement.sql == "SELECT basis FROM canon.mrt_model" then
        .ok (some "already-committed-project-model")
      else .failure (.invalid_input "Unexpected startup Model read"))
      (fun _ => .failure (.invalid_input "The test must not initialize an existing Model"))
    let reopened ← start_watcher_after_model ⟨[startup.scope]⟩ installed_framework startup opened_state fixture_database
      fixture_request schema_reply reused "watcher"
    let watching ← start_watcher_after_model ⟨[startup.scope]⟩ installed_framework startup opened_state fixture_database
      fixture_request schema_reply model "watcher"
    let another_schema_request := { fixture_request with invocation_id := "other-schema-attempt" }
    let another_schema := _root_.prepare_schema fixture_database fixture_catalog fixture_commit "trace" another_schema_request
    let input : FormalInput := ⟨startup.scope, "first-structure", startup.manifest, "staged",
      ⟨"no-project-model", "templates", "components", "declarations"⟩⟩
    let initial := { watching with publishedAtomStage := some input.anechoicGeneration }
    let structure_start := FormalBuild.structureNext input startup.shippedModel
    pure ((beginFormal initial input (some input.anechoicGeneration) (some structure_start)).isSome &&
      receipt.schema_commit_id == schema.database_commit.commit_id &&
      receipt.database_commit.transaction_id == "load-model/bootstrap" &&
      watching.watcher.any (·.id == "watcher") && !watching.apiReady &&
      (start_watcher_after_model {} installed_framework startup opened_state fixture_database
        fixture_request schema_reply model "watcher").isNone &&
      (start_watcher_after_model ⟨[startup.scope]⟩ installed_framework startup opened_state fixture_database
        another_schema_request another_schema model "watcher").isNone &&
      reopened.projectionModel == some "already-committed-project-model" &&
      watching.projectionModel == some startup.shippedModel)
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
      (start_watcher_after_model ⟨[startup.scope]⟩ installed_framework startup opened_state fixture_database
        fixture_request schema_reply (ensure schema (fun _ _ => .ok none) (fun _ => missing)) "watcher").isNone
