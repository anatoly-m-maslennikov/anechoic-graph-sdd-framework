import C211LoadCaseFixtures

/-! Deterministic typed C211 admission/capture/staging vectors; no SQL is executed. -/
namespace C211LoadCases

open Lean Anechoic.AnechoicLoad Anechoic.Foreground Anechoic.LocalDatabase
open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

open C211LoadCaseFixtures

private def effectJson : ChangeEffect → Json
  | .created path => Json.mkObj [("operation", .str "create"), ("path", .str path)]
  | .changed path => Json.mkObj [("operation", .str "edit"), ("path", .str path)]
  | .removed path => Json.mkObj [("operation", .str "remove"), ("path", .str path)]
  | .renamed previous path => Json.mkObj [("operation", .str "move"),
      ("previous_path", .str previous), ("path", .str path)]
private def carrierJson : CarrierCapture → Json
  | .parsed row => Json.mkObj [("kind", .str "parsed"), ("filename", .str row.filename),
      ("filepath", .str row.filepath), ("header", row.header), ("content", row.content)]
  | .malformed issue => Json.mkObj [("kind", .str "malformed"), ("filename", .str issue.filename),
      ("filepath", .str issue.filepath), ("code", .str issue.code), ("message", .str issue.message)]
  | .removed path => Json.mkObj [("kind", .str "removed"), ("filepath", .str path)]
private def capturedJson (item : CapturedChange) : Json :=
  Json.mkObj [("change", effectJson item.change), ("carrier", carrierJson item.carrier)]
private def scopeJson (s : RuntimeScope) : Json :=
  Json.mkObj [("project", .str s.project), ("runtime", .str s.runtime), ("instance_id", .str s.instanceId)]
private def basisJson (b : FormalBasis) : Json := Json.mkObj [
  ("scope", scopeJson b.input.scope), ("formal_invocation_id", .str b.input.invocationId),
  ("anechoic_generation", .str b.input.anechoicGeneration),
  ("manifest_sha256", .str b.input.manifest),
  ("declared_hashes", Json.mkObj [
    ("model_manifests", .str b.input.hashes.modelManifests),
    ("templates", .str b.input.hashes.templates),
    ("component_identities", .str b.input.hashes.componentIdentities),
    ("architecture_declarations", .str b.input.hashes.architectureDeclarations)]),
  ("model_sha256", .str b.model), ("structure_sha256", .str b.structurePin),
  ("architecture_sha256", .str b.architecturePin)]
private def batchJson (b : LoaderBatch) : Json := Json.mkObj [
  ("scope", scopeJson b.scope), ("watcher_id", .str b.watcher), ("generation", .str b.generation),
  ("previous_generation", toJson b.previousGeneration), ("phase", .str (phaseTag b.phase)),
  ("covered_paths", toJson b.coveredPaths), ("basis", match b.basis with
    | none => .null
    | some basis => basisJson basis),
  ("covered_since", toJson b.coveredSince), ("covered_through", toJson b.coveredThrough),
  ("observed_changes", toJson (b.observedEffects.map effectJson))]
private def statementJson (s : SqlStatement) : Json :=
  Json.mkObj [("sql", .str s.sql), ("params", toJson s.parameters)]
private def stageJson (c : Case) : Json :=
  let tx := stage_transaction database.writer c.request c.capture.changes
  Json.mkObj [("transaction_id", .str tx.transaction_id),
    ("statements", toJson ((tx.first :: tx.rest).map statementJson))]
private def captureResult (c : Case) : String :=
  let ports : LoadPorts :=
    { capture := (fun _ => .ok c.capture),
      commit := (fun _ => { result := .error ⟨.invalid_input "unused", []⟩ }) }
  match (capture_carriers ports c.request "fixture-trace").result with
  | .ok _ => "ok"
  | .error errors => match errors.first with
    | .internal_error .invalid_capture _ => "invalid_capture"
    | _ => "other_error"
private def jsonCase (c : Case) (modelAccepts : Option Bool := none) : Json := Json.mkObj <| [
  ("name", .str c.name), ("request", Json.mkObj [("attempt_id", .str c.request.attempt_id),
    ("batch", batchJson c.request.batch)]),
  ("capture", Json.mkObj [("changes", toJson (c.capture.changes.map capturedJson)),
    ("enumerated_roots", toJson c.capture.enumerated_roots)]),
  ("start", statementJson (StageSql.start_attempt c.request.attempt_id)),
  ("fail", statementJson (StageSql.fail_attempt c.request.attempt_id)),
  ("expected", Json.mkObj [("admitted", toJson (admits_load database watcher c.request)),
    ("capture", .str (captureResult c))])] ++
  (if c.stage then [("stage", stageJson c)] else []) ++
  (modelAccepts.toList.map fun accepts => ("c213_model_accepts", toJson accepts))

private def document : Json := Json.mkObj [
  ("schema", .str "c211-load-cases/v1"),
  ("database", Json.mkObj [("scope", scopeJson database.scope),
    ("writer", Json.mkObj [("path", .str database.writer.database.path),
      ("server_instance", .str database.writer.server_instance),
      ("connection_id", .str database.writer.connection_id)])]),
  ("watcher", Json.mkObj [("scope", scopeJson watcher.scope), ("id", .str watcher.id),
    ("anechoic_roots", toJson (watcher.roots .anechoic)),
    ("implementation_roots", toJson (watcher.roots .implementation))]),
  ("cases", toJson (cases.map (fun c => jsonCase c) ++
    modelCases.map (fun (c, accepts) => jsonCase c (some accepts))))]

#guard cases.length == 25 && (cases.map (·.name)).eraseDups.length == cases.length &&
  (cases.filter (·.stage)).length == 4 &&
  cases.all (fun c => !c.stage || (admits_load database watcher c.request && captureResult c == "ok")) &&
  cases.any (fun c => c.name == "capture_reordered" && captureResult c == "invalid_capture") &&
  cases.any (fun c => c.name == "parsed_model_agnostic" && captureResult c == "ok") &&
  cases.any (fun c => c.name == "malformed_empty_code" && captureResult c == "invalid_capture")

#guard modelCases.map Prod.snd == [true, false, false] &&
  modelCases.all (fun (c, _) => admits_load database watcher c.request && captureResult c == "ok" && c.stage)

end C211LoadCases

open C211LoadCases

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected exactly one output path")
  if path.isEmpty then throw (IO.userError "output path must not be empty")
  IO.FS.writeFile path (document.compress ++ "\n")
