import ReleaseGatewayContracts

namespace Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate

open FormalSpec.Api

private def backendList : ContractEntry := ⟨"C206", releaseBackendAccess, releaseCatalog.toApcContract, none⟩
private def backendCall : ContractEntry := ⟨"C206", releaseBackendAccess, releaseInvoke.toApcContract, none⟩
private def mcpList : ContractEntry := ⟨"C207", mcp_access, releaseMcpCatalog.toApcContract, none⟩
private def mcpCall : ContractEntry := ⟨"C207", mcp_access, releaseMcpInvoke.toApcContract, none⟩
private def readiness : ContractEntry := ⟨"C201", RuntimeReadiness.access,
  (RuntimeReadiness.contract ⟨.unix_domain_socket, "runtime_socket", "json_lines"⟩).toApcContract, none⟩
private def createAtom : ContractEntry := ⟨"C218", AtomLifecycle.Contract.access,
  AtomLifecycle.Contract.atom_lifecycle_create_update_atom, none⟩
private def statusAtom : ContractEntry := ⟨"C218", AtomLifecycle.Contract.access,
  AtomLifecycle.Contract.atom_lifecycle_change_atom_status, none⟩
private def entries := [backendList, backendCall, mcpList, mcpCall, ReleaseQuery.ownerEntry, readiness, createAtom, statusAtom]

#guard (entries.map ContractEntry.route).eraseDups.length == entries.length
example : call_compatible entries ReleaseQuery.queryPrincipal mcpList (ReleaseQuery.callFor "C206" releaseCatalog.toApcContract) :=
  ⟨rfl, rfl, rfl⟩
example : call_compatible entries ReleaseQuery.queryPrincipal mcpCall (ReleaseQuery.callFor "C206" releaseInvoke.toApcContract) :=
  ⟨rfl, rfl, rfl⟩
example : call_compatible entries ReleaseQuery.queryPrincipal backendCall
    (ReleaseQuery.callFor "C221" ReleaseQuery.queryOwner) := ⟨rfl, rfl, rfl⟩
example : call_compatible entries ReleaseQuery.queryPrincipal backendCall readiness_call := ⟨rfl, rfl, rfl⟩
example : call_compatible entries ReleaseQuery.queryPrincipal backendCall
    (ReleaseQuery.callFor "C218" createAtom.contract) := ⟨rfl, rfl, rfl⟩
example : call_compatible entries ReleaseQuery.queryPrincipal backendCall
    (ReleaseQuery.callFor "C218" statusAtom.contract) := ⟨rfl, rfl, rfl⟩
#guard releaseInvoke.calls.map (·.target) == [readiness.ref, createAtom.ref, statusAtom.ref, ReleaseQuery.ownerEntry.ref]
#guard releaseBackendAccess.imports.isEmpty && mcp_access.imports.isEmpty
#guard ReleaseQuery.queryOwner.side_effects.declared.isEmpty && ReleaseQuery.queryOwner.delegated_effects.isEmpty
#guard releaseInvoke.side_effects.declared.isEmpty && releaseMcpInvoke.side_effects.declared.isEmpty
#guard releaseInvoke.delegated_effects == [.write_files] && releaseMcpInvoke.delegated_effects == [.write_files]
#guard !call_admitted mcpCall ReleaseQuery.ownerEntry (.component "C207")
    (ReleaseQuery.callFor "C221" ReleaseQuery.queryOwner)

end Anechoic.Programmatic.Endpoint.Stage1.ReleaseCandidate
