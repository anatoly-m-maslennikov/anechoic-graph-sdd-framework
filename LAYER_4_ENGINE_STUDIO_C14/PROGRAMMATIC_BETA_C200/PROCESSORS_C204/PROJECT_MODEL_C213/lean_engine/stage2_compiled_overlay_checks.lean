import stage2_project_model_build

open Anechoic.Model.Stage2

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"Compiled overlay case failed: {name}")

private def compile_source (root : System.FilePath) (name source : String) : IO IO.Process.Output := do
  let lean ← IO.appPath
  IO.FS.writeFile (root / s!"{name}.lean") source
  IO.Process.output
    { cmd := lean.toString, cwd := some root, env := #[("LEAN_PATH", some root.toString)],
      args := #["-DwarningAsError=true", "-o", s!"{name}.olean", s!"{name}.lean"] }

private def compile_module (root : System.FilePath) (name source : String) : IO Unit := do
  let result ← compile_source root name source
  unless result.exitCode == 0 do
    throw (IO.userError s!"Expected {name} to compile: {result.stdout}{result.stderr}")

private def compile_consumer (provider_source consumer_source : String) : IO IO.Process.Output :=
  IO.FS.withTempDir fun root => do
    let lean ← IO.appPath
    compile_module root "Stage2FixtureProvider" provider_source
    IO.FS.writeFile (root / "Stage2FixtureConsumer.lean") consumer_source
    IO.Process.output
      { cmd := lean.toString, cwd := some root, env := #[("LEAN_PATH", some root.toString)],
        args := #["-DwarningAsError=true", "Stage2FixtureConsumer.lean"] }

private def contribution (path : String) (name : Lean.Name) (value : String) :
    ModelContribution String :=
  ⟨⟨path, none⟩, name, value⟩

private def check_combined_failure : IO Unit :=
  IO.FS.withTempDir fun root => do
    let lean ← IO.appPath
    let left := contribution "project/left.md" `Model.Left "def stage2_shared : Nat := 1\n"
    let right := contribution "project/right.md" `Model.Right "def stage2_shared : String := \"right\"\n"
    compile_module root "Stage2Left" left.value
    compile_module root "Stage2Right" right.value
    let overlay ← IO.ofExcept (compose_named_model_overlay [] [] [⟨left, []⟩, ⟨right, []⟩])
    require "both individually compiled sources pass Manifest selection"
      (overlay.effective.map (·.source) == [left.source, right.source])
    IO.FS.writeFile (root / "Stage2Combined.lean") "import Stage2Left\nimport Stage2Right\n"
    let combined ← IO.Process.output
      { cmd := lean.toString, cwd := some root, env := #[("LEAN_PATH", some root.toString)],
        args := #["-DwarningAsError=true", "Stage2Combined.lean"] }
    require "combined compilation detects the actual declaration conflict"
      (combined.exitCode != 0 &&
        (combined.stdout.splitOn "environment already contains 'stage2_shared'").length > 1)
    let candidate := ProjectModelPin.mk "canonical" "combined-candidate"
    let validation := if combined.exitCode == 0 then .ok candidate else .error combined.stdout
    let result := decide_project_model_build "canonical" none overlay.admission validation
    require "combined compilation failure prevents publication"
      (result.result == .failed (.canonical_validation_failed combined.stdout) (.canonical "canonical"))

private def formal_body (name code : String) : String :=
  s!"## Summary\n{name}\n\n## Meaning\nFixture.\n\n## Formal Manifest\n\n```lean\n{code}```\n"

private def check_project_build : IO Unit := do
  let legacy : ActiveModelManifest :=
    ⟨⟨"a-legacy.md", some "AN-C-1@1"⟩, .project_config, "node_manifest", some "ONT/CONT", true,
      "## Summary\nLegacy Manifest\n\n## Claim\nOld headings.\n"⟩
  let broken : ActiveModelManifest :=
    ⟨⟨"b-invalid-lean.md", some "AN-C-2@1"⟩, .project_config, "node_manifest", some "ONT/CONT", true,
      formal_body "Invalid Lean" "def broken : Nat := \"wrong type\"\n"⟩
  let child : ActiveModelManifest :=
    ⟨⟨"c-child.md", some "AN-C-3@1"⟩, .project_config, "node_manifest", some "ONT/CONT", true,
      formal_body "Child" "def child : Nat := 1\n"⟩
  let grandchild : ActiveModelManifest :=
    ⟨⟨"d-grandchild.md", some "AN-C-4@1"⟩, .project_config, "node_manifest", some "ONT/CONT", true,
      formal_body "Grandchild" "def grandchild : Nat := 2\n"⟩
  let independent : ActiveModelManifest :=
    ⟨⟨"e-independent.md", some "AN-C-5@1"⟩, .project_config, "node_manifest", some "ONT/CONT", true,
      formal_body "Independent" "def independent : Nat := 3\n"⟩
  let bad_header := { independent with source := ⟨"f-invalid-header.md", none⟩, header_valid := false }
  let wrong_viewpoint := { independent with
    source := ⟨"g-wrong-viewpoint.md", none⟩, viewpoint := some "SWE/QA" }
  let canonical := contribution "canonical/base.md" `Model.Canonical "def base : Nat := 0\n"
  let compiled ← IO.mkRef ([] : List ManifestSource)
  let validated ← IO.mkRef ([] : List (List ManifestSource))
  let compile := fun (source : ManifestSource) code => IO.FS.withTempDir fun root => do
    compiled.modify (· ++ [source])
    let result ← compile_source root "Stage2ProjectSource" code
    if result.exitCode != 0 then return .error ⟨"Formal Manifest", .error, result.stdout⟩
    let dependencies := if source == child.source then [broken.source]
      else if source == grandchild.source then [child.source] else []
    return .ok (ProjectContribution.mk ⟨source, Lean.Name.mkSimple source.path, code⟩ dependencies)
  let validate := fun (effective : List (ModelContribution String)) => IO.FS.withTempDir fun root => do
    validated.modify (· ++ [effective.map (·.source)])
    let result ← compile_source root "Stage2EffectiveModel" (String.join (effective.map (·.value)))
    return if result.exitCode == 0 then .ok (ProjectModelPin.mk "canonical" "combined")
      else .error result.stdout
  let roster := [legacy, broken, child, grandchild, independent, bad_header, wrong_viewpoint]
  let result ← build_stage2_project_model "canonical" none [canonical] [] roster compile validate
  require "invalid Active Headers, Viewpoints, and legacy Content stop before the compiler"
    ((← compiled.get) == [broken.source, child.source, grandchild.source, independent.source])
  require "only independent successful contributions enter combined compilation"
    ((← validated.get) == [[canonical.source, independent.source]] &&
      result.result == .publish ⟨"canonical", "combined"⟩)
  require "all omissions remain observable after publication"
    (result.warnings.contains ⟨legacy.source, .diagnostic ⟨"Claim", .warning, "Undeclared section"⟩⟩ &&
      result.warnings.contains ⟨bad_header.source, .diagnostic ⟨"Header", .warning, "Invalid Header"⟩⟩ &&
      result.warnings.contains ⟨wrong_viewpoint.source,
        .diagnostic ⟨"Header.Directive.Project Config.Viewpoint", .warning, "Expected a Viewpoint in the ONT/CONTINUANT branch"⟩⟩ &&
      result.warnings.contains ⟨child.source, .unavailable_dependency broken.source⟩ &&
      result.warnings.contains ⟨grandchild.source, .unavailable_dependency child.source⟩ &&
      result.warnings.any (fun warning => warning.source == broken.source &&
        match warning.reason with
        | .diagnostic diagnostic => (diagnostic.message.splitOn "Type mismatch").length > 1
        | _ => false))
  let failed ← build_stage2_project_model "canonical" none [canonical] []
    [legacy, broken] compile validate
  require "an all-skipped build does not invoke combined compilation"
    ((← validated.get).length == 1 &&
      failed.result == .failed .all_manifests_skipped (.canonical "canonical"))
  let foreign_compiler := fun _ _ => pure (.ok (ProjectContribution.mk canonical []))
  let refused ←
    try
      let _ ← build_stage2_project_model "canonical" none [canonical] []
        [independent] foreign_compiler validate
      pure false
    catch error =>
      pure ((error.toString.splitOn "Compiler returned a different Manifest source").length > 1)
  require "a foreign compiler result cannot reach combined validation"
    (refused && (← validated.get).length == 1)

#eval show IO Unit from do
  let canonical := contribution "canonical/provider.md" `Model.Provider
    "def required : Nat := 1\ndef obsolete : Nat := 0\n"
  let consumer := contribution "canonical/consumer.md" `Model.Consumer
    "import Stage2FixtureProvider\ndef supported : Nat := required\n"
  let compatible := contribution "project/compatible.md" `Model.Provider
    "def required : Nat := 2\ndef added : Nat := 3\n"
  let missing := contribution "project/missing.md" `Model.Provider "def added : Nat := 3\n"
  let incompatible := contribution "project/incompatible.md" `Model.Provider "def required : String := \"x\"\n"
  let canonical_result ← compile_consumer canonical.value consumer.value
  let compatible_result ← compile_consumer compatible.value consumer.value
  let missing_result ← compile_consumer missing.value consumer.value
  let incompatible_result ← compile_consumer incompatible.value consumer.value
  require "canonical and compatible providers compile with the same consumer"
    (canonical_result.exitCode == 0 && compatible_result.exitCode == 0)
  require "removed declaration fails at the actual consumer"
    (missing_result.exitCode != 0 &&
      (missing_result.stdout.splitOn "Unknown identifier `required`").length > 1)
  require "changed type fails at the actual consumer"
    (incompatible_result.exitCode != 0 &&
      (incompatible_result.stdout.splitOn "Type mismatch").length > 1)
  let candidates := [canonical, compatible, missing, incompatible]
  let results := [canonical_result, compatible_result, missing_result, incompatible_result]
  let evidence := (candidates.zip results).map fun (manifest, result) =>
    (manifest.value, result.exitCode == 0)
  let dependency : CanonicalDependency String :=
    ⟨consumer.qualified_name, canonical.qualified_name, `required,
      fun value => (evidence.find? (·.1 == value)).any (·.2)⟩
  let valid ← IO.ofExcept (compose_named_model_overlay [canonical, consumer] [dependency]
    [⟨compatible, []⟩])
  require "whole replacement keeps the exact compiled compatible contribution"
    (valid.effective.map (·.value) == [consumer.value, compatible.value] &&
      valid.admission.warnings.isEmpty)
  for rejected in [missing, incompatible] do
    let result ← IO.ofExcept (compose_named_model_overlay [canonical, consumer] [dependency]
      [⟨rejected, []⟩])
    require "rejection restores the exact compiled canonical provider and consumer"
      (result.effective.map (·.value) == [canonical.value, consumer.value] &&
        result.admission.retained.isEmpty &&
        result.admission.warnings ==
          [⟨rejected.source, .broken_canonical_dependency consumer.source `required⟩])
  check_combined_failure
  check_project_build
  IO.println "PASS 14 Stage 2 compiler-backed build and publication controls"
