import ProcessorsContract
import ToolsContract
import ModelEngineContract
import AtomLifecycleContract

open FormalSpec.Api Anechoic.Programmatic

private def component_ids : List (String × Component) :=
  [("C204", .processors), ("C205", .tools), ("C213", .projectModel), ("C218", .atomLifecycle)]

private def parent_of (id : String) : Option String := do
  let (_, component) ← component_ids.find? (fun entry => entry.1 == id)
  let parent_component ← parent component
  return (← component_ids.find? (fun entry => entry.2 == parent_component)).1

theorem model_access_respects_parent :
    Processors.Contract.project_model_access_limit.admits parent_of "C213"
      ModelCompiler.Contract.access = true := by decide

theorem atom_lifecycle_access_respects_parent :
    Tools.Contract.atom_lifecycle_access_limit.admits parent_of "C218"
      AtomLifecycle.Contract.access = true := by decide

#guard !Processors.Contract.project_model_access_limit.admits parent_of "C213" {
  ModelCompiler.Contract.access with db.rw := ["canon.mrt_formal_spec"] }

#guard !Tools.Contract.atom_lifecycle_access_limit.admits parent_of "C218" {
  AtomLifecycle.Contract.access with imports := .db_adapter .rw :: AtomLifecycle.Contract.access.imports }

def pilot_contracts : List ContractEntry := [
  ⟨"C213", ModelCompiler.Contract.access,
    (ModelCompiler.Contract.rebuild_model ⟨.unix_domain_socket, "", ""⟩).toApcContract⟩,
  ⟨"C218", AtomLifecycle.Contract.access, AtomLifecycle.Contract.atom_lifecycle_create_update_atom⟩,
  ⟨"C218", AtomLifecycle.Contract.access, AtomLifecycle.Contract.atom_lifecycle_change_atom_status⟩]

theorem pilot_contracts_compatible (principal_of : String → Option Caller) :
    contracts_compatible pilot_contracts principal_of := by
  refine ⟨by decide, ?_⟩
  intro entry member
  simp only [pilot_contracts, List.mem_cons, List.not_mem_nil, or_false] at member
  rcases member with rfl | rfl | rfl <;>
    exact ⟨rfl, fun _ member => nomatch member⟩
