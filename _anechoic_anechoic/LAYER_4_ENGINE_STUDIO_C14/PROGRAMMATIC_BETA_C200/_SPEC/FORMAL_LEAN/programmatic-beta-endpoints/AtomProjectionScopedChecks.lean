import AtomProjectionScoped
import ForegroundPipelineFixtures
import atom_validation_fixtures

open Anechoic.AtomPublication Anechoic.AtomPublication.Scoped
open ForegroundPipelineFixtures
open Lean (Json toJson)

private def candidate : Candidate :=
  ⟨"atoms/one.md", "one.md", "{\"Identity\": \"source\"}", "{\"Summary\": \"Original\"}"⟩

private def entry : ScopedCase :=
  ⟨candidate, .decision, "C217", Anechoic.AtomValidationFixtures.entity_model Anechoic.Model.decision_template.ref,
    Anechoic.AtomValidationFixtures.fixture {
      template := some "decision"
      version := toJson (1 : Nat)
      include_id := true
      id := some #[.str "AN-S-100"] }, none, none⟩

private def checked : Bool := Id.run do
  let some staged := first_load.result.toOption | return false
  let basis := fixture_basis fixture_projection staged.database_commit
  let snapshot : Snapshot := ⟨basis, [candidate], "[]", "[]", "C217"⟩
  let verdict : Verdict := ⟨candidate, basis.staging_commit, basis.model_basis, basis.templates_basis,
    c213_issue entry⟩
  let changed := { candidate with content := "{\"Summary\": \"Changed\"}" }
  let bad_basis := { verdict with model_basis := "different" }
  let bad_source := { verdict with candidate := changed }
  let invalid_entry := { entry with input := Anechoic.AtomValidationFixtures.fixture {
    template := some "decision"
    version := toJson (0 : Nat)
    include_id := true
    id := some #[.str "AN-S-100"] } }
  let rejected := { verdict with issue := c213_issue invalid_entry }
  let skipped := { rejected with issue := none }
  let source_guard := exact_source_guard [candidate]
  let basis_guard := exact_basis_guard snapshot
  let outcome_guard := exact_verdict_guard [verdict]
  let program : ProjectionSqlProgram :=
    ⟨basis.model_basis, basis.staging_commit.commit_id, .install, "projected", ⟨"prepare", []⟩, []⟩
  let some statements := (guarded_statements staged.attempt_id snapshot [verdict] .install program).toOption
    | return false
  let sql := statements.map (·.sql)
  let source_index := (sql.takeWhile (· != source_guard.sql)).length
  let basis_index := (sql.takeWhile (· != basis_guard.sql)).length
  let verdict_index := (sql.takeWhile (· != outcome_guard.sql)).length
  let publish_index := (sql.takeWhile (· != publish_rows_and_rejections.sql)).length
  let ports : Ports := {
    read_snapshot := fun _ _ _ => .ok snapshot
    scope_cases := fun _ => .ok [entry]
    validate := fun _ => .ok [verdict]
    lower := fun _ _ _ => .ok program
    commit := commit_fixture }
  let issued := staged.database_commit.connection
  let other_writer := { issued with connection_id := "not-issued" }
  let unsupported : Ports := { ports with scope_cases := fun _ => .error "unsupported rule" }
  let incomplete_ports : Ports := { ports with validate := fun _ => .ok [] }
  let changed_snapshot := { snapshot with candidates := [changed] }
  let stale_source : Ports := { ports with read_snapshot := fun _ _ _ => .ok changed_snapshot }
  return source_index == 3 && basis_index == 4 &&
    source_index < verdict_index && basis_index < verdict_index && verdict_index < publish_index &&
    (publish fixture_database issued fixture_reader ports "trace" ⟨fixture_projection, staged⟩).result.isOk &&
    !(publish fixture_database other_writer fixture_reader ports "trace" ⟨fixture_projection, staged⟩).result.isOk &&
    !(publish fixture_database issued fixture_reader unsupported "trace" ⟨fixture_projection, staged⟩).result.isOk &&
    !(publish fixture_database issued fixture_reader incomplete_ports "trace" ⟨fixture_projection, staged⟩).result.isOk &&
    !(publish fixture_database issued fixture_reader stale_source "trace" ⟨fixture_projection, staged⟩).result.isOk &&
    complete snapshot [entry] [verdict] &&
    !complete snapshot [entry] [] && !complete snapshot [entry] [verdict, verdict] &&
    !complete snapshot [entry] [bad_basis] && !complete snapshot [entry] [bad_source] &&
    !complete snapshot [{ entry with component_id := "C999" }] [verdict] &&
    c213_issue invalid_entry != none && complete snapshot [invalid_entry] [rejected] &&
    !complete snapshot [invalid_entry] [skipped] &&
    source_guard.sql.contains "e.content IS DISTINCT FROM a.content" &&
    source_guard.parameters != (exact_source_guard [changed]).parameters &&
    basis_guard.sql.contains "canon.mrt_resolved_templates" &&
    outcome_guard.sql.contains "e.message IS DISTINCT FROM a.message" &&
    admitted_snapshot ⟨fixture_projection, staged⟩ snapshot &&
    !admitted_snapshot ⟨fixture_projection, staged⟩
      { snapshot with basis := { basis with model_basis := "different" } }

#guard checked
