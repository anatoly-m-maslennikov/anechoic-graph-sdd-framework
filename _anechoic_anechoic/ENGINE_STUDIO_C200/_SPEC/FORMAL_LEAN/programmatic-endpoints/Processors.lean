import StudioShapes

namespace Anechoic.Programmatic.Endpoint

def schemaBasisFields : List (String × Shape) :=
  [("scope", .record scopeFields []), ("database", .text), ("storage_id", .text),
   ("opening_invocation_id", .text), ("schema_version", .text)]

def prepare_schema : Contract :=
  contract .processors "prepare_schema" .setupSchema .internal [.component .engineRuntime]
    { required := schemaBasisFields ++ [("migration_basis", digest)] }
    (.record (schemaBasisFields ++ [("publisher", .literal "processors"), ("tables_commit", digest),
      ("writer_opening_invocation_id", .text), ("schema_sql_invocation_id", .text),
      ("schema_transaction_id", .text), ("installed_role_catalog", digest),
      ("settlement", .literal "committed"), ("tables", .array boundTable),
      ("ingestion_issue_tables", .array boundTable)]) [])
    [success [.database], failure [.invalidBasis, .sql, .validation], uncertainty]

/-- Coordinate cleanup of unpinned generations. Each table owner deletes its own rows. -/
def cleanup_staging : Contract :=
  contract .processors "cleanup_staging" .manageRetention .internal [.component .engineRuntime]
    { required := [("before_generation", .text), ("retained_generations", strings)] } (.record [("removed_generations", strings)] [])
    [success [.staging], failure [.sql, .invalidBasis], uncertainty]

/-- Coordinate policy evaluation and require settlement from the affected table owners. -/
def apply_retention : Contract :=
  contract .processors "apply_retention" .manageRetention .internal [.component .engineRuntime]
    { required := [("policy_pin", .text), ("tables", strings)] } (.record [("settled_tables", strings)] [])
    [success [.database], failure [.sql, .invalidBasis], uncertainty]

def projectManifestCommitFields : List (String × Shape) :=
  [("scope", .record scopeFields []), ("publisher", .literal "processors"),
   ("previous_manifest_sha256", digest), ("manifest_sha256", digest),
   ("anechoic_generation", digest), ("tables_commit", digest),
   ("settlement", .literal "committed")]

def publish_project_manifest : Contract :=
  contract .processors "publish_project_manifest" .publishProjectManifest .internal [.component .engineRuntime]
    { required := [("scope", .record scopeFields []), ("job_id", .text),
      ("anechoic_generation", digest), ("previous_manifest_sha256", digest),
      ("manifest_sha256", digest)] }
    (.record projectManifestCommitFields [])
    [success [.derived], failure [.sourceRead, .validation, .sql], uncertainty]

def preModelTemplateProjection : Shape :=
  .record [("framework_version", .text), ("bootstrap_model_sha256", digest),
    ("staged_template_set", digest), ("projection_sha256", digest)] []

def currentHashBasisFields : List (String × Shape) :=
  [("scope", .record scopeFields []), ("anechoic_generation", digest),
   ("template_projection", preModelTemplateProjection)]

def materialize_current_hashes : Contract :=
  contract .processors "materialize_current_hashes" .hashFormalSections .internal [.component .engineRuntime]
    { required := currentHashBasisFields }
    (.record (currentHashBasisFields ++ [("current_hashes", boundTable),
      ("count", .u64), ("settlement", .literal "committed")]) [])
    [success [.database], failure [.sourceRead, .validation, .sql], uncertainty]

def declaredFormalHashes : Shape :=
  .record [("model_manifests", digest), ("templates", digest),
    ("component_identities", digest), ("architecture_declarations", digest)] []

def formalInputFields : List (String × Shape) :=
  [("scope", .record scopeFields []), ("formal_invocation_id", .text),
   ("manifest_sha256", digest), ("anechoic_generation", digest), ("declared_hashes", declaredFormalHashes)]

def formalDispatchFields : List (String × Shape) :=
  formalInputFields ++ [("invocation_id", .u64)]

def formalProcessorReceipt (publisher : String) (inputPins outputs : List (String × Shape)) : Shape :=
  .record (formalDispatchFields ++ inputPins ++
    [("publisher", .literal publisher), ("output_sha256", digest), ("tables_commit", digest),
     ("settlement", .literal "committed")] ++ outputs) []

def processorsEndpoints : List Contract := [prepare_schema, cleanup_staging, apply_retention, publish_project_manifest, materialize_current_hashes]

example : (observedCase materialize_current_hashes .succeeded).map OutcomeCase.effects =
    some [.database] := by decide

example : (observedCase materialize_current_hashes .failed).map OutcomeCase.faults =
    some [.sourceRead, .validation, .sql, .internalError] := by decide

example : processorsEndpoints.all (fun endpoint =>
    endpoint.owner == .processors && endpoint.callers == [.component .engineRuntime]) = true := by decide

end Anechoic.Programmatic.Endpoint
