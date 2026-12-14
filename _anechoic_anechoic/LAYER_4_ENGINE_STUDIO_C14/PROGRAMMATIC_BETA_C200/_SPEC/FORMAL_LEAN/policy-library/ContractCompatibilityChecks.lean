import ContractCompatibility

open FormalSpec.Api

private def target : EndpointRef := ⟨"C2", "write"⟩
private def call : CallDeclaration := ⟨target, Nat, Bool⟩
private def provider : ContractEntry where
  owner := "C2"
  access := { imports := [.db_adapter .rw], db.rw := ["canon.model"] }
  contract := {
    input := .call target.name Nat, output := Bool
    side_effects := .from_access (.db .rw)
    caller := .only [.component "Client"] }

private def client : ContractEntry where
  owner := "C1"
  access := { calls := [target] }
  contract := {
    input := .call "rebuild", output := Bool, side_effects := .none
    calls := [call], delegated_effects := [.write_db "canon.model"] }

private def principals (id : String) : Option Caller :=
  if id == "C1" then some (.component "Client") else none

private def limit : ChildAccessLimit where
  parent := "C0"
  child := "C2"
  ceiling := { imports := [.db_adapter .ro, .db_adapter .rw], db.rw := ["canon.model"] }

private def parent_of (id : String) : Option String :=
  if id == "C2" then some "C0" else none

#guard limit.admits parent_of provider.owner provider.access
#guard !limit.admits (fun _ => none) provider.owner provider.access &&
  !limit.admits parent_of "C3" provider.access
#guard !({ db := { rw := ["canon.foreign"] } } : Access).within limit.ceiling &&
  !({ db := { ro := ["canon.model"] } } : Access).within limit.ceiling &&
  !({ imports := [.file_adapter .rw] } : Access).within limit.ceiling &&
  !({ calls := [target] } : Access).within limit.ceiling

example : call_compatible [client, provider] principals client call := ⟨rfl, rfl, rfl⟩

#guard (resolve_contract [client] target).isNone &&
  (resolve_contract [client, provider, provider] target).isNone
#guard !call_admitted client provider (.component "Outside") call &&
  !call_admitted client provider (.external "Client") call
#guard !call_admitted { client with access := {}, contract := {
    input := .call "rebuild", output := Bool, side_effects := .none,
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

example : contracts_compatible [client, provider] principals := by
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
