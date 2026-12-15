import stage2_model_publication

open Anechoic.Model.Stage2

private def baseline : ProjectModelPin := ⟨"canonical", "canonical-content"⟩
private def prior : ProjectModelPin := ⟨"canonical", "project-content"⟩
private def stale : ProjectModelPin := ⟨"old-canonical", "project-content"⟩
private def warning : ManifestWarning :=
  ⟨⟨"model/broken.md", none⟩, .diagnostic ⟨"Formal Manifest", .warning, "failed"⟩⟩

#guard (select_startup_model "canonical" none).serving == .canonical "canonical"
#guard (select_startup_model "canonical" (some prior)).serving == .project prior
#guard (select_startup_model "canonical" (some stale)).rebuild_after_canonical_change
#guard (select_startup_model "canonical" (some stale)).serving == .canonical "canonical"
#guard (decide_project_model_build "canonical" (some prior) true [warning] (.ok baseline)).result ==
  .failed .all_manifests_skipped (.canonical "canonical")
#guard (decide_project_model_build "canonical" (some stale) false [] (.ok stale)).result ==
  .failed .canonical_basis_changed (.canonical "canonical")
#guard (decide_project_model_build "canonical" (some prior) false []
    (.error (.manifest_rejected "foundation"))).result ==
  .failed (.canonical_validation_failed "foundation") (.canonical "canonical")
#guard (decide_project_model_build "canonical" (some prior) false [] (.ok baseline)).result == .publish baseline
#guard (decide_project_model_build "canonical" (some baseline) false [] (.ok baseline)).result == .unchanged baseline
#guard (decide_project_model_build "canonical" none false [warning] (.ok baseline)).warnings == [warning]

#eval IO.println "PASS Stage 2 Model publication, content comparison, and failed-build controls"
