import stage2_model_name_selection
import stage2_model_publication

open Anechoic.Model.Stage2

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"Compiled overlay case failed: {name}")

private def compile_module (root : System.FilePath) (name source : String) : IO Unit := do
  let lean ← IO.appPath
  IO.FS.writeFile (root / s!"{name}.lean") source
  let result ← IO.Process.output
    { cmd := lean.toString, cwd := some root, env := #[("LEAN_PATH", some root.toString)],
      args := #["-DwarningAsError=true", "-o", s!"{name}.olean", s!"{name}.lean"] }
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
    let overlay ← IO.ofExcept ((compose_named_model_overlay [] [] [⟨left, []⟩, ⟨right, []⟩]).mapError reprStr)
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
  let valid ← IO.ofExcept ((compose_named_model_overlay [canonical, consumer] [dependency]
    [⟨compatible, []⟩]).mapError reprStr)
  require "whole replacement keeps the exact compiled compatible contribution"
    (valid.effective.map (·.value) == [consumer.value, compatible.value] &&
      valid.admission.warnings.isEmpty)
  for rejected in [missing, incompatible] do
    let result ← IO.ofExcept ((compose_named_model_overlay [canonical, consumer] [dependency]
      [⟨rejected, []⟩]).mapError reprStr)
    require "rejection restores the exact compiled canonical provider and consumer"
      (result.effective.map (·.value) == [canonical.value, consumer.value] &&
        result.admission.retained.isEmpty &&
        result.admission.warnings ==
          [⟨rejected.source, .broken_canonical_dependency consumer.source `required⟩])
  check_combined_failure
  IO.println "PASS nine Stage 2 compiler-backed overlay and publication controls"
