open FormalSpec Anechoic.Foreground Anechoic.AnechoicLoad Anechoic.AtomPublication
open Anechoic.LocalDatabase (Connection CommitReceipt TransactionRequest DatabaseReply)
open Anechoic.Programmatic
open Anechoic.Programmatic.Endpoint (LoaderBatch LoaderIssueTable AtomProjectionRequest pipelineData validDataFlow projectionAfterModel suppliesCanonProjection admitsAtomProjection)

namespace ForegroundPipelineFixtures

def fixture_database : ProjectDatabase :=
  ⟨⟨"project", "runtime", "instance"⟩, ⟨⟨"/project/atoms.duckdb"⟩, "db-server", "writer"⟩⟩

def fixture_reader : Connection .ro :=
  ⟨fixture_database.writer.database, fixture_database.writer.server_instance, "reader"⟩

def fixture_watcher : WatcherAdmission := ⟨fixture_database.scope, "watcher", ["atoms"], []⟩

def fixture_load : LoadRequest :=
  ⟨"load-attempt", ⟨fixture_database.scope, fixture_watcher.id, "staged", none, .foreground,
    ["atoms"], none, none, none, [.created "atoms/one.md", .changed "atoms/broken.md"]⟩⟩

def fixture_projection : AtomProjectionRequest :=
  ⟨fixture_database.scope, "project-atoms", fixture_load.batch.generation, "manifest", "model", some "framework"⟩

def prepare_fixture (connection : Connection .rw) (id : String) (_ : Write) : TransactionRequest :=
  ⟨connection, id, ⟨"fixture statement", []⟩, []⟩

def commit_fixture (request : TransactionRequest) : DatabaseReply CommitReceipt :=
  ⟨.done, .ok ⟨request.connection, request.transaction_id, "commit:" ++ request.transaction_id⟩, []⟩

def fixture_atom : StagedAtom :=
  let header := Lean.Json.mkObj [
    ("Identity", Lean.Json.mkObj [("ID", .str "AN-S-123")]),
    ("Revision", Lean.Json.mkObj [("version", Lean.toJson (1 : Nat)), ("status", .str "active")]),
    ("Relations", Lean.Json.mkObj [("IS_CONTAINED_BY", .str "C217")])]
  ⟨"one.md", "atoms/one.md", header, .mkObj [("Summary", .str "First Spec")]⟩

def fixture_ports : LoadPorts where
  capture := fun _ => .ok [
    ⟨.created "atoms/one.md", .parsed fixture_atom⟩,
    ⟨.changed "atoms/broken.md", .malformed ⟨"broken.md", "atoms/broken.md", "malformed", "Invalid carrier framing"⟩⟩]
  writes := ⟨prepare_fixture, commit_fixture⟩

def fixture_entities : List Anechoic.Model.CompiledEntity :=
  let compiled := Anechoic.Model.validate_model_entity
    (Anechoic.AtomValidationFixtures.entity_model Anechoic.Model.decision_template.ref)
  compiled.toOption.toList

def fixture_snapshot (request : AtomProjectionRequest) (commit : CommitReceipt) : ProjectionSnapshot :=
  ⟨request, request.anechoicGeneration, request.model, request.model, [fixture_atom], fixture_entities,
    [⟨["decision"], ["Summary", "Decision"], []⟩], commit, none, .complete⟩

def fixture_projection_ports : ProjectionPorts where
  read := fun _ staged request => .ok (fixture_snapshot request staged.database_commit)
  validate_and_project := fun snapshot =>
    let atoms : List PublishedAtom := snapshot.rows.map fun row => ⟨"AN-S-123", 1, row.filename, row.filepath,
      row.header, row.content, row.header.getObjVal? "Relations" |>.toOption.getD .null, []⟩
    let parsed : List ParsedAtom := atoms.map fun atom => ⟨atom.id, atom.version, atom.path,
      .mkObj [("formal_claim", .str "First formal claim")], atom.relations⟩
    .ok ⟨"projected", parsed, [], atoms⟩
  commit := commit_fixture

def first_load : PipelineReply StagingCommit :=
  _root_.load_anechoic fixture_database fixture_watcher fixture_ports "trace" fixture_load

def fixture_runtime : RuntimeState :=
  let boot : BootInput := ⟨fixture_database.scope, "framework", "settings", fixture_projection.manifest,
    fixture_projection.model, ["atoms"], [], ⟨"project-db", "store"⟩, "open", .existing, []⟩
  { stage := .anechoicRunning, config := some boot, bootstrapManifest := some boot.manifest,
    watcher := some fixture_watcher }

def fixture_issues : LoaderIssueTable :=
  ⟨fixture_database.scope, ⟨"anechoic_loader.stg_ops_ingestion_issues_atoms", .anechoicParseIssues, false⟩⟩

end ForegroundPipelineFixtures
