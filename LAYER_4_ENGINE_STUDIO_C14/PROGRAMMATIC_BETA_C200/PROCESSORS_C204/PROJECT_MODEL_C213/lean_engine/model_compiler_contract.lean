import stage2_model_publication

open Anechoic.Model.Stage2
namespace CompilerPilot

abbrev DecideBuild :=
  String → Bool → List ManifestWarning →
  Except ModelCompileError ProjectModelPin → ProjectModelBuildDecision

def all_skipped (decide_build : DecideBuild) : Prop :=
  ∀ canonical warnings candidate,
    (decide_build canonical true warnings (.ok candidate)).result =
      .failed .all_manifests_skipped (.canonical canonical)

def validation_error (decide_build : DecideBuild) : Prop :=
  ∀ canonical warnings diagnostic,
    (decide_build canonical false warnings (.error (.manifest_rejected diagnostic))).result =
      .failed (.canonical_validation_failed diagnostic) (.canonical canonical)

def compiler_unavailable (decide_build : DecideBuild) : Prop :=
  ∀ canonical skipped warnings diagnostic,
    let decision := decide_build canonical skipped warnings (.error (.compiler_unavailable diagnostic))
    decision.result = .failed (.compiler_unavailable diagnostic) (.canonical canonical) ∧
      decision.warnings = warnings

def validated_candidate (decide_build : DecideBuild) : Prop :=
  ∀ canonical warnings candidate,
    candidate.canonical_hash = canonical →
      (decide_build canonical false warnings (.ok candidate)).result =
        .publish candidate

def stale_candidate (decide_build : DecideBuild) : Prop :=
  ∀ canonical warnings candidate,
    candidate.canonical_hash ≠ canonical →
      (decide_build canonical false warnings (.ok candidate)).result =
        .failed .canonical_basis_changed (.canonical canonical)

def warnings_preserved (decide_build : DecideBuild) : Prop :=
  ∀ canonical all_skipped warnings validation,
    (decide_build canonical all_skipped warnings validation).warnings = warnings

end CompilerPilot
