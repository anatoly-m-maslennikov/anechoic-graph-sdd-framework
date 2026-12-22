import DbAdapterContract
import ParentChildContracts
import PeerContracts

open FormalSpec FormalSpec.Api Anechoic.LocalDatabase
open Anechoic

private def binding : LocalBinding := ⟨⟨.unix_domain_socket, "test_socket", "database"⟩, rfl⟩

private def server_routes : List ContractEntry := [
  ⟨"C202", DbServer.access, (DbServer.health binding).toApcContract, none⟩,
  ⟨"C202", DbServer.access, (DbServer.create_database binding).toApcContract, none⟩,
  ⟨"C202", DbServer.access, (DbServer.open_database binding .ro).toApcContract, some .ro⟩,
  ⟨"C202", DbServer.access, (DbServer.open_database binding .rw).toApcContract, some .rw⟩,
  ⟨"C202", DbServer.access, (DbServer.execute_query binding .ro).toApcContract, some .ro⟩,
  ⟨"C202", DbServer.access, (DbServer.execute_query binding .rw).toApcContract, some .rw⟩]

private def adapter_routes : List ContractEntry :=
  [DbAdapter.provision_database binding, DbAdapter.open_read binding, DbAdapter.open_write binding,
   DbAdapter.read_sql binding, DbAdapter.write_sql binding].map fun client =>
    ⟨"C209", DbAdapter.access, client.toApcContract, none⟩

private def matches_server (client : ImportContract DbAdapter.access) (server : IpcContract DbServer.access) : Prop :=
  client.valid ∧ server.toApcContract.valid ∧ client.calls.length = 1 ∧
    ∀ call ∈ client.calls, call_compatible (server_routes ++ adapter_routes)
      (fun id => if id == "C209" then some (.component "DB Adapter") else none)
      ⟨"C209", DbAdapter.access, client.toApcContract, none⟩ call

private theorem adapter_routes_match :
    matches_server (DbAdapter.provision_database binding) (DbServer.create_database binding) ∧
    matches_server (DbAdapter.open_read binding) (DbServer.open_database binding .ro) ∧
    matches_server (DbAdapter.open_write binding) (DbServer.open_database binding .rw) ∧
    matches_server (DbAdapter.read_sql binding) (DbServer.execute_query binding .ro) ∧
    matches_server (DbAdapter.write_sql binding) (DbServer.execute_query binding .rw) := by
  repeat' apply And.intro
  all_goals first | decide | (
    intro call member
    have exact_call := List.mem_singleton.mp member
    subst call
    exact ⟨by decide, rfl, rfl⟩)

#guard
  let catalog := server_routes ++ adapter_routes
  let key := EndpointRef.mk "C202" "execute_query"
  let routes := catalog.map ContractEntry.route
  routes.eraseDups == routes &&
    (resolve_contract catalog key (some .ro)).isSome &&
    (resolve_contract catalog key (some .rw)).isSome &&
    (resolve_contract catalog key).isNone &&
    (resolve_contract (catalog ++ server_routes) key (some .rw)).isNone

#guard (DbServer.health binding).caller.permits (.component "Engine Runtime")
#guard !(DbServer.health binding).caller.permits (.component "DB Adapter")
#guard !(DbServer.create_database binding).caller.permits (.component "Engine Runtime")
#guard !(DbAdapter.provision_database binding).caller.permits (.component "Project Model")
#guard (DbAdapter.open_read binding).caller.permits (.component "Project Model")
#guard (DbAdapter.open_write binding).caller.permits (.component "Project Model")
#guard (DbServer.health binding).valid && (DbServer.create_database binding).valid &&
  (DbServer.open_database binding .ro).valid && (DbServer.open_database binding .rw).valid &&
  (DbServer.execute_query binding .ro).valid && (DbServer.execute_query binding .rw).valid

#guard (DbServer.execute_query binding .ro).side_effects.declared.isEmpty
#guard (DbServer.execute_query binding .rw).side_effects.declared == [.database_request .commit_transaction]
#guard (DbAdapter.read_sql binding).delegated_effects.isEmpty
#guard !(DbServer.access.within {})
#guard !call_admitted
  ⟨"C209", DbAdapter.access, (DbAdapter.read_sql binding).toApcContract, none⟩
  ⟨"C202", DbServer.access, (DbServer.execute_query binding .rw).toApcContract, some .rw⟩
  (.component "DB Adapter") ⟨⟨"C202", "execute_query"⟩, ReadRequest, DatabaseReply QueryRows, some .rw⟩
