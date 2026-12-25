import ReleaseToolCoverage
import ReleaseDerivedAuthoring

/-! A deliberately narrow export for the five approved Stage 1 MCP actions.
    It is not a generator: its order is `ReleaseCoverage.requiredOperations`, and
    it refuses to emit anything unless the checked Active frontier is exact. -/
namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseEffectTrace

open Lean
open FormalSpec
open ReleaseCoverage

private def fieldJson (field : String × Shape) : Json :=
  Json.mkObj [("name", .str field.1), ("shape", .str (reprStr field.2))]

private def inputJson (input : Input) : Json :=
  Json.mkObj [
    ("required", .arr (input.required.toArray.map fieldJson)),
    ("optional", .arr (input.optional.toArray.map fieldJson))]

private def carrierJson (component : Component) (endpoint : String)
    (carrier : CarrierProvenance) : Json :=
  Json.mkObj [
    ("component", .str (componentId component)),
    ("endpoint", .str endpoint),
    ("path", .str carrier.path),
    ("atom_id", .str carrier.atom_id),
    ("revision", .str carrier.revision),
    ("sha256", .str carrier.sha256)]

/-- The route is resolved only through the checked Active source projection.
A missing, stale, or ambiguous carrier has no export representation. -/
private def carrierProvenanceJson (endpoint : Contract) : Option Json := do
  let mcp ← activeCarrierFor .mcp mcp_invoke_contract.input.endpoint
  let backend ← activeCarrierFor .apiBackend ReleaseCandidate.releaseInvoke.input.endpoint
  let provider ← activeCarrierFor endpoint.owner endpoint.name
  pure <| Json.mkObj [
    ("mcp", carrierJson .mcp mcp_invoke_contract.input.endpoint mcp),
    ("backend", carrierJson .apiBackend ReleaseCandidate.releaseInvoke.input.endpoint backend),
    ("provider", carrierJson endpoint.owner endpoint.name provider)]

/-- The only accepted operation-to-variant projection.  Keeping it total over
`requiredOperations` makes an unreviewed operation a closed export failure. -/
private def variantFor (operation : String) (endpoint : Contract) : Option (String × String) :=
  match operation, endpoint.name with
  | "query", "query_run" => some ("query.inline_read_only", "none")
  | "create Atom", "atom_lifecycle_create_update_atom" => some ("authoring.create", "create")
  | "change Atom status", "atom_lifecycle_change_atom_status" => some ("status.change", "status")
  | "new Atom revision", "atom_lifecycle_create_update_atom" =>
    some ("authoring.derived_revision", "revise")
  | "copy Atom", "atom_lifecycle_create_update_atom" => some ("authoring.derived_copy", "copy")
  | _, _ => none

private def caseId (operation : String) : Option String :=
  match operation with
  | "query" => some "stage1-query-001"
  | "create Atom" => some "stage1-create-002"
  | "change Atom status" => some "stage1-status-003"
  | "new Atom revision" => some "stage1-revise-004"
  | "copy Atom" => some "stage1-copy-005"
  | _ => none

private def predecessors (operation : String) : Option (List String) :=
  match operation with
  | "query" | "create Atom" => some []
  | "change Atom status" => some ["stage1-create-002"]
  | "new Atom revision" | "copy Atom" => some ["stage1-status-003"]
  | _ => none

/-- Dynamic values remain the independent effect oracle's responsibility; this
is the exact argument *shape* that the trace is authorized to consume. -/
private def argumentFields (operation : String) : Option (List String) :=
  match operation with
  | "query" => some ["sql", "result_format"]
  | "create Atom" => some ["header", "summary", "content"]
  | "change Atom status" => some ["atom_id", "version", "target_status"]
  | "new Atom revision" => some ["atom_id"]
  | "copy Atom" => some ["atom_id", "copy"]
  | _ => none

private def caseJson (operation : String) (endpoint : Contract) : Option Json := do
  let id ← caseId operation
  let (variant, authoringMode) ← variantFor operation endpoint
  let priorReceipts ← predecessors operation
  let fields ← argumentFields operation
  let provenance ← carrierProvenanceJson endpoint
  pure <| Json.mkObj [
    ("case_id", .str id),
    ("prior_receipts", .arr (priorReceipts.toArray.map .str)),
    ("argument_fields", .arr (fields.toArray.map .str)), 
    ("action", .str operation),
    ("input_variant", .str variant),
    ("authoring_mode", .str authoringMode),
    ("endpoint_binding", Json.mkObj [
      ("mcp_component", .str "C207"),
      ("mcp_method", .str mcp_invoke_contract.method),
      ("backend_component", .str "C206"),
      ("backend_endpoint", .str ReleaseCandidate.releaseInvoke.input.endpoint),
      ("provider_component", .str (componentId endpoint.owner)),
      ("provider_endpoint", .str endpoint.name),
      ("public_tool", .str endpoint.name)]),
    ("carrier_provenance", provenance),
    ("input_shape", inputJson endpoint.input)]

private def exactCatalog (registry : List RegistryTool) : Bool :=
  let names := (registry.filter ReleaseCandidate.admitsTool).map (·.publicName)
  names.length == ReleaseCandidate.requiredNames.length &&
    ReleaseCandidate.requiredNames.all names.contains

private def admissible : Bool :=
  let registry := activeEndpoints.filterMap publicTool
  (routeGaps ReleaseCandidate.admitsTool registry).isEmpty &&
    requiredOperations.all (fun (_, endpoint) => ownerAccess endpoint) &&
    mcpAccess && exactCatalog registry

private def cases : Option (List Json) := requiredOperations.mapM (fun (operation, endpoint) =>
  caseJson operation endpoint)

#guard requiredOperations.map Prod.fst ==
  ["query", "create Atom", "change Atom status", "new Atom revision", "copy Atom"]
#guard requiredOperations.map (·.2.name) ==
  ["query_run", "atom_lifecycle_create_update_atom", "atom_lifecycle_change_atom_status",
    "atom_lifecycle_create_update_atom", "atom_lifecycle_create_update_atom"]
#guard caseId "query" == some "stage1-query-001"
#guard predecessors "change Atom status" == some ["stage1-create-002"]
#guard predecessors "new Atom revision" == some ["stage1-status-003"]
#guard argumentFields "copy Atom" == some ["atom_id", "copy"]
#guard variantFor "new Atom revision" atom_lifecycle_create_update_atom ==
  some ("authoring.derived_revision", "revise")
#guard variantFor "copy Atom" atom_lifecycle_create_update_atom ==
  some ("authoring.derived_copy", "copy")
#guard
  (activeCarrierFor .mcp mcp_invoke_contract.input.endpoint).isSome &&
    (activeCarrierFor .apiBackend ReleaseCandidate.releaseInvoke.input.endpoint).isSome &&
    (activeCarrierFor .atomLifecycle atom_lifecycle_create_update_atom.name).isSome &&
    (activeCarrierFor .workbench queryRun.name).isSome

/-- Emits no Project root.  Project binding remains a runtime concern and this
emission is closed whenever the checked Active routes are not exact. -/
def render : Except String Json := do
  unless admissible do
    throw "Refusing Stage 1 effect-case export: the checked Active route or owner handoff is incomplete."
  let rows ← match cases with
    | some rows => pure rows
    | none => throw "Refusing Stage 1 effect-case export: required operation has no approved variant."
  unless rows.length == 5 do
    throw "Refusing Stage 1 effect-case export: case identifiers are incomplete."
  pure <| Json.mkObj [
    ("schema", .str "stage1-mcp-effect-cases/v1"),
    /- The checked Active source projection supplies every per-route carrier;
       these compiled sources bind its path, revision, and source digest. -/
    ("checked_sources", .arr #[.str "ActiveEndpointSources.olean",
      .str "ReleaseToolCoverage.olean", .str "ReleaseEffectTrace.olean"]),
    ("cases", .arr rows.toArray)]

def main : IO Unit := do
  match render with
  | .ok payload => IO.println payload.compress
  | .error message => throw (IO.userError message)

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseEffectTrace
