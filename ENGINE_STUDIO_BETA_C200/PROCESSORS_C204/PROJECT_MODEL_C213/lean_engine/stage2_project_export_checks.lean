import project_model_export

open Lean Anechoic.Model Anechoic.Model.Stage2

private def compile (root : System.FilePath) (moduleName : String) (output : System.FilePath) : IO Unit := do
  let lean ← IO.appPath
  let searchPath ← IO.getEnv "LEAN_PATH"
  let env := #[
    ("LEAN_PATH", some (System.SearchPath.separator.toString.intercalate (root.toString :: searchPath.toList))),
    ("ANECHOIC_MODEL_TREE_OUTPUT", some output.toString)]
  let src := moduleName ++ ".lean"
  let result ← IO.Process.output {
    cmd := lean.toString
    cwd := some root
    env := env
    args := #["-DwarningAsError=true", "-o", moduleName ++ ".olean", src] }
  unless result.exitCode == 0 do
    throw (IO.userError s!"{src} failed: {result.stdout}{result.stderr}")

private def catalog (file : System.FilePath) : IO (Array Json) := do
  let model ← IO.ofExcept (Json.parse (← IO.FS.readFile file))
  IO.ofExcept (model.getObjValAs? (Array Json) "templates")

#eval IO.FS.withTempDir fun root => do
  let canonical := root / "canonical.json"
  let effective := root / "effective.json"
  IO.FS.writeFile (root / "CanonicalModelFixture.lean") "import project_model_export\nopen Anechoic.Model\nrun_cmd export_compiled_project_model []\n"
  compile root "CanonicalModelFixture" canonical
  IO.FS.writeFile (root / "ProjectAxiomFixture.lean") "import model_ownership_checks\nopen Anechoic.Model\ndef projectAxiom : AtomTemplate where\n  name := \"Project Axiom\"\n  token := \"project_axiom\"\n  scope := .project\n  parent := spec_atom_family.node_ref\n  sections := [\"Axiom\"]\n"
  compile root "ProjectAxiomFixture" effective
  IO.FS.writeFile (root / "EffectiveModelFixture.lean") "import project_model_export\nimport ProjectAxiomFixture\nopen Anechoic.Model Anechoic.Model.Stage2\nrun_cmd export_compiled_project_model [`ProjectAxiomFixture]\n"
  compile root "EffectiveModelFixture" effective
  IO.FS.writeFile (root / "ConsumerFixture.lean") "import EffectiveModelFixture\nopen Anechoic.Model Anechoic.Model.Stage2\n#guard (lookup_template .spec .project \"project_axiom\").isNone\n#guard ((lookup_template .spec .project \"project_axiom\" effective_project_templates).map (·.sections)) == some [\"Axiom\"]\n"
  compile root "ConsumerFixture" effective
  let base ← catalog canonical
  let extended ← catalog effective
  unless extended.size == base.size + 1 && extended.extract 0 base.size == base do
    throw (IO.userError "Project Model export changed the Canonical Template catalog")
  let addition := extended[base.size]!
  let id ← IO.ofExcept (addition.getObjValAs? String "id")
  let sections ← IO.ofExcept (addition.getObjValAs? (List String) "sections")
  unless id == "project_axiom" && sections == ["Axiom"] do
    throw (IO.userError "Exported and compiled Project Template layouts differ")
  IO.println "PASS checked Project Model export and separately imported validator catalog"
