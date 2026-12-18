import ProjectDataCatalog

namespace Anechoic.Programmatic.Endpoint

structure PipelineDataFlow where
  component : Component
  endpoint : String
  writer : Option SchemaOwner
  reads : List String
  writes : List String

def canonRecords : List String :=
  ["canon.ops_canon_applied", "canon.ops_canon_attempts", "canon.ops_canon_compile_issues"]

def canonInputs : Component → List String
  | .projectModel => ["atom_processor.mrt_atoms"]
  | .projectStructure => ["atom_processor.mrt_atoms", "canon.mrt_model", "canon.mrt_resolved_templates"]
  | .architecture =>
    ["atom_processor.mrt_atoms", "canon.mrt_model", "canon.mrt_resolved_templates",
     "canon.mrt_project", "canon.mrt_components", "canon.mrt_endpoints"]
  | _ => []

def canonOutputs : Component → List String
  | .projectModel => ["canon.mrt_model", "canon.mrt_resolved_templates"]
  | .projectStructure => ["canon.mrt_project", "canon.mrt_components", "canon.mrt_endpoints"]
  | .architecture => ["canon.mrt_formal_spec"]
  | _ => []

def pipelineData : List PipelineDataFlow :=
  [⟨.engineRuntime, "start_project", none, ["canon.mrt_model", "canon.mrt_project"], []⟩,
   ⟨.engineRuntime, "find_pending_formal_work", none,
      ["atom_processor.mrt_current_hashes", "canon.ops_canon_applied"], []⟩,
   ⟨.anechoicLoader, "load_anechoic", some .anechoicLoader, [],
      ["anechoic_loader.stg_atoms", "anechoic_loader.stg_ops_ingestion_issues_atoms",
       "anechoic_loader.stg_ops_load_attempts"]⟩,
   ⟨.implementationLoader, "load_implementation", some .implementationLoader, [],
      ["implementation_loader.stg_realization", "implementation_loader.stg_ops_ingestion_issues_realization"]⟩,
   ⟨.atomProjection, "publish_atoms_and_relations", some .atomProcessor,
      ["anechoic_loader.stg_atoms", "anechoic_loader.stg_ops_load_attempts", "canon.mrt_model", "canon.mrt_resolved_templates",
       "atom_processor.int_parsed_atoms", "atom_processor.ops_parse_atom_issues", "atom_processor.mrt_atoms"],
      ["atom_processor.int_parsed_atoms", "atom_processor.int_parsed_atom_relations",
       "atom_processor.ops_parse_atom_issues", "atom_processor.mrt_atoms"]⟩,
   ⟨.projectModel, "build_model", some .canon, ["atom_processor.mrt_atoms"],
      canonOutputs .projectModel ++ canonRecords⟩,
   ⟨.projectStructure, "compileStructure", some .canon, ["atom_processor.mrt_atoms", "canon.mrt_model", "canon.mrt_resolved_templates"],
      canonOutputs .projectStructure ++ canonRecords⟩,
   ⟨.architecture, "publishToBeGraph", some .canon,
      ["atom_processor.mrt_atoms", "canon.mrt_model", "canon.mrt_resolved_templates",
       "canon.mrt_project", "canon.mrt_components", "canon.mrt_endpoints"],
      canonOutputs .architecture ++ canonRecords⟩,
   ⟨.implementationAnalysis, "publish_as_is", some .realizationProcessor,
      ["implementation_loader.stg_realization", "canon.mrt_model", "canon.mrt_components",
       "canon.mrt_endpoints"],
      (dataCatalog.filter (·.owner == .realizationProcessor)).map (·.qualifiedName)⟩]

def validDataFlow (flow : PipelineDataFlow) : Bool :=
  let canon := canonOutputs flow.component
  (if canon.isEmpty then flow.writer != some .canon
    else flow.writer == some .canon && flow.reads == canonInputs flow.component &&
      flow.writes == (canon ++ canonRecords)) &&
    flow.writes.all (fun table => flow.writer.isSome && rowWriter table == flow.writer) &&
    flow.reads.all (fun table => dataCatalog.any fun entry =>
      entry.qualifiedName == table &&
        (!entry.name.startsWith "int_" || flow.writer == some entry.owner))

def bookmarkStorage : PipelineDataFlow :=
  ⟨.workbench, "bookmarks", some .iwe, ["iwe.bookmarks"], ["iwe.bookmarks"]⟩

#guard pipelineData.all validDataFlow
#guard !(validDataFlow ⟨.projectModel, "build_model", some .canon,
    canonInputs .projectModel ++ ["canon.mrt_formal_spec"], canonOutputs .projectModel ++ canonRecords⟩) &&
  !(validDataFlow ⟨.projectStructure, "compileStructure", some .canon,
    canonInputs .projectStructure, ["canon.mrt_formal_spec"] ++ canonRecords⟩) &&
  !(validDataFlow ⟨.processors, "prepare_schema", some .canon, [], ["canon.ops_canon_attempts"]⟩)
#guard (components.flatMap canonOutputs).eraseDups.length == (components.flatMap canonOutputs).length
#guard (pipelineData.find? (·.component == .implementationAnalysis)).all
  (fun flow => !flow.reads.contains "canon.mrt_formal_spec")
#guard validDataFlow bookmarkStorage
#guard !validDataFlow ⟨.engineRuntime, "find_pending_formal_work", none, [], ["canon.mrt_model"]⟩
#guard !validDataFlow ⟨.engineRuntime, "find_pending_formal_work", none, ["atom_processor.int_parsed_atoms"], []⟩

end Anechoic.Programmatic.Endpoint
