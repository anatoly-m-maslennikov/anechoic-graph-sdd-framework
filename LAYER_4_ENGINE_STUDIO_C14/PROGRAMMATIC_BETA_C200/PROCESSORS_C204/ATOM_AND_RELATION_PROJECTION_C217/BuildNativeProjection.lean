import NativePublicationRows

open Lean Anechoic.Model Anechoic.Programmatic Anechoic.Programmatic.Endpoint Anechoic.AtomPublication
open Anechoic.AtomPublication.Scoped Anechoic.LocalDatabase
open Anechoic.C217.Native Anechoic.ManifestChecks

private structure Request where
  project : String
  runtime : String
  instance_id : String
  database_path : String
  server_instance : String
  stage_connection : String
  stage_commit : String
  attempt : String
  staged_generation : String
  model_basis : String
  manifest : String
  bootstrap_version : String
  job : String
  component_id : String
  project_declaration_path : Option String := none
  reconcile : Bool := false
  model_rows : String
  template_rows : String
  candidates : List Anechoic.C217.Bootstrap.Carrier
  deriving FromJson

private def columnsAndBasis (job : Request) : Except String (List Schema.Column × ProjectionBasis) := do
  let ids := ["decision", "model_declaration"] ++
    (if job.project_declaration_path.isSome then ["project_declaration", "component_declaration", "declared_package", "solution"] else [])
  let selected ← ids.mapM Anechoic.C217.Bootstrap.supportedTemplate
  let entities ← selected.mapM fun template => do
    validate_model_entity (← Anechoic.C217.Bootstrap.modelEntity template)
  let templates := (Stage2.template_catalog ++ compiled_project_config_templates.map Stage2.project_template_view).map
    ProjectionTemplate.from_resolved
  let columns ← Schema.columns entities (templates.flatMap ProjectionTemplate.column_headings)
  let scope : RuntimeScope := ⟨job.project, job.runtime, job.instance_id⟩
  let request : AtomProjectionRequest :=
    ⟨scope, job.job, job.staged_generation, job.manifest, job.model_basis, some job.bootstrap_version⟩
  let stage : CommitReceipt :=
    ⟨⟨⟨job.database_path⟩, job.server_instance, job.stage_connection⟩, job.attempt ++ "/stage", job.stage_commit⟩
  return (columns, ⟨request, job.staged_generation, job.model_basis, job.model_basis, entities, templates, stage, none⟩)

private def statementJson (statement : SqlStatement) : Json :=
  Json.mkObj [("sql", toJson statement.sql), ("parameters", toJson statement.parameters)]

private def projection (job : Request) : Except String Json := do
  unless (job.candidates.map (·.path)).Nodup do throw "Duplicate staged paths"
  let (columns, basis) ← columnsAndBasis job
  let candidates : List Candidate := job.candidates.map fun row => ⟨row.path, row.filename, row.header, row.content⟩
  let snapshot : Snapshot := ⟨basis, candidates, job.model_rows, job.template_rows, job.component_id⟩
  let outcomes ← Anechoic.C217.Bootstrap.validateBatch job.component_id job.project_declaration_path job.candidates
  let verdicts := candidates.zip outcomes |>.map fun (row, outcome) =>
    (⟨row, basis.staging_commit, job.model_basis, job.model_basis, outcome.issue⟩ : Verdict)
  let (prepare, rest) ← lowering columns outcomes
  let generation := job.job ++ "/atoms"
  let mode := if job.reconcile then ProjectionMode.reconcile else .install
  let clear : List SqlStatement := if job.reconcile then
    [⟨"DELETE FROM atom_processor.int_parsed_atom_relations;", []⟩,
     ⟨"DELETE FROM atom_processor.int_parsed_atoms;", []⟩,
     ⟨"DELETE FROM atom_processor.ops_parse_atom_issues;", []⟩,
     ⟨"DELETE FROM atom_processor.mrt_atoms;", []⟩]
    else []
  let program : ProjectionSqlProgram := ⟨job.model_basis, job.stage_commit, mode, generation, prepare, clear ++ rest⟩
  let statements ← guarded_statements job.attempt snapshot verdicts mode program
  return Json.mkObj [("generation", toJson generation), ("statements", toJson (statements.map statementJson))]

def main (args : List String) : IO Unit := do
  let [input, output] := args | throw (IO.userError "Expected projection request and reply")
  let path := System.FilePath.mk input
  unless (← path.metadata).byteSize ≤ 16777216 do throw (IO.userError "Scoped publication exceeds 16 MiB")
  let job : Request ← IO.ofExcept (fromJson? (← IO.ofExcept (Json.parse (← IO.FS.readFile path))))
  IO.FS.writeFile output (← IO.ofExcept (projection job)).compress
