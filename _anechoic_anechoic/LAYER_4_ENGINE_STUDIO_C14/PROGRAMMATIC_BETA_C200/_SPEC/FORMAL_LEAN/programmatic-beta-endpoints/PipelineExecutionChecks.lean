import EndpointAdmission
import ToolFileOutcome
import LifecycleChecks

namespace Anechoic.Programmatic.Endpoint

open LifecycleCheck

example :
    let contracts := (dbServerEndpoints ++ dbAdapterEndpoints).map endpointContract
    contracts.all validContract &&
    contracts.all (fun spec => spec.input.required.all fun field =>
      !["project", "runtime", "instance_id", "authority_ref", "credential_ref"].contains field.1) &&
    [Component.dbAdapter, .dbServer].all (fun component =>
      (admittedComponentInventory component).direct.all fun entry => !entry.solution.contains .checkAdmittedGrant) =
      true := by decide

example :
    let read := DatabaseOperation.query "handle" ⟨"SELECT 1", "parameters"⟩
    let write := DatabaseOperation.transaction "handle" "tx" [⟨"INSERT INTO t VALUES (1)", "parameters"⟩]
    admitsSql "handle" .ro read &&
    !admitsSql "handle" .rw read &&
    admitsSql "handle" .rw write &&
    !admitsSql "handle" .ro write &&
    !admitsSql "another-handle" .rw write = true := by decide

example :
    let spec := endpointContract prepare_schema
    let objects := dataCatalog.map fun entry =>
      (entry.qualifiedName, Value.text (if entry.isView then "view" else "table"))
    let success := fun rows => Reply.succeeded (.object [("settlement", .text "committed"),
      ("tables_commit", .text "catalog-commit"), ("objects", .object rows)])
    validContract spec &&
    acceptsReply spec (success objects) &&
    !acceptsReply spec (success (objects.drop 1)) &&
    !acceptsReply spec (success (objects ++ [("ops_workspace", .text "table")])) &&
    (endpointContract find_pending_formal_work).input.optional.isEmpty = true := by decide

example :
    [.ok (some "same-input"), .ok (some "different-input"), .ok none, .error "unavailable"].map
        (fun marker => (shouldStartBuild .inputChange true "same-input" marker).toOption) =
      [some false, some true, some true, none] ∧
    (shouldStartBuild .inputChange false "same-input" (.ok none)).toOption = some false ∧
    (shouldStartBuild .explicit true "same-input" (.ok (some "same-input"))).toOption = some true :=
  by decide

example :
    let spec := endpointContract atom_lifecycle_change_atom_status
    let plan := [lifecycleMove moveExample, lifecycleMove laterMove]
    let exact := lifecycleCommit moveExample
    let later := lifecycleCommit laterMove
    let failed : ExplicitError := ⟨.io, "file_effect_failed", "The second mutation failed"⟩
    let unknown : ExplicitError := ⟨.outcomeUnknown, "file_effect_unknown", "Missing reply"⟩
    acceptsFileError spec moveCall plan [exact] failed &&
    acceptsFileError spec moveCall plan [exact] unknown &&
    !acceptsFileError spec moveCall plan [later] failed &&
    !acceptsFileError spec moveCall plan [exact, later] failed = true := by decide

example :
    let first : FormalTrigger := ⟨"project", .structureIdentity⟩
    let otherBuilder := { first with kind := .architecture }
    let otherProject := { first with project := "another" }
    enqueueFormalTrigger first [otherBuilder, first, otherProject] =
      [otherBuilder, first, otherProject] ∧
    enqueueFormalTrigger first [otherBuilder, otherProject] =
      [otherBuilder, otherProject, first] := by decide

example :
    let scope := ("scope", Value.object [("project", .text "project"),
      ("runtime", .text "runtime"), ("instance_id", .text "instance")])
    let args := fun kind => Value.object [scope, ("kind", .text kind)]
    let dispatch := endpointContract dispatch_processor
    let builders := [compileModelAndTemplates, compileStructure, publishToBeGraph].map endpointContract
    validContract dispatch && ["model", "structure", "architecture"].all (acceptsRequest dispatch ∘ args) &&
    !acceptsRequest dispatch (args "atom_projection") &&
    !acceptsRequest dispatch (.object [scope, ("kind", .text "model"), ("atom_id", .text "A")]) &&
    builders.all (fun spec =>
      validContract spec && acceptsRequest spec (.object [scope]) &&
      !acceptsRequest spec (.object [scope, ("input_key", .text "hash")]) &&
      (witness 32 spec.output).any (acceptsReply spec ∘ Reply.succeeded)) &&
    !isAdmittedEndpoint activate_formal_basis = true := by decide

example :
    let noInput := [("settlement", Value.text "no_project_input")]
    let recorded := noInput ++ [("attempt_id", .text "attempt"), ("warnings", .array [])]
    acceptsReply compileModelAndTemplates (.succeeded (.object noInput)) &&
    acceptsReply rebuild_model (.succeeded (.object recorded)) &&
    !acceptsReply rebuild_model (.succeeded (.object noInput)) &&
    !acceptsReply (endpointContract compileStructure) (.succeeded (.object noInput)) &&
    !acceptsReply compileModelAndTemplates
      (.succeeded (.object [("settlement", .text "committed")])) &&
    !acceptsReply (endpointContract compileModelAndTemplates)
      (.succeeded (.object (recorded ++ [("tables_commit", .text "unexpected")]))) := by decide

example :
    let structureContract := endpointContract compileStructure
    let spec := endpointContract publishToBeGraph
    let bare := Reply.succeeded (.object [("settlement", .text "committed")])
    !acceptsReply structureContract bare && !acceptsReply spec bare &&
    structureContract.callers == [.component .engineRuntime] &&
    spec.callers == [.component .engineRuntime] &&
    ((observedCase spec .succeeded).map OutcomeCase.effects == some [.derived, .appliedHash, .buildRecords]) :=
    by decide

example :
    let report := [("attempt_id", Value.text "attempt"), ("warnings", .array [])]
    let committed : Value := .object (("settlement", Value.text "committed") ::
      ("tables_commit", .text "model-commit") :: report)
    let noInput : Value := .object (("settlement", Value.text "no_project_input") :: report)
    let fileEffects := rebuild_model.success_effects.map (fun outcome => { outcome with effects := [.file] })
    confirmedSuccessEffects rebuild_model committed == some [.derived, .appliedHash, .buildRecords] &&
    confirmedSuccessEffects rebuild_model noInput == some [.buildRecords] &&
    (confirmedSuccessEffects rebuild_model (.object [("settlement", .text "committed")])).isNone &&
    !validContract { rebuild_model with success_effects := rebuild_model.success_effects.drop 1 } &&
    !validContract { rebuild_model with success_effects := fileEffects } := by decide

example :
    let key : SectionKey := ⟨"AN-S-123", .identity⟩
    let first : FormalSectionRow := ⟨⟨key, "sha-a", "2026-07-01"⟩, 1⟩
    let sameContent : FormalSectionRow := ⟨⟨key, "sha-a", "2026-07-02"⟩, 2⟩
    let changed : FormalSectionRow := ⟨⟨key, "sha-b", "2026-07-02"⟩, 2⟩
    let trigger : FormalTrigger := ⟨"project", .structureIdentity⟩
    sectionTrigger "project" .component key (some sameContent) (some first) = none ∧
    sectionTrigger "project" .component key (some changed) (some first) = some trigger ∧
    sectionTrigger "project" .component key none (some first) = some trigger ∧
    sectionTrigger "project" .component key (some first) none = some trigger ∧
    sectionTrigger "project" .component { key with atomId := "other" } (some changed) (some first) = none ∧
    !isAdmittedEndpoint materialize_current_hashes ∧ !isAdmittedEndpoint publish_project_manifest ∧
    sectionBuilder .component .boundaries = none ∧
    sectionBuilder .endpoint .identity = some .structureIdentity ∧
    sectionBuilder .seed .identity = none ∧
    sectionBuilder .solution .solution = some .architecture ∧
    sectionBuilder .model .formalClaim = some .model ∧
    sectionBuilder .project .identity = some .structureIdentity := by decide

end Anechoic.Programmatic.Endpoint
