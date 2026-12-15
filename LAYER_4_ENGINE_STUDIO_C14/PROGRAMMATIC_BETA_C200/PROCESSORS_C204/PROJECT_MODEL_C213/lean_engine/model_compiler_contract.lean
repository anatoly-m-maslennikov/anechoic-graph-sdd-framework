import stage2_model_publication

open Anechoic.Model.Stage2
namespace CompilerPilot

abbrev DecideBuild :=
  String → Option ProjectModelPin → Bool → List ManifestWarning →
  Except ModelCompileError ProjectModelPin → ProjectModelBuildDecision

def served (canonical : String) (prior : Option ProjectModelPin) : ServedModel :=
  match prior with
  | some pin => if pin.canonical_hash == canonical then .project pin else .canonical canonical
  | none => .canonical canonical

def all_skipped (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior warnings candidate,
    (decide_build canonical prior true warnings (.ok candidate)).result =
      .failed .all_manifests_skipped (served canonical prior)

def validation_error (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior warnings diagnostic,
    (decide_build canonical prior false warnings (.error (.manifest_rejected diagnostic))).result =
      .failed (.canonical_validation_failed diagnostic) (served canonical prior)

def compiler_unavailable (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior skipped warnings diagnostic,
    let decision := decide_build canonical prior skipped warnings (.error (.compiler_unavailable diagnostic))
    decision.result = .failed (.compiler_unavailable diagnostic) (served canonical prior) ∧
      decision.warnings = warnings

def validated_candidate (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior warnings candidate,
    candidate.canonical_hash = canonical →
      (decide_build canonical prior false warnings (.ok candidate)).result =
        (if prior == some candidate then .unchanged candidate else .publish candidate)

def stale_candidate (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior warnings candidate,
    candidate.canonical_hash ≠ canonical →
      (decide_build canonical prior false warnings (.ok candidate)).result =
        .failed .canonical_basis_changed (served canonical prior)

def warnings_preserved (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior all_skipped warnings validation,
    (decide_build canonical prior all_skipped warnings validation).warnings = warnings

end CompilerPilot
