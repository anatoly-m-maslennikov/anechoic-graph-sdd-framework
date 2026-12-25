import ModelEngineContract
import AtomLifecycleContract
import DbAdapterContract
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
      if permitsProviderPrincipal spec (.component caller) then some (.component (displayName caller)) else none
    | _ => none
  return ⟨owner, permission, .only callers⟩

private def adapter_exports : List ImportExport :=
  [open_read, open_write, open_file_read, open_file_write].map endpointContract |>.filterMap adapter_export

private def adapter_imports_fit (component : Component) (access : FormalSpec.Api.Access) : Bool :=
  peer_imports_compatible adapter_exports (.component (displayName component)) access &&
    access.imports.all fun
      | .db_adapter .ro => permitsComponentEdge component .dbAdapter "open_read"
      | .db_adapter .rw => permitsComponentEdge component .dbAdapter "open_write"
      | _ => true

private def pilot_contracts : List ContractEntry := [
  ⟨"C213", ModelCompiler.Contract.access,
    (ModelCompiler.Contract.build_model ⟨.unix_domain_socket, "", ""⟩).toApcContract, none⟩,
  ⟨"C218", AtomLifecycle.Contract.access, AtomLifecycle.Contract.atom_lifecycle_create_update_atom, none⟩,
  ⟨"C218", AtomLifecycle.Contract.access, AtomLifecycle.Contract.atom_lifecycle_change_atom_status, none⟩]

theorem pilot_peer_calls_compatible (principal_of : String → Option Caller) :
    peer_calls_compatible pilot_contracts principal_of := by
  refine ⟨by decide, ?_⟩
  intro entry member
  simp only [pilot_contracts, List.mem_cons, List.not_mem_nil, or_false] at member
  rcases member with rfl | rfl | rfl <;>
    exact ⟨rfl, fun _ member => nomatch member⟩

#guard adapter_exports.length == 4

theorem pilot_peer_imports_compatible :
    adapter_imports_fit .projectModel ModelCompiler.Contract.access = true ∧
    adapter_imports_fit .atomLifecycle AtomLifecycle.Contract.access = true := by
  decide

#guard !adapter_imports_fit .atomLifecycle {
  AtomLifecycle.Contract.access with imports := .db_adapter .rw :: AtomLifecycle.Contract.access.imports }

#guard
  let binding : Anechoic.LocalDatabase.LocalBinding := ⟨⟨.unix_domain_socket, "test_socket", "json_lines"⟩, rfl⟩
  ([ (open_read, (Anechoic.DbAdapter.open_read binding).caller),
     (open_write, (Anechoic.DbAdapter.open_write binding).caller),
     (read_sql, (Anechoic.DbAdapter.read_sql binding).caller),
     (write_sql, (Anechoic.DbAdapter.write_sql binding).caller),
     (provision_database, (Anechoic.DbAdapter.provision_database binding).caller) ] :
      List (Contract × CallerRule)).all fun (spec, typed_caller) =>
    let admitted := endpointContract spec
    components.all (fun component =>
      typed_caller.permits (.component (displayName component)) ==
        admitted.callers.contains (.component component)) &&
    !admitted.callers.contains .operator && !admitted.callers.contains .agent && !admitted.callers.contains .build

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
