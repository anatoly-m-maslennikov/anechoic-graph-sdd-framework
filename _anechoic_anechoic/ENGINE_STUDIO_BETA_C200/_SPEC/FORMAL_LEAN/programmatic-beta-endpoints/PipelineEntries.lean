import EntryManifest

namespace Anechoic.Programmatic.Endpoint

def loaderEntries : List EndpointDeclaration := [
  ⟨start_loaders, "Start the admitted Loader and confirm its foreground staging.",
    [.bindExactScope, .dispatchToOwner, .checkReceipts]⟩,
  ⟨stop_loaders, "Stop and settle the Project Loader.",
    [.bindExactScope, .dispatchToOwner, .checkReceipts]⟩,
  ⟨load_anechoic, "Capture and stage ANECHOIC source and format parse issues.",
    [.bindExactScope, .subscribeWatcher, .captureFiles, .parseSource, .commitStaging]⟩,
  ⟨load_implementation, "Capture and stage code, imports, calls, and parse issues.",
    [.bindExactScope, .resolveActiveBasis, .subscribeWatcher, .captureFiles,
      .parseImplementation, .commitStaging]⟩]

def formalBuildSteps : List Step :=
  [.bindExactScope, .readStaged, .validateInputs, .buildOutput, .inspectOutput,
    .loadTables, .commitAppliedHashes]

def projectionSteps : List Step :=
  [.bindExactScope, .readDataSnapshot, .validateInputs, .buildOutput, .inspectOutput, .loadTables]

def processorEntries : List EndpointDeclaration := [
  ⟨prepare_schema, "Install the admitted Project database schema.",
    [.bindExactScope, .validateInputs, .loadTables, .checkReceipts]⟩,
  ⟨cleanup_staging, "Remove staging that no retained or in-flight work needs.",
    [.bindExactScope, .checkReceipts, .dispatchToOwner, .settleSql]⟩,
  ⟨apply_retention, "Apply the Project database retention policy.",
    [.bindExactScope, .checkReceipts, .dispatchToOwner, .settleSql]⟩,
  ⟨publish_project_manifest, "Publish validated Project Manifest tables for hot reload.", projectionSteps⟩,
  ⟨materialize_current_hashes, "Publish Current hashes of the admitted formal sections.",
    [.bindExactScope, .readStaged, .dispatchSql, .settleSql]⟩,
  ⟨build_model, "Publish the validated Project Model and its Templates.", formalBuildSteps⟩,
  ⟨compileStructure, "Publish the Project, Component, and Endpoint identities.", formalBuildSteps⟩,
  ⟨publishToBeGraph, "Publish the compiled formal Spec from the Model and Structure.", formalBuildSteps⟩,
  ⟨publish_as_is, "Publish the implementation graph from staged code facts.",
    [.bindExactScope, .readStaged, .resolveActiveBasis, .buildOutput, .inspectOutput, .loadTables]⟩,
  ⟨check_spec_bind, "Compare bound implementation with the governing formal Spec.", projectionSteps⟩,
  ⟨publish_atoms_and_relations, "Publish queryable Atoms and Relations.", projectionSteps⟩,
  ⟨publish_audit, "Publish audited findings for the admitted coverage.", projectionSteps⟩]

end Anechoic.Programmatic.Endpoint
