import RuntimeHashDiscovery
import CanonOwnedTables

namespace Anechoic.Programmatic.RuntimeHashDiscovery.PerBuilder

open FormalSpec RuntimeEndpoint
open Anechoic.LocalDatabase (SqlStatement)
open Endpoint (FormalTrigger)

def pending_formal_work_sql : SqlStatement :=
  ⟨r#"WITH routes(section, owner, builder_rank) AS (
    VALUES ('formal_claim', 'C213', 0), ('identity', 'C214', 1),
           ('formal_endpoints', 'C214', 1), ('access', 'C215', 2),
           ('contract', 'C215', 2), ('solution', 'C215', 2)
), applied AS (
    SELECT 'C213' AS owner, id, section, version, hash FROM canon.ops_model_applied
    UNION ALL SELECT 'C214', id, section, version, hash FROM canon.ops_structure_applied
    UNION ALL SELECT 'C215', id, section, version, hash FROM canon.ops_formal_spec_applied
), hash_rows AS (
    SELECT routes.owner, routes.builder_rank, live.id, live.section, live.version, live.hash, true AS live,
           routes.owner IS NOT NULL AS routed
    FROM atom_processor.mrt_current_hashes AS live LEFT JOIN routes USING (section)
    UNION ALL
    SELECT applied.owner, routes.builder_rank, applied.id, applied.section, applied.version, applied.hash, false,
           coalesce(applied.owner = routes.owner, false)
    FROM applied LEFT JOIN routes USING (section)
), keyed AS (
    SELECT owner, id, section, builder_rank,
           count(*) FILTER (WHERE live) AS live_count,
           count(*) FILTER (WHERE NOT live) AS applied_count,
           max(hash) FILTER (WHERE live) AS live_hash,
           max(hash) FILTER (WHERE NOT live) AS applied_hash,
           bool_and(coalesce(routed AND version > 0 AND regexp_matches(id, '[^\x09\x0A\x0D\x20]')
               AND regexp_matches(hash, '[^\x09\x0A\x0D\x20]'), false)) AS row_valid
    FROM hash_rows GROUP BY owner, id, section, builder_rank
), result AS (
    SELECT coalesce(bool_and(row_valid AND live_count <= 1 AND applied_count <= 1), true) AS valid,
           coalesce(list(DISTINCT builder_rank ORDER BY builder_rank)
               FILTER (WHERE live_hash IS DISTINCT FROM applied_hash AND builder_rank IS NOT NULL),
               []::INTEGER[]) AS pending
    FROM keyed
)
SELECT valid, CASE WHEN valid THEN pending ELSE []::INTEGER[] END AS builder_ranks FROM result"#, []⟩

def access : Api.Access where
  imports := [.db_adapter .ro]
  db.ro := Endpoint.CanonOwnedTables.runtimeReads

def contract (binding : Api.IpcBinding) : RuntimeEndpoint.Contract access where
  binding := binding
  call_scope := .project_runtime_instance
  caller := .only [.component (displayName .engineRuntime)]
  input := .call "find_pending_formal_work" RuntimeScope
  output := Reply (List FormalTrigger)
  typed_errors := typed_errors (List FormalTrigger)
  side_effects := .none
  owner_effect := .discover_formal_triggers

def discover (state : RuntimeState) (read : ReadHashes) (trace : String)
    (scope : RuntimeScope) : Reply (List FormalTrigger) :=
  discover_triggers_from pending_formal_work_sql state read trace scope

end Anechoic.Programmatic.RuntimeHashDiscovery.PerBuilder
