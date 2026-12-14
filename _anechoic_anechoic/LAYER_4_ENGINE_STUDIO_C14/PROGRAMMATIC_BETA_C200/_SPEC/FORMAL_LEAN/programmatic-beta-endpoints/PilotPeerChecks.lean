import ModelEngineContract
import AtomLifecycleContract
import PeerContracts
import EndpointAdmission

open FormalSpec.Api
open Anechoic.Programmatic Anechoic.Programmatic.Endpoint

private def adapter_export (spec : Contract) : Option ImportExport := do
  guard (spec.route == .library)
  let (owner, permission) ← match spec.owner, adapterAction spec.owner spec.name with
    | .dbAdapter, some .dbRead => some ("C209", ImportPermission.db_adapter .ro)
    | .dbAdapter, some .dbWrite => some ("C209", ImportPermission.db_adapter .rw)
    | .fileAdapter, some .fileRead => some ("C210", ImportPermission.file_adapter .ro)
    | .fileAdapter, some .fileEdit => some ("C210", ImportPermission.file_adapter .rw)
    | _, _ => none
  let callers : List Caller := spec.callers.filterMap fun
    | .component caller =>
      if permitsPrincipal spec (.component caller) then some (.component (displayName caller)) else none
    | _ => none
  return ⟨owner, permission, .only callers⟩

private def adapter_exports : List ImportExport :=
  [open_read, open_write, open_file_read, open_file_write].map endpointContract |>.filterMap adapter_export

private def pilot_contracts : List ContractEntry := [
  ⟨"C213", ModelCompiler.Contract.access,
    (ModelCompiler.Contract.rebuild_model ⟨.unix_domain_socket, "", ""⟩).toApcContract⟩,
  ⟨"C218", AtomLifecycle.Contract.access, AtomLifecycle.Contract.atom_lifecycle_create_update_atom⟩,
  ⟨"C218", AtomLifecycle.Contract.access, AtomLifecycle.Contract.atom_lifecycle_change_atom_status⟩]

theorem pilot_peer_calls_compatible (principal_of : String → Option Caller) :
    peer_calls_compatible pilot_contracts principal_of := by
  refine ⟨by decide, ?_⟩
  intro entry member
  simp only [pilot_contracts, List.mem_cons, List.not_mem_nil, or_false] at member
  rcases member with rfl | rfl | rfl <;>
    exact ⟨rfl, fun _ member => nomatch member⟩

#guard adapter_exports.length == 4

theorem pilot_peer_imports_compatible :
    peer_imports_compatible adapter_exports (.component (displayName .projectModel)) ModelCompiler.Contract.access = true ∧
    peer_imports_compatible adapter_exports (.component (displayName .atomLifecycle)) AtomLifecycle.Contract.access = true := by
  decide

#guard !peer_imports_compatible adapter_exports (.component (displayName .atomLifecycle)) {
  AtomLifecycle.Contract.access with imports := .db_adapter .rw :: AtomLifecycle.Contract.access.imports }

#guard
  let create := endpointContract atom_lifecycle_create_update_atom
  let change := endpointContract atom_lifecycle_change_atom_status
  create.callers == [Principal.component .apiBackend] &&
  change.callers == [Principal.component .apiBackend] &&
  components.all fun component =>
    let caller := Caller.component (displayName component)
    AtomLifecycle.Contract.atom_lifecycle_create_update_atom.caller.permits caller ==
      create.callers.contains (.component component) &&
    AtomLifecycle.Contract.atom_lifecycle_change_atom_status.caller.permits caller ==
      change.callers.contains (.component component)

#guard ([.dbRead, .fileRead, .fileCreate, .fileEdit, .fileMove] : List Anechoic.Programmatic.Access).all
  (permitsCaller .atomLifecycle)
