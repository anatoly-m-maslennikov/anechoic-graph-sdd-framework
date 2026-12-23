import AtomProjectionSolution

/-! Scoped validation and guarded publication for AN-S-5364@4. -/
namespace Anechoic.AtomPublication.Scoped

open FormalSpec Anechoic.AtomPublication Anechoic.Foreground
open Anechoic.AnechoicLoad (StagingCommit)
open Anechoic.LocalDatabase (Connection CommitReceipt SqlStatement)
open Anechoic.Model (ModelEntity ParentKindResolver RelationKindResolver validate_entity_instance)
open Anechoic.Programmatic.Endpoint (AtomProjectionRequest)
open Lean (Json toJson)

/-- An unmodified, native read of a row in the exact retained C211 generation. -/
structure Candidate where
  path : String
  filename : String
  /-- Preserve the exact DuckDB `CAST(header AS VARCHAR)` text; validation parses a copy. -/
  header : String
  content : String
  deriving BEq

structure Snapshot where
  basis : ProjectionBasis
  candidates : List Candidate
  /-- Exact native RO text of the complete ordered JSON row images, as produced
      by `exact_basis_guard`. Never reserialize the text used as the write pin. -/
  model_rows : String
  template_rows : String
  fixture_component_id : String

inductive BootstrapKind where
  | decision
  | modelDeclaration

/-- The scoped adapter must construct this input from the retained carrier and installed
    Model/Templates. A missing kind, unsupported rule, or unresolved fixture component is
    an error for the whole batch, not an omitted candidate. No Formal Declaration is run. -/
structure ScopedCase where
  candidate : Candidate
  bootstrap_kind : BootstrapKind
  component_id : String
  entity : ModelEntity
  input : Json
  resolve_parent_kind : Option ParentKindResolver
  resolve_relation_kind : Option RelationKindResolver

structure ValidationBatch where
  request : AtomProjectionRequest
  staging_commit : CommitReceipt
  model_basis : String
  templates_basis : String
  cases : List ScopedCase

/-- An external verified outcome is keyed and bound to the full source, receipt, and basis. -/
structure Verdict where
  candidate : Candidate
  staging_commit : CommitReceipt
  model_basis : String
  templates_basis : String
  issue : Option String

structure Ports where
  read_snapshot : Connection .ro → StagingCommit → AtomProjectionRequest → Except String Snapshot
  scope_cases : Snapshot → Except String (List ScopedCase)
  validate : ValidationBatch → Except String (List Verdict)
  /-- A separate, not yet implemented lowering bridge; it may refuse unsupported rules. -/
  lower : ProjectionBasis → List Verdict → ProjectionMode → Except String ProjectionSqlProgram
  commit : Anechoic.LocalDatabase.TransactionRequest → Anechoic.LocalDatabase.DatabaseReply CommitReceipt

/-- Typed public-solution signature for the scoped C213 validation handoff. -/
def solution_type (contract : Api.IpcContract Anechoic.AtomPublication.access) : Type :=
  ProjectDatabase → Connection .rw → Connection .ro → Ports → String → contract.input.parameters → contract.output

/-- Reference semantics of the already compiled C213 instance validator. The scoped adapter
    must supply the selected ModelEntity, instance JSON and pinned fixture resolvers. -/
def c213_issue (entry : ScopedCase) : Option String :=
  match validate_entity_instance entry.entity entry.input entry.resolve_parent_kind entry.resolve_relation_kind with
  | .ok () => none
  | .error diagnostic => some diagnostic

def complete (snapshot : Snapshot) (cases : List ScopedCase) (verdicts : List Verdict) : Bool :=
  let basis := snapshot.basis
  let candidates := snapshot.candidates
  candidates.all (fun c => !c.path.trimAscii.isEmpty) &&
    (candidates.map (·.path)).eraseDups.length == candidates.length &&
    cases.length == candidates.length && verdicts.length == candidates.length &&
    cases.all (fun entry => candidates.countP (·.path == entry.candidate.path) == 1 &&
      candidates.contains entry.candidate && entry.component_id == snapshot.fixture_component_id) &&
    (cases.map (·.candidate.path)).eraseDups.length == cases.length &&
    verdicts.all (fun verdict =>
      cases.countP (·.candidate.path == verdict.candidate.path) == 1 &&
      cases.any (fun entry => entry.candidate == verdict.candidate &&
        verdict.issue == c213_issue entry) &&
      verdict.staging_commit.connection == basis.staging_commit.connection &&
      verdict.staging_commit.transaction_id == basis.staging_commit.transaction_id &&
      verdict.staging_commit.commit_id == basis.staging_commit.commit_id &&
      verdict.model_basis == basis.model_basis && verdict.templates_basis == basis.templates_basis) &&
    (verdicts.map (·.candidate.path)).eraseDups.length == verdicts.length

def admitted_snapshot (input : ProjectionInput) (snapshot : Snapshot) : Bool :=
  let basis := snapshot.basis
  let committed := input.staged.database_commit
  basis.request == input.request && basis.staged_generation == input.request.anechoicGeneration &&
    basis.staging_commit.connection == committed.connection &&
    basis.staging_commit.transaction_id == committed.transaction_id &&
    basis.staging_commit.commit_id == committed.commit_id && basis.model_basis == input.request.model &&
    basis.templates_basis == input.request.model &&
    !snapshot.model_rows.trimAscii.isEmpty && !snapshot.template_rows.trimAscii.isEmpty &&
    !snapshot.fixture_component_id.trimAscii.isEmpty

private def image (candidate : Candidate) : Json :=
  Json.mkObj [("path", toJson candidate.path), ("filename", toJson candidate.filename),
    ("header", toJson candidate.header), ("content", toJson candidate.content)]

/-- Both SQL statements run in the same native C217 write transaction as publication.
    The first compares every row, including filename/header/content, in both directions.
    The second checks entire installed row images, not just a Model basis string. -/
def exact_source_guard (candidates : List Candidate) : SqlStatement :=
  ⟨"WITH expected AS (SELECT unnest(row) FROM (SELECT unnest(json_transform_strict(?::JSON, " ++
    "'[{\"path\":\"VARCHAR\",\"filename\":\"VARCHAR\",\"header\":\"VARCHAR\",\"content\":\"VARCHAR\"}]')) AS row)), " ++
    "actual AS (SELECT filepath AS path, filename, header::VARCHAR AS header, " ++
    "content::VARCHAR AS content FROM temp.main.c217_staged_atoms) " ++
    "SELECT CASE WHEN (SELECT count(*) FROM expected) <> (SELECT count(*) FROM actual) " ++
    "OR EXISTS (SELECT 1 FROM expected AS e FULL OUTER JOIN actual AS a ON e.path = a.path " ++
    "WHERE e.path IS NULL OR a.path IS NULL OR e.filename IS DISTINCT FROM a.filename " ++
    "OR e.header IS DISTINCT FROM a.header OR e.content IS DISTINCT FROM a.content) " ++
    "THEN error('Retained Atom candidate contents changed') ELSE true END;",
    [toJson (toJson (candidates.map image)).compress]⟩

def exact_basis_guard (snapshot : Snapshot) : SqlStatement :=
  ⟨"SELECT CASE WHEN coalesce((SELECT to_json(list(to_json(m) ORDER BY to_json(m)::VARCHAR)) " ++
    "FROM canon.mrt_model AS m), '[]'::JSON)::VARCHAR IS DISTINCT FROM ?::VARCHAR OR " ++
    "coalesce((SELECT to_json(list(to_json(t) ORDER BY to_json(t)::VARCHAR)) " ++
    "FROM canon.mrt_resolved_templates AS t), '[]'::JSON)::VARCHAR IS DISTINCT FROM ?::VARCHAR " ++
    "THEN error('Installed Model or Templates changed') ELSE true END;",
    [toJson snapshot.model_rows, toJson snapshot.template_rows]⟩

private def verdict_image (verdict : Verdict) : Json :=
  Json.mkObj [("path", toJson verdict.candidate.path),
    ("code", verdict.issue.map (fun _ => toJson "instance_invalid") |>.getD .null),
    ("message", verdict.issue.map toJson |>.getD .null)]

/-- Lowering must consume the verified outcomes rather than silently recompute or skip them. -/
def exact_verdict_guard (verdicts : List Verdict) : SqlStatement :=
  ⟨"WITH expected AS (SELECT unnest(row) FROM (SELECT unnest(json_transform_strict(?::JSON, " ++
    "'[{\"path\":\"VARCHAR\",\"code\":\"VARCHAR\",\"message\":\"VARCHAR\"}]')) AS row)) " ++
    "SELECT CASE WHEN (SELECT count(*) FROM expected) <> (SELECT count(*) FROM temp.main.c217_attempts) " ++
    "OR EXISTS (SELECT 1 FROM expected AS e FULL OUTER JOIN temp.main.c217_attempts AS a ON e.path = a.path " ++
    "WHERE e.path IS NULL OR a.path IS NULL OR e.code IS DISTINCT FROM a.code " ++
    "OR e.message IS DISTINCT FROM a.message) " ++
    "THEN error('Projection outcomes disagree with verified C213 verdicts') ELSE true END;",
    [toJson (toJson (verdicts.map verdict_image)).compress]⟩

/-- Reuse @3's schema, stage pin, coverage and publication SQL without importing this
    scoped module into the legacy transaction model. The additional preflight guards run before publication. -/
def guarded_statements (attempt_id : String) (snapshot : Snapshot) (verdicts : List Verdict)
    (mode : ProjectionMode) (program : ProjectionSqlProgram) : Except String (List SqlStatement) := do
  let basis := snapshot.basis
  let columns ← Schema.columns basis.entities (basis.templates.flatMap ProjectionTemplate.column_headings)
  let retained : RetainedStage := ⟨attempt_id, basis.staged_generation, basis.staging_commit.commit_id⟩
  let statements ← projection_statements columns basis.model_basis retained mode program basis.templates
  let before := statements.take 3
  let after := statements.drop 3
  let guarded := before ++ [exact_source_guard snapshot.candidates, exact_basis_guard snapshot] ++ after
  let publication := publish_rows_and_rejections.sql
  let prior_steps := guarded.takeWhile (·.sql != publication)
  unless prior_steps.length < guarded.length do throw "Missing publication boundary"
  return prior_steps ++ [exact_verdict_guard verdicts] ++ guarded.drop prior_steps.length

/-- Formal @4 flow only. The read and validation ports are obligations of a future
    implementation; this is not a live C213 driver or a complete validation bridge. -/
def publish (database : ProjectDatabase) (issued_staging_writer : Connection .rw)
    (reader : Connection .ro) (ports : Ports) (trace : String) (input : ProjectionInput) :
    PipelineReply ProjectionCommit := Id.run do
  unless input.staged.database_commit.connection == issued_staging_writer &&
      issued_staging_writer.matches database.writer.database database.writer.server_instance &&
      issued_staging_writer.connection_id != database.writer.connection_id &&
      reader.connection_id != issued_staging_writer.connection_id &&
      admits_projection database reader input do
    return .failure (.invalid_input "Expected the issued C211 staging writer and matching Project database")
  let .ok snapshot := ports.read_snapshot reader input.staged input.request
    | return .failure (.internal_error .wrong_snapshot trace)
  unless admitted_snapshot input snapshot do return .failure (.internal_error .wrong_snapshot trace)
  let .ok cases := ports.scope_cases snapshot
    | return .failure (.internal_error (.projection_rule_unavailable "Unsupported scoped validation rule") trace)
  let batch : ValidationBatch := ⟨input.request, snapshot.basis.staging_commit,
    snapshot.basis.model_basis, snapshot.basis.templates_basis, cases⟩
  let .ok verdicts := ports.validate batch
    | return .failure (.internal_error (.projection_rule_unavailable "C213 validation unavailable") trace)
  unless complete snapshot cases verdicts do
    return .failure (.internal_error (.projection_rule_unavailable "Incomplete or unverified C213 coverage") trace)
  let basis := snapshot.basis
  let columns_and_mode := do
    let columns ← Schema.columns basis.entities (basis.templates.flatMap ProjectionTemplate.column_headings)
    projection_mode (Schema.create_table columns) basis.model_basis input.staged.batch_commit.receipt basis.installed
  let .ok mode := columns_and_mode
    | return .failure (.internal_error (.projection_shape "Unsupported scoped projection shape") trace)
  let .ok program := ports.lower basis verdicts mode
    | return .failure (.internal_error (.projection_rule_unavailable "Scoped SQL lowering unavailable") trace)
  let .ok statements := guarded_statements input.staged.attempt_id snapshot verdicts mode program
    | return .failure (.internal_error (.projection_shape "Scoped publication plan refused") trace)
  let legacy : ProjectionPorts := {
    read_basis := (fun _ _ _ => .ok basis)
    compile_sql := (fun _ _ _ => .ok program)
    commit := ports.commit }
  return commit_projection database legacy input.request (program.generation, statements) trace

end Anechoic.AtomPublication.Scoped
