import PeerContracts

open FormalSpec.Api

private def target : EndpointRef := ⟨"C2", "write"⟩
private abbrev PeerReply := Reply (FormalSpec.CallError Unit) Bool
private def peer_errors : TypedErrorOutput PeerReply :=
  Reply.typed_errors (FormalSpec.CallError.invalid_input (Cause := Unit) "Invalid request")
private def call : CallDeclaration := ⟨target, Nat, PeerReply, none⟩
private def provider : ContractEntry where
  owner := "C2"
  access := { imports := [.db_adapter .rw], db.rw := ["canon.model"] }
  contract := {
    input := .call target.name Nat, output := PeerReply, typed_errors := peer_errors
    side_effects := .from_access (.db .rw)
    caller := .only [.component "Client"] }

private def client : ContractEntry where
  owner := "C1"
  access := { calls := [target] }
  contract := {
    input := .call "rebuild", output := PeerReply, typed_errors := peer_errors, side_effects := .none
    calls := [call], delegated_effects := [.write_db "canon.model"] }

private def principals (id : String) : Option Caller :=
  if id == "C1" then some (.component "Client") else none

example : call_compatible [client, provider] principals client call := ⟨rfl, rfl, rfl⟩

#guard (resolve_contract [client] target).isNone &&
  (resolve_contract [client, provider, provider] target).isNone
#guard !call_admitted client provider (.component "Outside") call &&
  !call_admitted client provider (.external "Client") call
#guard !call_admitted { client with access := {}, contract := {
    input := .call "rebuild", output := PeerReply, typed_errors := peer_errors, side_effects := .none,
    calls := [call], delegated_effects := [.write_db "canon.model"] } } provider (.component "Client") call
#guard !call_admitted { client with contract := { client.contract with delegated_effects := [] } }
    provider (.component "Client") call
#guard !call_admitted client { provider with contract := {
    provider.contract with delegated_effects := [.write_files] } } (.component "Client") call
#guard call_admitted { client with contract := {
    client.contract with delegated_effects := [.write_db "canon.model", .write_files] } }
    { provider with contract := { provider.contract with delegated_effects := [.write_files] } }
    (.component "Client") call

example : ¬ call_compatible [client] principals client call := by
  change ¬ False
  exact id
example : ¬ call_compatible [client, provider] (fun _ => none) client call := by
  change ¬ False
  exact id

example : peer_calls_compatible [client, provider] principals := by
  refine ⟨by decide, ?_⟩
  intro entry member
  simp only [List.mem_cons, List.not_mem_nil, or_false] at member
  rcases member with rfl | rfl
  · refine ⟨rfl, ?_⟩
    intro declared member
    change declared ∈ [call] at member
    simp only [List.mem_singleton] at member
    subst declared
    exact ⟨rfl, rfl, rfl⟩
  · refine ⟨rfl, ?_⟩
    intro declared member
    change declared ∈ [] at member
    simp at member

example : True := by
  fail_if_success
    have : call_compatible [client, provider] principals client { call with request := String } :=
      ⟨rfl, rfl, rfl⟩
  fail_if_success
    have : call_compatible [client, provider] principals client { call with reply := Nat } :=
      ⟨rfl, rfl, rfl⟩
  trivial

private def module_export : ImportExport where
  owner := "C2"
  permission := .module "model"
  callers := .only [.component "Client"]

#guard peer_imports_compatible [module_export] (.component "Client") { imports := [.module "model"] }
#guard !peer_imports_compatible [module_export] (.component "Outside") { imports := [.module "model"] } &&
  !peer_imports_compatible [module_export, module_export] (.component "Client") { imports := [.module "model"] }
