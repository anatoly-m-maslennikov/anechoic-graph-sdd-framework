import RuntimeEndpoint
import FormalProcessing
import LocalDatabase

namespace Anechoic.Programmatic.RuntimeHashDiscovery

open FormalSpec RuntimeEndpoint
open Anechoic.LocalDatabase (SqlStatement)
open Endpoint (FormalKind FormalTrigger FormalSectionRow sectionBuilder formalBuilderOrder)

structure HashSnapshot where
  scope : RuntimeScope
  database : DatabaseTarget
  current : List FormalSectionRow
  last_handled : List FormalSectionRow

structure HashDiff where
  scope : RuntimeScope
  database : DatabaseTarget
  valid : Bool
  builders : List FormalKind

/-- Read one row from the exact SQL statement. Decode builder ranks in formalBuilderOrder. -/
abbrev ReadHashes := RuntimeScope → SqlStatement → Except DatabaseFailure HashDiff

def pending_formal_work_sql : SqlStatement :=
  ⟨r#"WITH routes(section, builder_rank) AS (
    VALUES ('formal_claim', 0), ('identity', 1), ('access', 2),
           ('contract', 2), ('solution', 2), ('formal_endpoints', 1)
), hash_rows AS (
    SELECT id, section, version, hash, true AS live FROM atom_processor.mrt_current_hashes
    UNION ALL
    SELECT id, section, version, hash, false AS live FROM canon.ops_canon_applied
), keyed AS (
    SELECT id, section,
           count(*) FILTER (WHERE live) AS live_count,
           count(*) FILTER (WHERE NOT live) AS applied_count,
           max(hash) FILTER (WHERE live) AS live_hash,
           max(hash) FILTER (WHERE NOT live) AS applied_hash,
           bool_and(coalesce(version > 0 AND regexp_matches(id, '[^\x09\x0A\x0D\x20]') AND regexp_matches(hash, '[^\x09\x0A\x0D\x20]'), false)) AS valid
    FROM hash_rows GROUP BY id, section
)
SELECT coalesce(bool_and(keyed.valid AND live_count <= 1 AND applied_count <= 1
                         AND builder_rank IS NOT NULL), true) AS valid,
       coalesce(list(DISTINCT builder_rank ORDER BY builder_rank)
                FILTER (WHERE live_hash IS DISTINCT FROM applied_hash AND builder_rank IS NOT NULL),
                []::INTEGER[]) AS builder_ranks
FROM keyed LEFT JOIN routes USING (section);"#, []⟩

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

def valid_hash_rows (rows : List FormalSectionRow) : Bool :=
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

def discover_triggers_from (statement : SqlStatement) (state : RuntimeState) (read : ReadHashes)
    (trace : String) (scope : RuntimeScope) : Reply (List FormalTrigger) := do
  let some boot := state.config | throw (.invalid_input "Invalid Project scope")
  if boot.scope != scope then throw (.invalid_input "Invalid Project scope")
  if !state.foregroundReadyFor scope then pure []
  else
    match read scope statement with
    | .error cause => throw (.internal_error (.hash_read_failed cause) trace)
    | .ok diff =>
      if diff.scope != scope || diff.database != boot.database || !diff.valid ||
          diff.builders != formalBuilderOrder.filter diff.builders.contains then
        throw (.internal_error .invalid_hash_snapshot trace)
      pure (diff.builders.map (FormalTrigger.mk scope.project))

def discover_owned_triggers (state : RuntimeState) (read : ReadHashes) (trace : String)
    (scope : RuntimeScope) : Reply (List FormalTrigger) :=
  discover_triggers_from pending_formal_work_sql state read trace scope

end Anechoic.Programmatic.RuntimeHashDiscovery
