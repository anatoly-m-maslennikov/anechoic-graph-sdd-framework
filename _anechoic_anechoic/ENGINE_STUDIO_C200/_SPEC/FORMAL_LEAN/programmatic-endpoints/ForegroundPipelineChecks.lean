open FormalSpec Anechoic.Foreground Anechoic.AnechoicLoad Anechoic.AtomPublication
open Anechoic.LocalDatabase (Connection CommitReceipt TransactionRequest DatabaseReply)
open Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (LoaderBatch LoaderIssueTable AtomProjectionRequest pipelineData validDataFlow projectionAfterModel suppliesCanonProjection admitsAtomProjection reserveAtomProjection settleAtomProjection)

open ForegroundPipelineFixtures

#guard
  let text := Lean.Json.str "  def sample := 1\n"
  let value := Lean.toJson (340282366920938463463374607431768211456 : Nat)
  let relation := Lean.toJson ["other", "third"]
  let row : ProjectedAtom := ⟨"atoms/one.md",
    [("Header.Relations.blocks", relation), ("counter", value), ("Content.Formal Contract", text)]⟩
  let warning : ProjectionIssue := ⟨row.path, "undeclared_relation", "Skipped a Relation"⟩
  let expected : ProjectionObservation := ⟨fixture_projection, "stage-commit", [row], [warning]⟩
  let trimmed := row.columns.map fun (column, val) =>
    (column, if column == "Content.Formal Contract" then .str "def sample := 1" else val)
  agrees_with_model expected { expected with rows := [{ row with columns := row.columns.reverse }] } &&
    !agrees_with_model expected { expected with rows := [] } &&
    !agrees_with_model expected { expected with issues := [] } &&
    !agrees_with_model expected { expected with staging_commit_id := "other" } &&
    !agrees_with_model expected { expected with rows := [{ row with columns := trimmed }] }

#guard
  let scope := fixture_database.scope
  let runtime := { fixture_runtime with anechoicPin := some "current" }
  let retained := ["old", "current"]
  let release := Anechoic.AnechoicLoad.StageSql.release_generation runtime
  let basis : BuildBasis := ⟨scope.project, .projectModel, ["old"], [], [], none⟩
  let unresolved : WorkQueue :=
    { scope := scope, processor := .projectModel, settled := [⟨basis, .unknown "lost"⟩] }
  let database := fixture_database
  ((release [] database retained "load-attempt" "old").toOption.any fun (reserved, pending) =>
    let settle := Anechoic.AnechoicLoad.StageSql.settle_generation_release
    let holds := fun observation => (settle reserved pending observation).any fun (next, disposition) =>
      disposition == .retain_reservation && next.stagingRelease == reserved.stagingRelease
    reserved.stagingRelease == some ("old", "load-attempt/release") &&
      (Anechoic.AnechoicLoad.StageSql.release_generation reserved [] database retained "other" "old").isOk == false &&
      holds (.missing_reply "trace") && holds (.aborted database.writer "foreign" "trace") &&
      (settle reserved pending (.committed ⟨database.writer, "load-attempt/release", "commit"⟩)).any
        (fun (next, disposition) => next.stagingRelease.isNone && disposition == .retired)) &&
    !(release [] database retained "load-attempt" "current").isOk &&
    !(release [unresolved] database retained "load-attempt" "old").isOk &&
    !(release [] { database with scope := { scope with project := "foreign" } } retained "load-attempt" "old").isOk

#guard
  match first_load.result with
  | .error _ => false
  | .ok staged =>
    staged.batch_commit.receipt.parseIssues == ["atoms/broken.md"] &&
    first_load.confirmed_effects.map (·.transaction_id) == ["load-attempt/start", "load-attempt/stage"] &&
    match (_root_.publish_atoms_and_relations fixture_database fixture_reader fixture_projection_ports "trace"
      ⟨fixture_projection, staged⟩).result with
    | .error _ => false
    | .ok projected =>
      staged.database_commit.connection == fixture_staging_database.writer &&
      projected.database_commit.connection == fixture_database.writer &&
      projected.database_commit.connection != staged.database_commit.connection &&
      projected.database_commit.transaction_id == fixture_projection.jobId ++ "/projection" &&
      projected.publication.request == fixture_projection && projected.publication.generation == "projected"

#guard
  let batch := { fixture_load.batch with observedEffects := [] }
  let request := { fixture_load with batch }
  let scan := fun roots => { fixture_ports with capture := fun _ => .ok ⟨[], roots⟩ }
  let load := fun roots => _root_.load_anechoic fixture_database fixture_watcher (scan roots) "trace" request
  !(load none).result.isOk && !(load (some [])).result.isOk &&
    (load (some batch.coveredPaths)).result.isOk

#guard
  let broken := { fixture_ports with capture := fun _ => .error (.internal_error (.read_source "atoms") "trace") }
  let failed := _root_.load_anechoic fixture_database fixture_watcher broken "trace" fixture_load
  match failed.result with
  | .error ⟨.internal_error (.read_source "atoms") _, []⟩ =>
    failed.confirmed_effects.map (·.transaction_id) == ["load-attempt/start", "load-attempt/failed"]
  | _ => false

#guard
  let wrong := { fixture_ports with capture := fun batch =>
    (fixture_ports.capture batch).map fun capture =>
      { capture with changes := capture.changes.map fun captured =>
        match captured.carrier with
        | .malformed issue => { captured with carrier := .malformed { issue with filename := "other.md" } }
        | _ => captured } }
  match (capture_carriers wrong fixture_load "trace").result with
  | .error ⟨.internal_error .invalid_capture _, []⟩ => true
  | _ => false

#guard
  let ports := { fixture_ports with commit := (fun request =>
    if request.transaction_id == "load-attempt/stage" then
      ⟨.done, .error ⟨.internal_error (.database (.commit_outcome_unknown request.transaction_id)) "trace", []⟩, []⟩
    else commit_fixture request) }
  let failed := _root_.load_anechoic fixture_database fixture_watcher ports "trace" fixture_load
  failed.is_unknown && failed.confirmed_effects.map (·.transaction_id) == ["load-attempt/start"]

-- The caller sees uncertainty if the failure marker's settlement is lost,
-- even though the original capture failure remains the primary error.
#guard
  let ports := { fixture_ports with
    capture := fun _ => .ok ⟨[], none⟩
    commit := fun request =>
      if request.transaction_id == "load-attempt/failed" then
        ⟨.done, .error ⟨.internal_error (.database (.commit_outcome_unknown request.transaction_id)) "trace", []⟩, []⟩
      else commit_fixture request }
  let failed := _root_.load_anechoic fixture_database fixture_watcher ports "trace" fixture_load
  failed.is_unknown && failed.confirmed_effects.map (·.transaction_id) == ["load-attempt/start"] &&
    (match failed.result with
     | .error ⟨.internal_error .invalid_capture _,
         [.internal_error (.database (.database (.commit_outcome_unknown transaction))) _]⟩ =>
       transaction == "load-attempt/failed"
     | _ => false)

#guard
  let foreign := { fixture_database with writer :=
    { fixture_database.writer with database := ⟨"/other/atoms.duckdb"⟩ } }
  let ports := { fixture_ports with commit := (fun request =>
    commit_fixture { request with connection := foreign.writer }) }
  let failed := _root_.load_anechoic fixture_database fixture_watcher ports "trace" fixture_load
  failed.is_unknown && failed.confirmed_effects.isEmpty

#guard
  match first_load.result with
  | .error _ => false
  | .ok staged =>
    let wrong_reader := { fixture_reader with database := ⟨"/other/atoms.duckdb"⟩ }
    let wrong_request := { fixture_projection with anechoicGeneration := "foreign-stage" }
    let wrong_snapshot := { fixture_projection_ports with
      read_basis := fun _ staged _ => .ok (fixture_basis wrong_request staged.database_commit) }
    let run := fun reader ports request =>
      (_root_.publish_atoms_and_relations fixture_database reader ports "trace" ⟨request, staged⟩).result
    let bad_plans : List (ProjectionSqlProgram → ProjectionSqlProgram) :=
      [fun plan => { plan with model_basis := "other-model" },
       fun plan => { plan with staging_commit_id := "other-stage-commit" },
       fun plan => { plan with mode := .reconcile },
       fun plan => { plan with generation := "" },
       fun plan => { plan with prepare := ⟨"", []⟩ }]
    let rejects_plan := fun edit =>
      let ports := { fixture_projection_ports with
        compile_sql := fun basis staged mode =>
          (fixture_projection_ports.compile_sql basis staged mode).map edit }
      !(run fixture_reader ports fixture_projection).isOk
    let foreign_path := { fixture_staging_database with writer :=
      { fixture_staging_database.writer with database := ⟨"/other/atoms.duckdb"⟩ } }
    let foreign_server := { fixture_staging_database with writer :=
      { fixture_staging_database.writer with server_instance := "other-server" } }
    let stage_at := fun database =>
      (_root_.load_anechoic database fixture_watcher fixture_ports "trace" fixture_load).result.toOption
    bad_plans.all rejects_plan &&
    (run wrong_reader fixture_projection_ports fixture_projection).isOk == false &&
      (run fixture_reader fixture_projection_ports wrong_request).isOk == false &&
      (run fixture_reader wrong_snapshot fixture_projection).isOk == false &&
      (stage_at foreign_path).all (fun foreign =>
        !(_root_.publish_atoms_and_relations fixture_database fixture_reader fixture_projection_ports "trace"
          ⟨fixture_projection, foreign⟩).result.isOk) &&
      (stage_at foreign_server).all (fun foreign =>
        !(_root_.publish_atoms_and_relations fixture_database fixture_reader fixture_projection_ports "trace"
          ⟨fixture_projection, foreign⟩).result.isOk) &&
      (stage_at fixture_database).all (fun shared =>
        !(_root_.publish_atoms_and_relations fixture_database fixture_reader fixture_projection_ports "trace"
          ⟨fixture_projection, shared⟩).result.isOk)

#guard
  match first_load.result with
  | .error _ => false
  | .ok staged =>
    let ports := { fixture_projection_ports with compile_sql := fun _ _ _ => .error "Missing predicate lowering" }
    let result := _root_.publish_atoms_and_relations fixture_database fixture_reader ports "trace"
      ⟨fixture_projection, staged⟩
    match result.result with
    | .error ⟨.internal_error (.projection_rule_unavailable "Missing predicate lowering") _, []⟩ =>
      result.confirmed_effects.isEmpty
    | _ => false

#guard
  match first_load.result with
  | .error _ => false
  | .ok staged =>
    let foreign_commit := fun (request : Anechoic.LocalDatabase.TransactionRequest) =>
      commit_fixture { request with transaction_id := "foreign-projection" }
    let ports := { fixture_projection_ports with commit := foreign_commit }
    let outcome := _root_.publish_atoms_and_relations fixture_database fixture_reader ports "trace"
      ⟨fixture_projection, staged⟩
    let foreign_writer := { fixture_database.writer with connection_id := "other-writer" }
    let forged_ports := { fixture_projection_ports with commit := (fun request =>
      commit_fixture { request with connection := foreign_writer }) }
    let forged := _root_.publish_atoms_and_relations fixture_database fixture_reader forged_ports "trace"
      ⟨fixture_projection, staged⟩
    outcome.is_unknown && outcome.confirmed_effects.isEmpty &&
      forged.is_unknown && forged.confirmed_effects.isEmpty

#guard
  let load := pipelineData.find? (·.component == .anechoicLoader)
  let project := pipelineData.find? (·.component == .atomProjection)
  load.any (fun flow => validDataFlow flow && flow.reads == Anechoic.AnechoicLoad.access.db.ro &&
    flow.writes == Anechoic.AnechoicLoad.access.db.rw) &&
  project.any (fun flow => validDataFlow flow && flow.reads == Anechoic.AtomPublication.access.db.ro &&
    flow.writes == Anechoic.AtomPublication.access.db.rw)

#guard
  let checked : Option Bool := do
    let foreground ← settle_project_foreground_staging fixture_runtime fixture_load.batch fixture_issues first_load
    let state := foreground.dispatch_state
    let observation := _root_.publish_atoms_and_relations fixture_database fixture_reader fixture_projection_ports
      "trace" ⟨fixture_projection, foreground.staged⟩
    let receipt := foreground.staged.batch_commit.receipt
    let later ← commitStaging state { receipt with
      phase := .continuous, generation := "later", previousGeneration := some receipt.generation }
    let ready ← record_project_ready_from_atom_commit later foreground fixture_database fixture_projection observation
    let foreign_database := { fixture_database with writer :=
      { fixture_database.writer with database := ⟨"/other/atoms.duckdb"⟩ } }
    let foreign_observation := _root_.publish_atoms_and_relations foreign_database fixture_reader fixture_projection_ports
      "trace" ⟨fixture_projection, foreground.staged⟩
    let wrong_writer_database := { fixture_database with writer :=
      { fixture_database.writer with connection_id := "wrong-projection-writer" } }
    let wrong_writer_observation := _root_.publish_atoms_and_relations wrong_writer_database fixture_reader
      fixture_projection_ports "trace" ⟨fixture_projection, foreground.staged⟩
    let stale_ports := { fixture_projection_ports with commit := (fun request =>
      commit_fixture { request with transaction_id := "old/projection" }) }
    let stale_observation := _root_.publish_atoms_and_relations fixture_database fixture_reader stale_ports
      "trace" ⟨fixture_projection, foreground.staged⟩
    pure (!state.apiReady && ready.foregroundReadyFor fixture_database.scope && ready.anechoicPin == some "later" &&
      (record_project_ready_from_atom_commit state foreground fixture_database
        { fixture_projection with jobId := "other-projection" } observation).isNone &&
      (record_project_ready_from_atom_commit { state with foregroundPin := none }
        foreground fixture_database fixture_projection observation).isNone &&
      (record_project_ready_from_atom_commit state foreground fixture_database fixture_projection foreign_observation).isNone &&
      wrong_writer_observation.result.isOk &&
      (record_project_ready_from_atom_commit state foreground fixture_database fixture_projection wrong_writer_observation).isNone &&
      (record_project_ready_from_atom_commit state foreground wrong_writer_database fixture_projection observation).isNone &&
      (record_project_ready_from_atom_commit state foreground { fixture_database with scope :=
        { fixture_database.scope with project := "foreign" } } fixture_projection observation).isNone &&
      stale_observation.is_unknown &&
      (record_project_ready_from_atom_commit state foreground fixture_database fixture_projection stale_observation).isNone &&
      (record_project_ready_from_atom_commit { state with startupWriter := some ⟨"/other/atoms.duckdb", "db-server", "stage-writer"⟩ }
        foreground fixture_database fixture_projection observation).isNone &&
      (record_project_ready_from_atom_commit state foreground fixture_database fixture_projection
        { observation with confirmed_effects := [] }).isNone &&
      (record_project_ready_from_atom_commit state foreground fixture_database fixture_projection
        { observation with result := .error ⟨.invalid_input "refused", []⟩ }).isNone)
  checked.getD false

#guard
  let archived := { fixture_load.batch with phase := .archiveComplete }
  let foreign := { fixture_load.batch with generation := "other-stage" }
  (settle_project_foreground_staging fixture_runtime archived fixture_issues first_load).isNone &&
    (settle_project_foreground_staging fixture_runtime foreign fixture_issues first_load).isNone

#guard
  let ports := { fixture_ports with commit := (fun _ =>
    ⟨.done, .error ⟨.invalid_input "Invalid generated statement", []⟩, []⟩) }
  let outcome := _root_.load_anechoic fixture_database fixture_watcher ports "trace" fixture_load
  match outcome.result with
  | .error ⟨.internal_error (.required_request_refused "Invalid generated statement") "trace", []⟩ =>
    outcome.confirmed_effects.isEmpty
  | _ => false

#guard
  let result : Option Bool := do
    let foreground ← settle_project_foreground_staging fixture_runtime fixture_load.batch fixture_issues first_load
    let state := foreground.dispatch_state
    let staged := foreground.staged.batch_commit.receipt
    let observation := _root_.publish_atoms_and_relations fixture_database fixture_reader fixture_projection_ports
      "trace" ⟨fixture_projection, foreground.staged⟩
    let previous ← observation.result.toOption
    let ready ← record_project_ready_from_atom_commit state foreground fixture_database fixture_projection observation
    let input : FormalInput := ⟨fixture_projection.scope, "model-job", fixture_projection.manifest,
      fixture_projection.anechoicGeneration, ⟨"model-inputs", "templates", "identities", "declarations"⟩⟩
    let same := { ready with formalBuild := .structureNext input fixture_projection.model }
    let changed := { ready with
      anechoicPin := some "next-staged"
      publishedModel := some "new-model"
      formalBuild := .structureNext input "new-model" }
    let some (.refresh reload) := projectionAfterModel changed previous.publication | none
    let reserved ← reserveAtomProjection changed staged reload
    let refreshed := _root_.publish_atoms_and_relations fixture_database fixture_reader fixture_projection_ports
      "trace" ⟨reload, foreground.staged⟩
    let committed ← refreshed.result.toOption
    let settled ← settleAtomProjection reserved reload (.committed committed.publication)
    pure (projectionAfterModel same previous.publication == some (.reuse previous.publication) &&
      !suppliesCanonProjection changed previous.publication && admitsAtomProjection changed staged reload &&
      !suppliesCanonProjection reserved committed.publication && suppliesCanonProjection settled committed.publication &&
      (projectionAfterModel reserved previous.publication).isNone)
  result.getD false

#guard
  let result : Option Bool := do
    let foreground ← settle_project_foreground_staging fixture_runtime fixture_load.batch fixture_issues first_load
    let state := foreground.dispatch_state
    let staged := foreground.staged.batch_commit.receipt
    let publication := _root_.publish_atoms_and_relations fixture_database fixture_reader fixture_projection_ports
      "trace" ⟨fixture_projection, foreground.staged⟩
    let ready ← record_project_ready_from_atom_commit state foreground fixture_database fixture_projection publication
    let completed ← publication.result.toOption
    let newer := { staged with phase := .continuous, generation := "newer", previousGeneration := some staged.generation }
    let staged_again ← commitStaging ready newer
    let input : FormalInput := ⟨fixture_projection.scope, "canon-job", fixture_projection.manifest,
      staged.generation, ⟨"model-inputs", "templates", "identities", "declarations"⟩⟩
    let installing := { staged_again with formalBuild := .structureNext input fixture_projection.model }
    let latest := { fixture_projection with
      jobId := "next-job"
      anechoicGeneration := newer.generation
      bootstrapVersion := none }
    let failed := { installing with formalBuild := .idle, publishedModel := some "model-after-commit" }
    let next := { latest with model := "model-after-commit" }
    let conflicting := { failed with stagingRelease := some (newer.generation, "release") }
    let independent := { failed with stagingRelease := some (staged.generation, "release") }
    let formal_ready := { independent with publishedAtomStage := some staged.generation }
    let reserved ← reserveAtomProjection failed newer next
    let held ← settleAtomProjection reserved next .unknown
    let settled ← settleAtomProjection held next .failed
    pure (suppliesCanonProjection installing completed.publication &&
      (reserveAtomProjection installing newer latest).isNone &&
      (reserveAtomProjection failed newer latest).isNone &&
      (reserveAtomProjection conflicting newer next).isNone &&
      (reserveAtomProjection independent newer next).isSome &&
      (beginFormal formal_ready input).isNone &&
      (beginFormal { formal_ready with stagingRelease := none } input).isSome &&
      (beginFormal held { input with anechoicGeneration := newer.generation }).isNone &&
      (reserveAtomProjection settled newer next).isSome)
  result.getD false
