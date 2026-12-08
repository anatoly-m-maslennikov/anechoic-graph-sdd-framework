import stage2_model_publication

open Anechoic.Model.Stage2

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"Model publication case failed: {name}")

#eval show IO Unit from do
  let canonical := "canonical-new"
  let published := ProjectModelPin.mk canonical "published"
  let stale := ProjectModelPin.mk "canonical-old" "published"
  let candidate := ProjectModelPin.mk canonical "verified-candidate"
  let startup := select_startup_model canonical (some stale)
  require "canonical change queues a rebuild and serves the new canonical Model"
    (startup.rebuild_after_canonical_change && startup.serving == .canonical canonical)
  let current := select_startup_model canonical (some published)
  require "same canonical Model serves the published Model without a change trigger"
    (!current.rebuild_after_canonical_change && current.serving == .project published)
  require "no published Model serves the canonical Model"
    ((select_startup_model canonical none).serving == .canonical canonical)
  let broken := CheckedManifest.mk ⟨"model/broken.md", some "AN-C-1@1"⟩ []
    [⟨"Formal Manifest", .error, "Lean compilation failed"⟩]
  let all_skipped ← IO.ofExcept (admit_checked_manifests [broken])
  let retained := decide_project_model_build canonical (some published) all_skipped (.ok candidate)
  require "all skipped is an error and retains a same-basis published Model"
    (retained.result == .failed .all_manifests_skipped (.project published))
  require "all skipped preserves source warnings" (retained.warnings == all_skipped.warnings)
  let fallback := decide_project_model_build canonical (some stale) all_skipped (.ok candidate)
  require "all skipped cannot retain a stale-basis Project Model"
    (fallback.result == .failed .all_manifests_skipped (.canonical canonical))
  let first := decide_project_model_build canonical none all_skipped (.ok candidate)
  require "all skipped with no previous publication serves canonical"
    (first.result == .failed .all_manifests_skipped (.canonical canonical))
  let empty ← IO.ofExcept (admit_checked_manifests [])
  require "an empty roster is distinct from all Manifests being skipped"
    ((decide_project_model_build canonical none empty (.ok candidate)).result ==
      .no_project_input)
  let accepted := CheckedManifest.mk ⟨"model/accepted.md", some "AN-C-2@1"⟩ [] []
  let partial_admission ← IO.ofExcept (admit_checked_manifests [broken, accepted])
  let successful := decide_project_model_build canonical (some stale) partial_admission (.ok candidate)
  require "partial build can publish a canonically validated candidate on the new basis"
    (successful.result == .publish candidate && successful.warnings == all_skipped.warnings)
  let rejected := decide_project_model_build canonical (some published) partial_admission
    (.error "Model conflict")
  require "combined Model rejection prevents publication even when a Manifest passed"
    (rejected.result == .failed (.canonical_validation_failed "Model conflict") (.project published) &&
      rejected.warnings == all_skipped.warnings)
  let old_candidate := decide_project_model_build canonical (some stale) partial_admission (.ok stale)
  require "a validated candidate from an older canonical basis cannot publish"
    (old_candidate.result == .failed .canonical_basis_changed (.canonical canonical))
  IO.println "PASS 11 Stage 2 Model publication controls"
