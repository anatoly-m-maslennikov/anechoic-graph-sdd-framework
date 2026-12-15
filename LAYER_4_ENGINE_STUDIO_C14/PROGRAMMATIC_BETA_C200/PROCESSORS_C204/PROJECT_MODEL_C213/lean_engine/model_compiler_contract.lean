import stage2_model_publication

open Anechoic.Model.Stage2
namespace CompilerPilot

abbrev DecideBuild :=
  String → Option ProjectModelPin → Bool → List ManifestWarning →
  Except String ProjectModelPin → ProjectModelBuildDecision

def served (canonical : String) (prior : Option ProjectModelPin) : ServedModel :=
  match prior with
  | some pin => if pin.canonical_hash == canonical then .project pin else .canonical canonical
  | none => .canonical canonical

def all_skipped (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior warnings validation,
    (decide_build canonical prior true warnings validation).result =
      .failed .all_manifests_skipped (served canonical prior)

def validation_error (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior warnings diagnostic,
    (decide_build canonical prior false warnings (.error diagnostic)).result =
      .failed (.canonical_validation_failed diagnostic) (served canonical prior)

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
