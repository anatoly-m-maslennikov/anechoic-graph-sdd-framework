import CanonBuilder
import AtomProjection
import RuntimeChecks
import CanonModelEndpoint
import ModelEngineFixtures
import CanonAttemptFixtures

open CanonBuilder FormalSpec

private def invocation : Invocation Unit := ⟨⟨"test-project", "test-runtime", "test-instance"⟩, "7", ()⟩

private def fixture_sha256 (_ : String) : String := String.ofList (List.replicate 64 'a')

private def store := CanonAttemptFixtures.store invocation.scope ⟨"project", "store"⟩

private def model_input : Anechoic.Programmatic.FormalInput :=
  let attempt := CanonAttemptFixtures.invocation invocation.scope .projectModel 7
  ⟨invocation.scope, invocation.attempt_id,
    (attempt.basis.formalInputs.map (·.manifest)).getD "",
    attempt.basis.generationPins.head!,
    ⟨"source", "templates", "identities", "spec"⟩⟩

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
