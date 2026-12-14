import AtomLifecycleContract
import ModelEngineContract
import PipelineDataFlow
import ContractHierarchyChecks

open Lean FormalSpec
open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

private def lookup (owner : Component) (name : String) : IO Contract :=
  match (admittedComponentInventory owner).component.direct.find? (·.name == name) with
  | some endpoint => pure endpoint
  | none => throw (IO.userError s!"Missing Canon Contract for {displayName owner}.{name}")

private def caller_names (contract : Contract) : List String :=
  contract.callers.map fun
    | .component component => displayName component
    | principal => reprStr principal

private def canonical_fields (contract : Contract) : List (String × Json) :=
  [("callers", toJson (caller_names contract)),
   ("route", toJson (reprStr contract.route)),
   ("required_fields", toJson (contract.input.required.map Prod.fst)),
   ("optional_fields", toJson (contract.input.optional.map Prod.fst)),
   ("reply", toJson (reprStr contract.output)),
   ("outcome_effects", toJson (reprStr contract.cases))]

private def model_row : IO Json := do
  let candidate := ModelCompiler.Contract.rebuild_model ⟨.unix_domain_socket, "", ""⟩
  let canonical ← lookup .projectModel candidate.input.endpoint
  let caller_agreement := components.all (fun component =>
    candidate.caller.permits (.component (displayName component)) ==
      canonical.callers.contains (.component component)) &&
    ([Principal.operator, .agent, .build].all fun caller =>
      candidate.caller.permits (.external (reprStr caller)) == canonical.callers.contains caller)
  let scopeRequired := (canonical.input.required.map Prod.fst).contains "scope"
  return Json.mkObj [
    ("component_id", .str "C213"), ("endpoint", .str candidate.input.endpoint),
    ("canonical", Json.mkObj (canonical_fields canonical)),
    ("candidate", Json.mkObj [("transport", .str "IPC"),
      ("binding_resolved", toJson candidate.valid),
      ("traits", toJson (candidate.traits.map (·.name))),
      ("declared_db_effects", toJson (candidate.side_effects.database_writes.map fun effect =>
        match effect with | .db table _ => table))]),
    ("same_callers", toJson caller_agreement),
    ("same_db_access", toJson (ModelCompiler.Contract.access.db.ro == canonInputs .projectModel &&
      ModelCompiler.Contract.access.db.rw == canonOutputs .projectModel ++ canonRecords)),
    ("project_context_declared", toJson (scopeRequired &&
      candidate.call_scope == .project_runtime_instance)),
    ("same_reply", .bool false),
    ("access_parent", toJson Processors.Contract.project_model_access_limit.parent),
    ("public_success", .str "done_with_warnings"),
    ("commit_evidence", .str "internal; formal publication proof, live binding unverified")]

private def lifecycle_row (candidate : Api.ApcContract AtomLifecycle.Contract.access)
    (source : Contract)
    (_input : candidate.input.parameters = { value // acceptsRequest source value })
    (result : Shape)
    (_output : candidate.output = { reply // AtomLifecycle.Contract.accepts_lifecycle_reply source result reply }) : IO Json := do
  let canonical ← lookup .atomLifecycle candidate.input.endpoint
  unless canonical == source do throw (IO.userError "Atom Lifecycle Contract is not the admitted Canon declaration")
  let caller_agreement := components.all (fun component =>
    candidate.caller.permits (.component (displayName component)) ==
      canonical.callers.contains (.component component))
  return Json.mkObj [
    ("component_id", .str "C218"), ("endpoint", .str candidate.input.endpoint),
    ("canonical", Json.mkObj (canonical_fields canonical)),
    ("same_callers", toJson caller_agreement),
    ("same_request", .bool true),
    ("same_reply", .bool false),
    ("access_parent", toJson Tools.Contract.atom_lifecycle_access_limit.parent),
    ("candidate_success", toJson (reprStr result)),
    ("file_operation_receipts", .str "internal")]

def main (args : List String) : IO Unit := do
  let [output] := args | throw (IO.userError "Provide a Contract comparison JSON path")
  let model ← model_row
  let create ← lifecycle_row AtomLifecycle.Contract.atom_lifecycle_create_update_atom
    (endpointContract atom_lifecycle_create_update_atom) rfl (.record [("source", authoredAtom)] []) rfl
  let change ← lifecycle_row AtomLifecycle.Contract.atom_lifecycle_change_atom_status
    (endpointContract atom_lifecycle_change_atom_status) rfl .nullValue rfl
  IO.FS.writeFile output (toJson [model, create, change]).pretty
