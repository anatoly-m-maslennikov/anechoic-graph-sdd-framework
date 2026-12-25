import stage2_model_publication

open Anechoic.Model.Stage2
namespace CompilerPilot

abbrev DecideBuild :=
  String → List ManifestWarning →
  Except ModelCompileError ProjectModelPin → ProjectModelBuildDecision

def validation_error (decide_build : DecideBuild) : Prop :=
  ∀ canonical warnings diagnostic,
    (decide_build canonical warnings (.error (.manifest_rejected diagnostic))).result =
      .failed (.canonical_validation_failed diagnostic) (.canonical canonical)

def compiler_unavailable (decide_build : DecideBuild) : Prop :=
  ∀ canonical warnings diagnostic,
    let decision := decide_build canonical warnings (.error (.compiler_unavailable diagnostic))
    decision.result = .failed (.compiler_unavailable diagnostic) (.canonical canonical) ∧
      decision.warnings = warnings

def validated_candidate (decide_build : DecideBuild) : Prop :=
  ∀ canonical warnings candidate,
    candidate.canonical_hash = canonical →
      (decide_build canonical warnings (.ok candidate)).result =
        .publish candidate

def stale_candidate (decide_build : DecideBuild) : Prop :=
  ∀ canonical warnings candidate,
    candidate.canonical_hash ≠ canonical →
      (decide_build canonical warnings (.ok candidate)).result =
        .failed .canonical_basis_changed (.canonical canonical)

def warnings_preserved (decide_build : DecideBuild) : Prop :=
  ∀ canonical warnings validation,
    (decide_build canonical warnings validation).warnings = warnings

end CompilerPilot
