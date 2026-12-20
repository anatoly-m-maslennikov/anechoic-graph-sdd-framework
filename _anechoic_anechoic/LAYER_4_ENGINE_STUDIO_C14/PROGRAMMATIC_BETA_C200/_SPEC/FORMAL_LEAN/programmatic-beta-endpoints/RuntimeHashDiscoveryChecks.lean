open Anechoic.Programmatic Anechoic.Programmatic.RuntimeHashDiscovery
open Anechoic.Programmatic.Endpoint (FormalSectionRow FormalKind sectionBuilder)

theorem covers_admitted_section (manifest : ManifestKind) (part : Section) (result : FormalKind)
    (assigned : sectionBuilder manifest part = some result) : section_kind part = some result := by
  cases manifest <;> cases part <;> simp_all [section_kind, sectionBuilder, defaultSectionOwner]

private def row (id : String) (part : Section) (hash : String) (version : Nat := 1) : FormalSectionRow :=
  { key := ⟨id, part⟩, hash := hash, atomVersion := version, updatedAt := "timestamp" }

private def current_rows :=
  [row "contract" .contract "new", row "model" .formalClaim "new", row "model-2" .formalClaim "new",
    row "prose-edit" .identity "same" 2]

private def applied_rows :=
  [row "contract" .contract "old", row "removed-component" .identity "old", row "prose-edit" .identity "same"]

private def hash_snapshot : HashSnapshot := ⟨runtimeScope, startupInput.database, current_rows, applied_rows⟩

private def read_fixture (snapshot : HashSnapshot) : ReadHashes :=
  fun _ statement => .ok ⟨snapshot.scope, snapshot.database,
    statement.sql == pending_formal_work_sql.sql &&
      valid_hash_rows snapshot.current && valid_hash_rows snapshot.last_handled,
    changed_builders snapshot⟩

private def ready_state : RuntimeState := (run shipped startupInput {} bootstrapReady).getD {}

#guard match _root_.find_pending_formal_work ready_state (read_fixture hash_snapshot) "trace" runtimeScope with
  | .ok found => found.map (·.kind) == [.model, .structureIdentity, .architecture]
  | .error _ => false

#guard
  let single := { hash_snapshot with
    current := [row "prose-edit" .identity "same" 2]
    last_handled := [row "prose-edit" .identity "same"] }
  match _root_.find_pending_formal_work ready_state (read_fixture single) "trace" runtimeScope with
  | .ok [] => true
  | _ => false

#guard match _root_.find_pending_formal_work ready_state
    (read_fixture { hash_snapshot with database := { startupInput.database with storageId := "foreign" } })
    "trace" runtimeScope with
  | .error (.internal_error .invalid_hash_snapshot "trace") => true
  | _ => false

#guard match _root_.find_pending_formal_work ready_state
    (read_fixture { hash_snapshot with current := current_rows ++ current_rows })
    "trace" runtimeScope with
  | .error (.internal_error .invalid_hash_snapshot "trace") => true
  | _ => false

#guard match _root_.find_pending_formal_work { ready_state with foreground := none }
    (read_fixture hash_snapshot) "trace" runtimeScope with
  | .ok [] => true
  | _ => false

private def queues_only_on_section_changes (part : Section) (builder : FormalKind) : Bool :=
  let body := row "AN-S-123" .solution "same-body"
  let before := row "AN-S-123" part "before"
  let after := row "AN-S-123" part "after"
  let run := fun (live prior : List FormalSectionRow) =>
    (_root_.find_pending_formal_work ready_state
      (read_fixture { hash_snapshot with current := body :: live, last_handled := body :: prior })
      "trace" runtimeScope).toOption.map (·.map (·.kind))
  run [before] [] == some [builder] &&
    run [after] [before] == some [builder] &&
    run [] [after] == some [builder] &&
    run [{ after with atomVersion := 2 }] [after] == some []

#guard queues_only_on_section_changes .formalEndpoints .structureIdentity
#guard queues_only_on_section_changes .access .architecture
