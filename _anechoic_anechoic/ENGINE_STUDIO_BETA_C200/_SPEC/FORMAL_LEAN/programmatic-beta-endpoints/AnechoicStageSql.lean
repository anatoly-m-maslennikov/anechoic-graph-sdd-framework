import Lean.Data.Json.FromToJson
import DatabaseSolutionSteps
import Intake
import ForegroundTransactions

namespace Anechoic.AnechoicLoad.StageSql

open Anechoic.LocalDatabase (SqlStatement TransactionRequest TransactionObservation)
open Anechoic.Foreground (ProjectDatabase)
open Lean (Json toJson)

def start_attempt (attempt_id : String) : SqlStatement :=
  ⟨"INSERT INTO anechoic_loader.stg_ops_load_attempts " ++
    "(attempt_id, status) VALUES (?, 'started');", [toJson attempt_id]⟩

def fail_attempt (attempt_id : String) : SqlStatement :=
  ⟨"WITH failed AS (UPDATE anechoic_loader.stg_ops_load_attempts SET status = 'failed' " ++
    "WHERE attempt_id = ? AND status = 'started' RETURNING attempt_id) " ++
    "SELECT CASE WHEN count(*) = 1 THEN true ELSE error('Invalid failed load attempt') END FROM failed;",
    [toJson attempt_id]⟩

def finish_attempt (attempt_id generation : String) (previous : Option String) (foreground : Bool) : SqlStatement :=
  ⟨"WITH staged AS (UPDATE anechoic_loader.stg_ops_load_attempts SET status = 'done', " ++
    "generation = ?, generation_no = (SELECT COALESCE(max(generation_no), 0) + 1 " ++
    "FROM anechoic_loader.stg_ops_load_attempts), retained = true " ++
    "WHERE attempt_id = ? AND status = 'started' AND " ++
    "((?::BOOLEAN AND ?::VARCHAR IS NULL) OR (NOT ?::BOOLEAN AND ?::VARCHAR = " ++
    "(SELECT generation FROM anechoic_loader.stg_ops_load_attempts " ++
    "WHERE status = 'done' ORDER BY generation_no DESC LIMIT 1))) RETURNING generation_no) " ++
    "SELECT CASE WHEN count(*) = 1 THEN true ELSE error('Invalid staged generation or predecessor') END FROM staged;",
    [toJson generation, toJson attempt_id, toJson foreground, toJson previous, toJson foreground, toJson previous]⟩

def write_versions (attempt_id : String) (foreground : Bool) (rows : Json) : List SqlStatement :=
  let serial := "(SELECT generation_no FROM anechoic_loader.stg_ops_load_attempts WHERE attempt_id = ?)"
  -- DuckDB's JSON transform otherwise turns JSON null into SQL NULL.
  [⟨"CREATE TEMP TABLE c211_capture AS SELECT filepath, filename, " ++
      "coalesce(header, 'null'::JSON) AS header, coalesce(content, 'null'::JSON) AS content FROM " ++
      "(SELECT unnest(carrier) FROM (SELECT unnest(json_transform_strict(?::JSON, " ++
      "'[{\"filepath\":\"VARCHAR\",\"filename\":\"VARCHAR\",\"header\":\"JSON\",\"content\":\"JSON\"}]')) AS carrier));",
      [toJson rows.compress]⟩,
   ⟨"UPDATE anechoic_loader.stg_atoms AS old SET valid_until = " ++ serial ++
      " WHERE old.valid_until IS NULL AND (EXISTS " ++
      "(SELECT 1 FROM temp.main.c211_capture AS captured WHERE captured.filepath = old.filepath " ++
      "AND (captured.filename IS DISTINCT FROM old.filename OR captured.header IS DISTINCT FROM old.header " ++
      "OR captured.content IS DISTINCT FROM old.content)) OR " ++
      "(?::BOOLEAN AND NOT EXISTS (SELECT 1 FROM temp.main.c211_capture AS captured WHERE captured.filepath = old.filepath)));",
      [toJson attempt_id, toJson foreground]⟩,
   ⟨"INSERT INTO anechoic_loader.stg_atoms (filepath, valid_from, filename, header, content) " ++
      "SELECT captured.filepath, " ++ serial ++ ", captured.filename, captured.header, captured.content " ++
      "FROM temp.main.c211_capture AS captured WHERE captured.filename IS NOT NULL AND NOT EXISTS (" ++
      "SELECT 1 FROM anechoic_loader.stg_atoms AS prior WHERE prior.filepath = captured.filepath AND prior.valid_until IS NULL);",
      [toJson attempt_id]⟩,
   ⟨"DROP TABLE temp.main.c211_capture;", []⟩]

def pin_generation (attempt_id generation : String) : SqlStatement :=
  ⟨"CREATE TEMP TABLE c217_staging_pin AS SELECT CASE WHEN count(*) = 1 THEN max(generation_no) " ++
    "ELSE error('Exact staged generation is unavailable') END AS generation_no " ++
    "FROM anechoic_loader.stg_ops_load_attempts " ++
    "WHERE attempt_id = ? AND generation = ? AND status = 'done' AND retained;", [toJson attempt_id, toJson generation]⟩

def staged_rows : SqlStatement :=
  ⟨"CREATE TEMP VIEW c217_staged_atoms AS SELECT s.filename, s.filepath, s.header, s.content " ++
    "FROM anechoic_loader.stg_atoms AS s CROSS JOIN temp.main.c217_staging_pin AS p " ++
    "WHERE s.valid_from <= p.generation_no AND (s.valid_until IS NULL OR p.generation_no < s.valid_until);", []⟩

open Anechoic.Programmatic (BootInput RuntimeScope RuntimeState WorkQueue permitsStagingCleanup)

structure StagingRelease where
  private mk ::
  scope : RuntimeScope
  generation : String
  transaction : TransactionRequest

def release_generation (runtime : RuntimeState) (queues : List WorkQueue) (database : ProjectDatabase)
    (retained : List String) (attempt_id generation : String) : Except String (RuntimeState × StagingRelease) := do
  unless runtime.config.map BootInput.scope == some database.scope && runtime.stagingRelease.isNone &&
      retained.contains generation && !attempt_id.isEmpty && !generation.isEmpty &&
      permitsStagingCleanup runtime queues (retained.filter (· != generation)) [generation] do
    throw "Runtime has not released the staged generation"
  let retire : SqlStatement := ⟨"WITH released AS (UPDATE anechoic_loader.stg_ops_load_attempts SET retained = false " ++
      "WHERE attempt_id = ? AND generation = ? AND status = 'done' AND retained " ++
      "AND generation_no < (SELECT max(generation_no) FROM anechoic_loader.stg_ops_load_attempts) " ++
      "RETURNING generation_no) SELECT CASE WHEN count(*) = 1 THEN true " ++
      "ELSE error('Staged generation is unavailable or still current') END FROM released;",
      [toJson attempt_id, toJson generation]⟩
  let prune : SqlStatement := ⟨"DELETE FROM anechoic_loader.stg_atoms AS s WHERE s.valid_until IS NOT NULL " ++
      "AND NOT EXISTS (SELECT 1 FROM anechoic_loader.stg_ops_load_attempts AS g " ++
      "WHERE g.retained AND s.valid_from <= g.generation_no AND g.generation_no < s.valid_until);", []⟩
  let transaction : TransactionRequest := ⟨database.writer, attempt_id ++ "/release", retire, [prune]⟩
  return ({ runtime with stagingRelease := some (generation, transaction.transaction_id) },
    ⟨database.scope, generation, transaction⟩)

inductive ReleaseSettlement where
  | retain_reservation | retired | aborted
  deriving DecidableEq

def settle_generation_release (runtime : RuntimeState) (release : StagingRelease)
    (observation : TransactionObservation) : Option (RuntimeState × ReleaseSettlement) := do
  if runtime.config.map BootInput.scope != some release.scope ||
      runtime.stagingRelease != some (release.generation, release.transaction.transaction_id) then none
  else
    let observed := observation.settlement release.transaction
    let outcome := match observed with
      | some .succeeded => ReleaseSettlement.retired
      | some .failed => .aborted
      | some .unknown | none => .retain_reservation
    let next := if FormalSpec.Api.owner_can_release observed then
      { runtime with stagingRelease := none }
    else runtime
    some (next, outcome)

end Anechoic.AnechoicLoad.StageSql
