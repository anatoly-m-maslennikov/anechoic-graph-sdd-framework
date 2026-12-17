import ProcessorsContract
import ToolsContract
import ModelEngineContract
import AtomLifecycleContract
import C214
import C215
import C217

open FormalSpec.Api Anechoic.Programmatic

private def component_ids : List (String × Component) :=
  [("C204", .processors), ("C205", .tools), ("C213", .projectModel), ("C214", .projectStructure),
   ("C215", .architecture), ("C217", .atomProjection), ("C218", .atomLifecycle)]

private def parent_of (id : String) : Option String := do
  let (_, component) ← component_ids.find? (fun entry => entry.1 == id)
  let parent_component ← parent component
  return (← component_ids.find? (fun entry => entry.2 == parent_component)).1

theorem model_access_respects_parent :
    Processors.Contract.project_model_access_limit.admits parent_of "C213"
      ModelCompiler.Contract.access = true := by decide

theorem structure_and_formal_spec_access_respect_parent :
    Processors.Contract.project_structure_access_limit.admits parent_of "C214" StructureBuilder.access &&
    Processors.Contract.formal_spec_access_limit.admits parent_of "C215" FormalSpecBuilder.access := by decide

theorem atom_lifecycle_access_respects_parent :
    Tools.Contract.atom_lifecycle_access_limit.admits parent_of "C218"
      AtomLifecycle.Contract.access = true := by decide

theorem atom_projection_access_respects_parent :
    Processors.Contract.atom_projection_access_limit.admits parent_of "C217"
      Anechoic.AtomPublication.access = true := by decide

#guard !Processors.Contract.atom_projection_access_limit.admits parent_of "C217" {
  Anechoic.AtomPublication.access with db.rw := "anechoic_loader.stg_atoms" :: Anechoic.AtomPublication.access.db.rw }

#guard !Processors.Contract.atom_projection_access_limit.admits parent_of "C217" {
  Anechoic.AtomPublication.access with db.definitions := [.view "canon.mrt_model"] }

#guard !Processors.Contract.project_model_access_limit.admits parent_of "C213" {
  ModelCompiler.Contract.access with db.rw := ["canon.mrt_formal_spec"] }

#guard !Processors.Contract.project_structure_access_limit.admits parent_of "C214" {
  StructureBuilder.access with db.rw := "canon.mrt_formal_spec" :: StructureBuilder.access.db.rw }

#guard !Processors.Contract.formal_spec_access_limit.admits parent_of "C215" {
  FormalSpecBuilder.access with db.ro := "anechoic_loader.stg_atoms" :: FormalSpecBuilder.access.db.ro }

#guard !Tools.Contract.atom_lifecycle_access_limit.admits parent_of "C218" {
  AtomLifecycle.Contract.access with imports := .db_adapter .rw :: AtomLifecycle.Contract.access.imports }
