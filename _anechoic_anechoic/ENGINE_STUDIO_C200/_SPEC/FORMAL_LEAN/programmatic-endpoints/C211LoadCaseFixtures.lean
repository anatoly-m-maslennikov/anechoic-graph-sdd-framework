import C211
import atom_validation_fixtures

/-! Deterministic typed C211 admission/capture/staging vectors; no SQL is executed. -/
namespace C211LoadCaseFixtures

open Lean Anechoic.AnechoicLoad Anechoic.Foreground Anechoic.LocalDatabase
open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Model Anechoic.ManifestChecks Anechoic.RelationModel

def scope : RuntimeScope := ⟨"project", "runtime", "instance"⟩
def database : ProjectDatabase :=
  ⟨scope, ⟨⟨"/fixture/project.duckdb"⟩, "server", "writer"⟩⟩
def watcher : WatcherAdmission := ⟨scope, "shared", ["atoms"], ["src"]⟩
def unexpectedBasis : FormalBasis :=
  ⟨⟨scope, "formal-job", "manifest", "g0", ⟨"models", "templates", "identities", "declarations"⟩⟩,
    "model", "structure", "architecture"⟩
def initial : LoadRequest :=
  ⟨"initial", ⟨scope, "shared", "g1", none, .foreground, ["atoms"], none, none, none,
    [.created "atoms/a", .created "atoms/b"]⟩⟩
def incremental : LoadRequest :=
  ⟨"incremental", ⟨scope, "shared", "g2", some "g1", .continuous, ["atoms"], none,
    some "cursor-1", some "cursor-2",
    [.renamed "atoms/a" "atoms/c", .changed "atoms/b", .removed "atoms/gone"]⟩⟩
def parsed (path : String) : CarrierCapture :=
  .parsed ⟨(path.splitOn "/").getLast!, path, Json.mkObj [("kind", .str "atom")],
    Json.mkObj [("text", .str "fixture")]⟩
def malformed (path : String) : CarrierCapture :=
  .malformed ⟨(path.splitOn "/").getLast!, path, "invalid_source", "Cannot parse source"⟩
def initialCapture : Capture :=
  ⟨[⟨.created "atoms/a", parsed "atoms/a"⟩,
    ⟨.created "atoms/b", parsed "atoms/b"⟩], some ["atoms"]⟩
def incrementalCapture : Capture :=
  ⟨[⟨.renamed "atoms/a" "atoms/c", parsed "atoms/c"⟩,
    ⟨.changed "atoms/b", malformed "atoms/b"⟩,
    ⟨.removed "atoms/gone", .removed "atoms/gone"⟩], none⟩

structure Case where
  name : String
  request : LoadRequest
  capture : Capture
  stage : Bool

def noStage (name : String) (request : LoadRequest) (capture : Capture) : Case :=
  ⟨name, request, capture, false⟩

instance : Inhabited CapturedChange := ⟨⟨.removed "atoms/unused", .removed "atoms/unused"⟩⟩

def cases : List Case := [
  ⟨"initial", initial, initialCapture, true⟩,
  ⟨"incremental_move_malformed", incremental, incrementalCapture, true⟩,
  noStage "empty_attempt" { initial with attempt_id := "  " } initialCapture,
  noStage "empty_generation" { initial with batch := { initial.batch with generation := " " } } initialCapture,
  noStage "same_predecessor" { incremental with batch := { incremental.batch with previousGeneration := some "g2" } } incrementalCapture,
  noStage "unexpected_basis" { initial with batch := { initial.batch with basis := some unexpectedBasis } } initialCapture,
  noStage "initial_has_predecessor" { initial with batch := { initial.batch with previousGeneration := some "g0" } } initialCapture,
  noStage "incremental_no_predecessor" { incremental with batch := { incremental.batch with previousGeneration := none } } incrementalCapture,
  noStage "wrong_scope" { initial with batch := { initial.batch with scope := ⟨"other", "runtime", "instance"⟩ } } initialCapture,
  noStage "wrong_watcher" { initial with batch := { initial.batch with watcher := "other" } } initialCapture,
  noStage "foreground_missing_root" { initial with batch := { initial.batch with coveredPaths := ["atoms/a"] } } initialCapture,
  noStage "incremental_outside_root" { incremental with batch := { incremental.batch with coveredPaths := ["src"] } } incrementalCapture,
  noStage "effect_outside_coverage" { incremental with batch := { incremental.batch with coveredPaths := ["atoms/c"] } } incrementalCapture,
  noStage "incomplete_enumeration" initial { initialCapture with enumerated_roots := none },
  noStage "wrong_enumeration" initial { initialCapture with enumerated_roots := some ["atoms/a"] },
  noStage "capture_reordered" initial { initialCapture with changes := initialCapture.changes.reverse },
  noStage "capture_missing" initial { initialCapture with changes := initialCapture.changes.take 1 },
  noStage "parsed_path_mismatch" initial { initialCapture with changes :=
    [⟨.created "atoms/a", parsed "atoms/other"⟩, initialCapture.changes[1]!] },
  noStage "parsed_filename_mismatch" initial { initialCapture with changes :=
    [⟨.created "atoms/a", .parsed ⟨"other", "atoms/a", .null, .null⟩⟩,
     initialCapture.changes[1]!] },
  noStage "malformed_empty_code" initial { initialCapture with changes :=
    [⟨.created "atoms/a", .malformed ⟨"a", "atoms/a", " ", "bad"⟩⟩,
     initialCapture.changes[1]!] },
  noStage "malformed_empty_message" initial { initialCapture with changes :=
    [⟨.created "atoms/a", .malformed ⟨"a", "atoms/a", "parse", " "⟩⟩,
     initialCapture.changes[1]!] },
  noStage "removed_path_mismatch" incremental { incrementalCapture with changes :=
    (incrementalCapture.changes.take 2 ++ [⟨.removed "atoms/gone", .removed "atoms/other"⟩]) },
  noStage "move_destination_mismatch" incremental { incrementalCapture with changes :=
    ([⟨.renamed "atoms/a" "atoms/c", parsed "atoms/other"⟩] ++
      incrementalCapture.changes.drop 1) },
  ⟨"parsed_model_agnostic", initial, { initialCapture with changes :=
    [⟨.created "atoms/a", .parsed ⟨"a", "atoms/a", .null,
      Json.mkObj [("arbitrary", .arr #[.bool true]),
        ("Authored Markdown", .str "    code\n\nfirst line  \nsecond line  ")]⟩⟩,
      initialCapture.changes[1]!] }, true⟩,
  ⟨"malformed_carrier_valid", initial, { initialCapture with changes :=
    [⟨.created "atoms/a", malformed "atoms/a"⟩, initialCapture.changes[1]!] }, true⟩
]

/-- One authored input variation, with the C213 verdict for its corresponding
    typed Decision. The verdict is evidence, not input to C211. -/
private def modelCase (name : String) (version : Nat) (includeId : Bool) : Case × Bool :=
  let authoredId := "AN-S-100"
  let typed : Anechoic.AtomValidationFixtures.AtomFixture :=
    { template := some "decision", version := toJson version, include_id := includeId,
      id := some #[.str authoredId] }
  let model := Anechoic.AtomValidationFixtures.entity_model decision_template.ref
  let accepted := (Anechoic.Model.validate_entity_instance model
    (Anechoic.AtomValidationFixtures.fixture typed)).isOk
  let header := Json.mkObj ([
    ("atom_family", .str "SPEC"), ("tier", toJson (1 : Nat)),
    ("container", Json.mkObj [("component", .str "C1")]),
    ("context", Json.mkObj [("template", .str "decision"), ("viewpoint", .str "SPEC")]),
    ("state", Json.mkObj [("status", .str "ready"), ("version", toJson version)])] ++
    (if includeId then [("atom_id", .str authoredId)] else []))
  let path := "atoms/a"
  let captured := ⟨.created path, .parsed ⟨"a", path, header, Json.mkObj [("Summary", .str "Summary")]⟩⟩
  (⟨name, { initial with attempt_id := name },
    { initialCapture with changes := [captured, initialCapture.changes[1]!] }, true⟩, accepted)

def modelCases : List (Case × Bool) := [
  modelCase "model_valid_decision" 1 true,
  modelCase "model_revision_zero" 0 true,
  modelCase "model_missing_id" 1 false
]

end C211LoadCaseFixtures
