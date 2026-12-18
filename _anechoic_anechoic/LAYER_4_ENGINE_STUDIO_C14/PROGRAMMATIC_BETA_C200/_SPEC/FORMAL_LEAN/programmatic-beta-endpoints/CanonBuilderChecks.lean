import C214
import C215
import AtomProjection
import RuntimeChecks
import CanonModelEndpoint
import ModelEngineFixtures
import CanonAttemptFixtures

open CanonBuilder FormalSpec
open Anechoic.Programmatic (Component)
open Anechoic.LocalDatabase (CommitReceipt DatabaseReply TransactionRequest)

private def invocation : Invocation Unit := ⟨⟨"test-project", "test-runtime", "test-instance"⟩, "7", ()⟩

private def access (owner : Component) : Api.Access :=
  if owner == .projectStructure then StructureBuilder.access else FormalSpecBuilder.access

private def graph (owner : Component) : BuildGraph invocation Nat :=
  read_inputs (if owner == .projectStructure then Anechoic.CanonAtomInputs.structure_input
    else Anechoic.CanonAtomInputs.architecture) fun inputs =>
    compile_inputs inputs fun candidate =>
      commit_publication_and_applied_hashes candidate (access owner)

private def observe (publish : Bool) {output : Type} (step : Step invocation Nat output) :
    Observation output BuildError Api.Warning Access :=
  match step with
  | .read _ => ⟨.ok ⟨(), rfl, [("atom_processor.mrt_atoms", ["input row"])]⟩, [], []⟩
  | .compile _ => ⟨.ok 1, [⟨"Skipped declaration", some "source"⟩], []⟩
  | .publish candidate =>
    if publish then ⟨.ok ⟨invocation, candidate, "commit", rfl, rfl, by decide⟩, [], []⟩
    else ⟨.error ⟨.internal_error .publish_failed "trace", []⟩, [], []⟩

private def fixture_sha256 (_ : String) : String := String.ofList (List.replicate 64 'a')

private def store := CanonAttemptFixtures.store invocation.scope ⟨"project", "store"⟩

private def model_input : Anechoic.Programmatic.FormalInput :=
  let attempt := CanonAttemptFixtures.invocation invocation.scope .projectModel 7
  ⟨invocation.scope, invocation.attempt_id,
    (attempt.basis.formalInputs.map (·.manifest)).getD "",
    attempt.basis.generationPins.head!,
    ⟨"source", "templates", "identities", "spec"⟩⟩

private def solution (owner : Component) : BuildSolution invocation Nat :=
  { owner := owner, work := CanonAttemptFixtures.work owner, publication := graph owner }

private def began (owner : Component) :=
  Anechoic.CanonBuildRun.start (solution owner).plan store "trace"
    (CanonAttemptFixtures.invocation invocation.scope owner 7)

#guard [Component.projectStructure, .architecture].all fun owner =>
  let completed := (began owner).result.toOption.map fun admitted =>
    (solution owner).execute admitted store "trace" (observe true)
  completed.any fun result => result.execution.reply.errors.isEmpty &&
    result.execution.reply.warnings.length == 1 &&
    result.execution.confirmed_effects ==
      [.db "canon.ops_canon_attempts" .rw] ++ publication_effects (access owner) ++
      [.db "canon.ops_canon_compile_issues" .rw] &&
    result.terminal.any (·.outcome == .committed)

#guard
  let completed := (began .architecture).result.toOption.map fun admitted =>
    (solution .architecture).execute admitted store "trace" (observe false)
  completed.any fun result => result.execution.reply.errors.length == 1 &&
    result.terminal.any (·.outcome == .failed "publish_failed")

#guard
  let lost := { store with commit := fun request =>
    (⟨.done, .ok ⟨request.connection, "foreign", "commit"⟩, []⟩ : DatabaseReply CommitReceipt) }
  let graph := (began .architecture).result.toOption
  (graph.map fun admitted => (solution .architecture).execute admitted lost "trace" (observe true)).any
    fun result => result.terminal.isNone && result.execution.reply.errors.length == 1 &&
      result.execution.confirmed_effects ==
        [.db "canon.ops_canon_attempts" .rw, .db "canon.mrt_formal_spec" .rw, .db "canon.ops_canon_applied" .rw]

#guard
  let stale := CanonAttemptFixtures.invocation invocation.scope .architecture 8
  let attempted := Anechoic.CanonBuildRun.start (solution .architecture).plan store "trace" stale
  match attempted.result with
  | .error ⟨.invalid_input _, []⟩ => attempted.confirmed_effects.isEmpty
  | _ => false

private def compiled_candidate (basis : ModelCompiler.BuildBasis) :
    Anechoic.CanonModelEndpoint.Compilation :=
  ⟨⟨.publish ⟨basis.canonical_model_hash, ModelEngineFixtures.candidate.model_hash⟩, []⟩,
    ModelEngineFixtures.candidate⟩

private def completed_model : Option Anechoic.CanonModelEndpoint.ModelCompletion := do
  let basis : ModelCompiler.BuildBasis := ⟨invocation.scope.project, "source", "canonical"⟩
  let plan := Anechoic.CanonModelEndpoint.plan invocation.scope "7" basis "templates"
  let admitted ← (Anechoic.CanonBuildRun.start plan store "trace"
    (CanonAttemptFixtures.invocation invocation.scope .projectModel 7)).result.toOption
  some (Anechoic.CanonModelEndpoint.build_model model_input "7" basis "templates" admitted store "trace"
    fixture_sha256 (fun _ => compiled_candidate basis) (fun _ => ModelEngineFixtures.observe .committed))

#guard completed_model.any fun result =>
  result.execution.reply.errors.isEmpty && result.terminal.any (·.outcome == .committed) &&
    (result.runtime_commit.map (·.output)) == some (fixture_sha256 "")

private def projection_after_committed_model (prior_model : String) :
    Option Anechoic.Programmatic.Endpoint.ProjectionAfterModel := do
  let result ← completed_model
  let receipt ← result.runtime_commit
  let input := model_input
  let boot := { Anechoic.Programmatic.startupInput with scope := input.scope, manifest := input.manifest }
  let prior : Anechoic.Programmatic.Endpoint.AtomProjectionCommit :=
    ⟨⟨input.scope, "projection", input.anechoicGeneration, input.manifest, prior_model, none⟩, .atomProjection, "rows"⟩
  let runtime : Anechoic.Programmatic.RuntimeState :=
    { stage := .anechoicRunning, config := some boot, bootstrapManifest := some input.manifest
      startupModel := some prior_model, publishedAtoms := some prior.generation,
      foregroundPin := some input.anechoicGeneration, publishedAtomStage := some input.anechoicGeneration,
      formalBuild := .modelNext input,
      foreground := some ⟨input.scope, .atomProjection, boot.frameworkVersion, prior_model,
        input.manifest, input.anechoicGeneration, prior.generation⟩ }
  let next ← Anechoic.Programmatic.step Anechoic.Programmatic.shipped boot runtime (.commitModel receipt)
  Anechoic.Programmatic.Endpoint.projectionAfterModel next prior

#guard
  let digest := fixture_sha256 ""
  (projection_after_committed_model digest).any (fun plan =>
    match plan with | .reuse prior => prior.request.model == digest | _ => false) &&
  (projection_after_committed_model "different-model").any (fun plan =>
    match plan with | .refresh request => request.model == digest | _ => false)

#guard
  let basis : ModelCompiler.BuildBasis := ⟨invocation.scope.project, "source", "canonical"⟩
  let plan := Anechoic.CanonModelEndpoint.plan invocation.scope "7" basis "templates"
  let admitted := Anechoic.CanonBuildRun.start plan store "trace"
    (CanonAttemptFixtures.invocation invocation.scope .projectModel 7)
  (admitted.result.toOption.map fun start =>
      Anechoic.CanonModelEndpoint.build_model model_input "7" basis "templates" start store "trace" fixture_sha256
        (fun _ => compiled_candidate basis) (fun _ => ModelEngineFixtures.observe (.write_failure (.commit_outcome_unknown "publish")))).any
    fun result => result.execution.reply.errors.length == 1 &&
      result.terminal.any (·.outcome == .unknown "commit_outcome_unknown")

#guard
  let original : ModelCompiler.ApplicableModel :=
    ⟨[("Atom", .str "identity"), ("validation", .str "minimum one")], [("template", .str "form") ]⟩
  let reordered := { original with declarations := original.declarations.reverse }
  let rules_changed := { original with declarations := [("Atom", .str "identity"),
    ("validation", .str "minimum two")] }
  let templates_changed := { original with templates := [("template", .str "revised form")] }
  let material := Anechoic.CanonModelEndpoint.applicable_model_hash_input
  (material original).toOption == (material reordered).toOption &&
    (material original).toOption != (material rules_changed).toOption &&
    (material original).toOption != (material templates_changed).toOption &&
    !(material { original with declarations := original.declarations ++ original.declarations }).isOk

#guard
  let basis : ModelCompiler.BuildBasis := ⟨invocation.scope.project, "source", "canonical"⟩
  let plan := Anechoic.CanonModelEndpoint.plan invocation.scope "7" basis "templates"
  let admitted := Anechoic.CanonBuildRun.start plan store "trace"
    (CanonAttemptFixtures.invocation invocation.scope .projectModel 7)
  admitted.result.toOption.any fun start =>
    let result := Anechoic.CanonModelEndpoint.build_model model_input "7" basis "templates" start
      store "trace" (fun _ => "") (fun _ => compiled_candidate basis) (fun _ => ModelEngineFixtures.observe .committed)
    result.terminal.any (·.outcome == .failed "compile_failed") &&
      !result.execution.confirmed_effects.contains (.db "canon.mrt_model" .rw)

#guard
  let valid (id : String) (kind : StructureBuilder.IdentityKind) (parent : Option String) :
      Declaration StructureBuilder.Identity :=
    ⟨id, id ++ ".md", [], .ok ⟨kind, parent, parent, .null⟩⟩
  let project := valid "project" .project none
  let component := valid "root" .component none
  let endpoint := valid "serve" .endpoint (some "root")
  let cyclic := valid "loop" .component (some "loop")
  let dependent := valid "child" .endpoint (some "loop")
  let selected := StructureBuilder.compile_identities [project, component, endpoint, cyclic, dependent] []
  (selected.identities.rows.map Prod.fst == ["project", "root", "serve"]) &&
    (selected.identities.rejected.map (·.id) == ["loop", "child"]) &&
    (StructureBuilder.compile_identities [component, endpoint] []).identities.rows.isEmpty

#guard
  let selected := FormalSpecBuilder.compile_declarations
    [⟨"bad", "bad.md", [], .error "Invalid Contract"⟩,
     ⟨"depends", "call.md", ["bad"], .ok .null⟩,
     ⟨"indirect", "other.md", ["depends"], .ok .null⟩,
     ⟨"left", "left.md", ["right"], .ok .null⟩,
     ⟨"right", "right.md", ["left"], .ok .null⟩] []
  (selected.formal_specs.rows.map Prod.fst == ["left", "right"]) &&
    (selected.formal_specs.rejected.map (·.id) == ["bad", "depends", "indirect"]) &&
    (FormalSpecBuilder.compile_declarations [⟨"bad", "bad.md", [], .error "Invalid Contract"⟩] []).formal_specs.rows.isEmpty

#guard
  let basis : ModelCompiler.BuildBasis := ⟨invocation.scope.project, "source", "canonical"⟩
  let plan := Anechoic.CanonModelEndpoint.plan invocation.scope "7" basis "templates"
  let admitted := Anechoic.CanonBuildRun.start plan store "trace"
    (CanonAttemptFixtures.invocation invocation.scope .projectModel 7)
  admitted.result.toOption.any fun start =>
    let compile_failure := fun error serving =>
      Anechoic.CanonModelEndpoint.build_model model_input "7" basis "templates" start store "trace"
        fixture_sha256 (fun _ => ⟨⟨.failed error serving, []⟩, ()⟩)
        (fun _ => ModelEngineFixtures.observe .committed)
    let canonical := Anechoic.Model.Stage2.ServedModel.canonical basis.canonical_model_hash
    let startup := Anechoic.Model.Stage2.ServedModel.project ⟨basis.canonical_model_hash, "startup"⟩
    let valid := fun selection (finished : Anechoic.CanonModelEndpoint.ModelCompletion) =>
      finished.serving_on_compile_failure == some selection && finished.runtime_commit.isNone &&
      finished.terminal.any (·.outcome == .failed "compile_failed") &&
      !finished.execution.confirmed_effects.contains (.db "canon.mrt_model" .rw)
    valid canonical (compile_failure (.compiler_unavailable "Project compile unavailable") canonical) &&
      valid startup (compile_failure (.canonical_validation_failed "Canonical rejected") startup)
