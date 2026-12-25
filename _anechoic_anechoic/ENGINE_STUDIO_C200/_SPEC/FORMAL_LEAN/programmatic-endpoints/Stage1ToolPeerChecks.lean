import Stage1McpContracts
import PeerContracts

namespace Anechoic.Programmatic.Endpoint.Stage1

open FormalSpec FormalSpec.Api

private def catalog : List ContractEntry :=
  [⟨"C201", RuntimeReadiness.access,
    (RuntimeReadiness.contract ⟨.unix_domain_socket, "runtime_socket", "json_lines"⟩).toApcContract, none⟩,
   ⟨"C206", backend_access, backend_catalog_contract.toApcContract, none⟩,
   ⟨"C206", backend_access, backend_invoke_contract.toApcContract, none⟩,
   ⟨"C207", mcp_access, mcp_catalog_contract.toApcContract, none⟩,
   ⟨"C207", mcp_access, mcp_invoke_contract.toApcContract, none⟩,
   ⟨"C218", AtomLifecycle.Contract.access, AtomLifecycle.Contract.atom_lifecycle_create_update_atom, none⟩,
   ⟨"C218", AtomLifecycle.Contract.access, AtomLifecycle.Contract.atom_lifecycle_change_atom_status, none⟩]

private def principal_of (owner : String) : Option Caller :=
  if owner == "C206" then some (.component (displayName .apiBackend))
  else if owner == "C207" then some (.component "C207")
  else none

theorem stage1_tool_calls_fit : peer_calls_compatible catalog principal_of := by
  refine ⟨by decide, ?_⟩
  intro source member
  simp only [catalog, List.mem_cons, List.not_mem_nil, or_false] at member
  rcases member with rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> refine ⟨rfl, ?_⟩
  · intro _ member
    nomatch member
  · intro _ member
    nomatch member
  · intro call member
    change call ∈ readiness_call :: lifecycle_owner_calls at member
    simp only [lifecycle_owner_calls, List.map_cons,
      List.map_nil, List.mem_cons, List.not_mem_nil, or_false] at member
    rcases member with rfl | rfl | rfl <;> exact ⟨rfl, rfl, rfl⟩
  · intro call member
    rcases List.mem_singleton.mp member with rfl
    exact ⟨rfl, rfl, rfl⟩
  · intro call member
    rcases List.mem_singleton.mp member with rfl
    exact ⟨rfl, rfl, rfl⟩
  · intro _ member
    nomatch member
  · intro _ member
    nomatch member

end Anechoic.Programmatic.Endpoint.Stage1
