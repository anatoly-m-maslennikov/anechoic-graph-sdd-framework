open FormalSpec Anechoic.Foreground Anechoic.AnechoicLoad Anechoic.AtomPublication
open Anechoic.LocalDatabase (Connection CommitReceipt TransactionRequest DatabaseReply)
open Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (LoaderBatch LoaderIssueTable AtomProjectionRequest pipelineData validDataFlow)

private def fixture_database : ProjectDatabase :=
  ⟨⟨"project", "runtime", "instance"⟩, ⟨⟨"/project/atoms.duckdb"⟩, "db-server", "writer"⟩⟩

private def fixture_reader : Connection .ro :=
  ⟨fixture_database.writer.database, fixture_database.writer.server_instance, "reader"⟩

private def fixture_watcher : WatcherAdmission := ⟨fixture_database.scope, "watcher", ["atoms"], []⟩

private def fixture_load : LoadRequest :=
  ⟨"load-attempt", ⟨fixture_database.scope, fixture_watcher.id, "staged", none, .foreground,
    ["atoms"], none, none, none, [.created "atoms/one.md", .changed "atoms/broken.md"]⟩⟩

private def fixture_projection : AtomProjectionRequest :=
  ⟨fixture_database.scope, "project-atoms", fixture_load.batch.generation, "manifest", "model", some "framework"⟩

private def prepare_fixture (connection : Connection .rw) (id : String) (_ : Write) : TransactionRequest :=
  ⟨connection, id, ⟨"fixture statement", []⟩, []⟩

private def commit_fixture (request : TransactionRequest) : DatabaseReply CommitReceipt :=
  ⟨.done, .ok ⟨request.connection, request.transaction_id, "commit:" ++ request.transaction_id⟩, []⟩

private def fixture_atom : StagedAtom :=
  let header := Lean.Json.mkObj [
    ("Identity", Lean.Json.mkObj [("ID", .str "AN-S-123")]),
    ("Revision", Lean.Json.mkObj [("version", Lean.toJson (1 : Nat))]),
    ("Relations", Lean.Json.mkObj [("IS_CONTAINED_BY", .str "C217")])]
  ⟨"one.md", "atoms/one.md", header, .null⟩

private def fixture_ports : LoadPorts where
  capture := fun _ => .ok [
    ⟨.created "atoms/one.md", .parsed fixture_atom⟩,
    ⟨.changed "atoms/broken.md", .malformed ⟨"broken.md", "atoms/broken.md", "malformed", "Invalid carrier framing"⟩⟩]
  writes := ⟨prepare_fixture, commit_fixture⟩

private def fixture_projection_ports : ProjectionPorts where
  read := fun _ request => .ok ⟨request, [fixture_atom], .null, .null⟩
  validate_and_project := fun snapshot =>
    let atoms : List PublishedAtom := snapshot.rows.map fun row => ⟨"AN-S-123", 1, row.filename, row.filepath, row.header, row.content, .mkObj []⟩
    let parsed : List ParsedAtom := atoms.map fun atom => ⟨atom.id, atom.version, atom.path, .mkObj [],
      (atom.header.getObjVal? "Relations").toOption.getD .null⟩
    .ok ⟨"projected", parsed, [], atoms⟩
  writes := ⟨prepare_fixture, commit_fixture⟩

private def first_load : PipelineReply StagingCommit :=
  _root_.load_anechoic fixture_database fixture_watcher fixture_ports "trace" fixture_load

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
      projected.database_commit.connection == staged.database_commit.connection &&
      projected.publication.request == fixture_projection && projected.publication.generation == "projected"

#guard
  let broken := { fixture_ports with capture := fun _ => .error (.internal_error (.read_source "atoms") "trace") }
  let failed := _root_.load_anechoic fixture_database fixture_watcher broken "trace" fixture_load
  match failed.result with
  | .error ⟨.internal_error (.read_source "atoms") _, []⟩ =>
    failed.confirmed_effects.map (·.transaction_id) == ["load-attempt/start", "load-attempt/failed"]
  | _ => false

#guard
  let wrong := { fixture_ports with capture := fun batch =>
    (fixture_ports.capture batch).map (·.map fun captured =>
      match captured.carrier with
      | .malformed issue => { captured with carrier := .malformed { issue with filename := "other.md" } }
      | _ => captured) }
  match (capture_carriers wrong fixture_load "trace").result with
  | .error ⟨.internal_error .invalid_capture _, []⟩ => true
  | _ => false

#guard
  let ports := { fixture_ports with writes := ⟨prepare_fixture, fun request =>
    if request.transaction_id == "load-attempt/stage" then
      ⟨.done, .error ⟨.internal_error (.database (.commit_outcome_unknown request.transaction_id)) "trace", []⟩, []⟩
    else commit_fixture request⟩ }
  let failed := _root_.load_anechoic fixture_database fixture_watcher ports "trace" fixture_load
  failed.is_unknown && failed.confirmed_effects.map (·.transaction_id) == ["load-attempt/start"]

#guard
  let foreign := { fixture_database with writer :=
    { fixture_database.writer with database := ⟨"/other/atoms.duckdb"⟩ } }
  let ports := { fixture_ports with writes := ⟨fun _ => prepare_fixture foreign.writer, commit_fixture⟩ }
  let failed := _root_.load_anechoic fixture_database fixture_watcher ports "trace" fixture_load
  match failed.result with
  | .error ⟨.internal_error .wrong_database_request _, []⟩ => failed.confirmed_effects.isEmpty
  | _ => false

#guard
  match first_load.result with
  | .error _ => false
  | .ok staged =>
    let wrong_reader := { fixture_reader with database := ⟨"/other/atoms.duckdb"⟩ }
    let wrong_request := { fixture_projection with anechoicGeneration := "foreign-stage" }
    let wrong_snapshot := { fixture_projection_ports with
      read := fun _ _ => .ok ⟨wrong_request, [], .null, .null⟩ }
    let run := fun reader ports request =>
      (_root_.publish_atoms_and_relations fixture_database reader ports "trace" ⟨request, staged⟩).result
    let bad_outputs : List (PublishedAtom → PublishedAtom) :=
      [fun atom => { atom with id := "AN-S-124" },
       fun atom => { atom with version := 2 },
       fun atom => { atom with name := "foreign.md" },
       fun atom => { atom with path := "other/one.md" }]
    let rejects_output := fun edit =>
      let ports := { fixture_projection_ports with
        validate_and_project := fun snapshot =>
          (fixture_projection_ports.validate_and_project snapshot).map fun projected =>
            { projected with published_atoms := projected.published_atoms.map edit } }
      !(run fixture_reader ports fixture_projection).isOk
    bad_outputs.all rejects_output &&
    (run wrong_reader fixture_projection_ports fixture_projection).isOk == false &&
      (run fixture_reader fixture_projection_ports wrong_request).isOk == false &&
      (run fixture_reader wrong_snapshot fixture_projection).isOk == false

#guard
  let request := fixture_projection
  let snapshot : ProjectionSnapshot := ⟨request, [fixture_atom], .null, .null⟩
  let wrong := { fixture_projection_ports with validate_and_project := fun read =>
    (fixture_projection_ports.validate_and_project read).map fun rows =>
      { rows with parsed_atoms := rows.parsed_atoms.map fun atom => { atom with relations := .mkObj [] } } }
  (project_atoms fixture_projection_ports snapshot "trace").result.toOption.any
    (fun rows => rows.parsed_relations == [⟨"AN-S-123", 1, "IS_CONTAINED_BY", "C217"⟩]) &&
  !(project_atoms wrong snapshot "trace").result.isOk

#guard
  match first_load.result with
  | .error _ => false
  | .ok staged =>
    let ports := { fixture_projection_ports with writes := ⟨prepare_fixture, fun request =>
      commit_fixture { request with transaction_id := "foreign-projection" }⟩ }
    let outcome := _root_.publish_atoms_and_relations fixture_database fixture_reader ports "trace"
      ⟨fixture_projection, staged⟩
    outcome.is_unknown && outcome.confirmed_effects.isEmpty

#guard
  let load := pipelineData.find? (·.component == .anechoicLoader)
  let project := pipelineData.find? (·.component == .atomProjection)
  load.any (fun flow => validDataFlow flow && flow.reads == Anechoic.AnechoicLoad.access.db.ro &&
    flow.writes == Anechoic.AnechoicLoad.access.db.rw) &&
  project.any (fun flow => validDataFlow flow && flow.reads == Anechoic.AtomPublication.access.db.ro &&
    flow.writes == Anechoic.AtomPublication.access.db.rw)

private def fixture_runtime : RuntimeState :=
  let boot : BootInput := ⟨fixture_database.scope, "framework", "settings", fixture_projection.manifest,
    fixture_projection.model, ["atoms"], [], ⟨"project-db", "store"⟩, "open", .existing, []⟩
  { stage := .anechoicRunning, config := some boot, bootstrapManifest := some boot.manifest,
    watcher := some fixture_watcher }

private def fixture_issues : LoaderIssueTable :=
  ⟨fixture_database.scope, ⟨"anechoic_loader.stg_ops_ingestion_issues_atoms", .anechoicParseIssues, false⟩⟩

#guard
  let checked : Option Bool := do
    let foreground ← settle_project_foreground_staging fixture_runtime fixture_load.batch fixture_issues first_load
    let state := foreground.dispatch_state
    let observation := _root_.publish_atoms_and_relations fixture_database fixture_reader fixture_projection_ports
      "trace" ⟨fixture_projection, foreground.staged⟩
    let receipt := foreground.staged.batch_commit.receipt
    let later ← commitStaging state { receipt with
      phase := .continuous, generation := "later", previousGeneration := some receipt.generation }
    let ready ← record_project_ready_from_atom_commit later foreground fixture_projection observation
    pure (!state.apiReady && ready.foregroundReadyFor fixture_database.scope && ready.anechoicPin == some "later" &&
      (record_project_ready_from_atom_commit state foreground
        { fixture_projection with jobId := "other-projection" } observation).isNone &&
      (record_project_ready_from_atom_commit { state with foregroundPin := none }
        foreground fixture_projection observation).isNone)
  checked.getD false

#guard
  (settle_project_foreground_staging fixture_runtime
    { fixture_load.batch with phase := .archiveComplete } fixture_issues first_load).isNone &&
  (settle_project_foreground_staging fixture_runtime
    { fixture_load.batch with generation := "other-stage" } fixture_issues first_load).isNone

#guard
  let ports := { fixture_ports with writes := ⟨prepare_fixture, fun _ =>
    ⟨.done, .error ⟨.invalid_input "Invalid generated statement", []⟩, []⟩⟩ }
  let outcome := _root_.load_anechoic fixture_database fixture_watcher ports "trace" fixture_load
  match outcome.result with
  | .error ⟨.internal_error (.required_request_refused "Invalid generated statement") "trace", []⟩ =>
    outcome.confirmed_effects.isEmpty
  | _ => false
