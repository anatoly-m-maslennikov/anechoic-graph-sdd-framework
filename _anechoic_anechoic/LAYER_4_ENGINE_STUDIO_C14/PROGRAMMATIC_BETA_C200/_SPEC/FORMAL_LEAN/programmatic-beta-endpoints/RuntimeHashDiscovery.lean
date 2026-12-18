import RuntimeEndpoint
import FormalProcessing

namespace Anechoic.Programmatic.RuntimeHashDiscovery

open FormalSpec RuntimeEndpoint
open Endpoint (FormalKind FormalTrigger FormalSectionRow sectionBuilder formalBuilderOrder)

structure HashSnapshot where
  scope : RuntimeScope
  database : DatabaseTarget
  current : List FormalSectionRow
  last_handled : List FormalSectionRow

/-- The DB Adapter returns both complete row sets from one read snapshot. -/
abbrev ReadHashes := RuntimeScope → Except DatabaseFailure HashSnapshot

def access : Api.Access where
  imports := [.db_adapter .ro]
  db.ro := ["atom_processor.mrt_current_hashes", "canon.ops_canon_applied"]

def contract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component (displayName .engineRuntime)]
  input := .call "find_pending_formal_work" RuntimeScope
  output := Reply (List FormalTrigger)
  typed_errors := typed_errors (List FormalTrigger)
  side_effects := .none
  owner_effect := .discover_formal_triggers

def solution_type (contract : RuntimeEndpoint.Contract access) : Type :=
  RuntimeState → ReadHashes → String → contract.input.parameters → contract.output

-- The manifest classes are witnesses for the existing section-to-builder rules.
def section_kind (part : Section) : Option FormalKind :=
  ([ManifestKind.model, .component, .endpoint, .solution]).findSome? (fun manifest => sectionBuilder manifest part)

private def row_hash (rows : List FormalSectionRow) (key : SectionKey) : Option String :=
  (rows.find? (·.key == key)).map (·.hash)

private def valid_hash_rows (rows : List FormalSectionRow) : Bool :=
  let keys := rows.map (·.key)
  keys.eraseDups.length == keys.length &&
    rows.all (fun row => row.atomVersion > 0 && !row.key.atomId.trimAscii.isEmpty &&
      !row.hash.trimAscii.isEmpty && (section_kind row.key.part).isSome)

def changed_builders (snapshot : HashSnapshot) : List FormalKind :=
  let keys := (snapshot.current.map (·.key) ++ snapshot.last_handled.map (·.key)).eraseDups
  let changed := keys.filterMap fun key =>
    if row_hash snapshot.current key != row_hash snapshot.last_handled key then section_kind key.part
    else none
  formalBuilderOrder.filter changed.contains

def discover_owned_triggers (state : RuntimeState) (read : ReadHashes) (trace : String)
    (scope : RuntimeScope) : Reply (List FormalTrigger) := do
  let some boot := state.config | throw (.invalid_input "Invalid Project scope")
  if boot.scope != scope then throw (.invalid_input "Invalid Project scope")
  if !state.foregroundReadyFor scope then pure []
  else
    match read scope with
    | .error cause => throw (.internal_error (.hash_read_failed cause) trace)
    | .ok snapshot =>
      if snapshot.scope != scope || snapshot.database != boot.database ||
          !valid_hash_rows snapshot.current || !valid_hash_rows snapshot.last_handled then
        throw (.internal_error .invalid_hash_snapshot trace)
      pure ((changed_builders snapshot).map (FormalTrigger.mk scope.project))

end Anechoic.Programmatic.RuntimeHashDiscovery
