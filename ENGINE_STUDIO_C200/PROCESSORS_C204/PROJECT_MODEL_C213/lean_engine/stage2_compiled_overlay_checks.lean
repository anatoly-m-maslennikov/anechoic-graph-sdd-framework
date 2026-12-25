import stage2_project_model_build

open Anechoic.Model.Stage2

private def require (name : String) (condition : Bool) : IO Unit :=
  unless condition do throw (IO.userError s!"Project Model build: {name}")

private def formal_body (name code : String) : String :=
  s!"## Summary\n{name}\n\n## Meaning\nFixture.\n\n## Formal Declaration\n\n```lean\n{code}\n```\n"

private def project (file : String) (name : Lean.Name) (code : String)
    (parent : Option ManifestSource := none) : ActiveProjectModelDeclaration :=
  ⟨⟨file, none⟩, name, .project_config, "model_declaration", some "ONT/CONT", true, formal_body name.toString code, parent⟩

private def template_code (name token : String) (scope := "project_config")
    (parent := "project_config_atom_family.node_ref") : String :=
  s!"def {name} : Anechoic.Model.AtomTemplate where\n  name := {repr name}\n  scope := .{scope}\n" ++
    s!"  parent := Anechoic.Model.{parent}\n  token := {token}"

private def run_lean (root : System.FilePath) (args : Array String) : IO IO.Process.Output := do
  let lean ← IO.appPath
  let search_path ← IO.getEnv "LEAN_PATH"
  IO.Process.output {
    cmd := lean.toString, cwd := some root,
    env := #[("LEAN_PATH", some (System.SearchPath.separator.toString.intercalate (root.toString :: search_path.toList)))],
    args := #["-DwarningAsError=true"] ++ args }

/-- Do not keep the import states of multiple candidate Models in the suite's
    Lean process. The driver still uses the real Manifest compiler. -/
private def compile (model : List ModelContribution) : IO (Except ModelCompileError ProjectModelPin) :=
  IO.FS.withTempDir fun root => do
    let suite ← IO.currentDir
    let driver := suite / "stage2_overlay_compile_driver.lean"
    let runner := suite / "run_canonical_manifest.lean"
    let request := root / "candidate.json"
    let reply := root / "outcome.json"
    IO.FS.writeFile request (Lean.toJson (model.map fun entry => Lean.Json.mkObj [
      ("module_name", Lean.toJson entry.module_name), ("code", Lean.toJson entry.code),
      ("template_id", Lean.toJson entry.template_id)])).compress
    let result ← run_lean root #["--run", driver.toString, request.toString, reply.toString, runner.toString]
    if result.exitCode != 0 then
      return .error (.compiler_unavailable s!"Candidate driver exited {result.exitCode}: {result.stdout}{result.stderr}")
    try
      let outcome ← IO.ofExcept (Lean.Json.parse (← IO.FS.readFile reply))
      let status ← IO.ofExcept (outcome.getObjValAs? String "status")
      let diagnostic ← IO.ofExcept (outcome.getObjValAs? String "diagnostic")
      match status with
      | "accepted" => return .ok ⟨"canonical", toString (hash (model.map (·.code)))⟩
      | "manifest_rejected" => return .error (.manifest_rejected diagnostic)
      | "compiler_unavailable" => return .error (.compiler_unavailable diagnostic)
      | _ => return .error (.compiler_unavailable s!"Unexpected candidate driver status: {status}")
    catch error => return .error (.compiler_unavailable s!"Invalid candidate driver reply: {error}")

private def base : ModelContribution :=
  ⟨⟨"canonical/Base.md", none⟩, `Base, .project, "import model_manifests\ndef canonical_value : String := \"base\"", none⟩

private def check_order_and_skips : IO Unit := do
  let provider := project "z-provider.md" `Provider ("import Base\n" ++ template_code "supplied" "canonical_value")
  let child := project "b-child.md" `Child ("import Provider\n" ++ template_code "consumed" "supplied.name")
  let grandchild := project "a-grandchild.md" `Grandchild
    ("import Base\n" ++ template_code "nested" "\"nested\"") (some child.source)
  let broken := project "c-broken.md" `Broken ("import Base\n" ++ template_code "invalid" "123")
  let skipped := project "d-dependent.md" `Dependent ("import Broken\n" ++ template_code "after_broken" "\"after_broken\"")
  let legacy := { project "e-legacy.md" `Legacy "" with body := "## Summary\nLegacy\n\n## Claim\nOld.\n" }
  let bad_header := { project "f-header.md" `Header
    ("import Base\n" ++ template_code "invalid_header" "\"invalid_header\"") with header_valid := false }
  let wrong_viewpoint := { project "g-view.md" `View
    ("import Base\n" ++ template_code "wrong_viewpoint" "\"wrong_viewpoint\"") with viewpoint := some "SWE/QA" }
  let first_cycle := project "h-cycle.md" `CycleA ("import CycleB\n" ++ template_code "a" "\"cycle_a\"")
  let second_cycle := project "i-cycle.md" `CycleB ("import CycleA\n" ++ template_code "b" "\"cycle_b\"")
  let cycle_user := project "j-cycle-user.md" `CycleUser ("import CycleA\n" ++ template_code "blocked" "\"blocked\"")
  let independent := project "k-independent.md" `Independent
    ("import Base\n" ++ template_code "independent" "\"independent\"")
  let conflicting := project "l-conflict.md" `Conflict
    ("import Base\n" ++ template_code "independent" "\"conflicting\"")
  let old_parent := { grandchild with
    source := ⟨"old-parent.md", none⟩
    module_name := `OldParent
    project_parent := some { child.source with atom_ref := some "AN-PC-001@2" } }
  let attempts ← IO.mkRef ([] : List Lean.Name)
  let validate := fun (model : List ModelContribution) => do
    attempts.modify (· ++ (model.getLast?.map (·.module_name)).toList)
    compile model
  let roster := [grandchild, child, broken, skipped, legacy, bad_header, wrong_viewpoint,
    first_cycle, second_cycle, cycle_user, independent, conflicting, provider, old_parent]
  let outcome ← build_stage2_project_model "canonical" (.canonical "canonical") [base] roster.reverse validate
  require "imports and exact parents precede consumers, and ready branches continue"
    ((← attempts.get) == [`Base, `Broken, `Independent, `Conflict, `Provider, `Child, `Grandchild])
  require "valid Model publishes with every skip reported"
    ((outcome.warnings.map (·.source)).eraseDups.length == 10 && match outcome.result with | .publish _ => true | _ => false)
  require "failed Project module blocks its importer"
    (outcome.warnings.contains ⟨skipped.source, .unavailable_dependency broken.source⟩)
  require "the same path with a different revision cannot supply a parent"
    (old_parent.project_parent.any (fun parent =>
      outcome.warnings.contains ⟨old_parent.source, .unavailable_dependency parent⟩))
  require "invalid Header, Viewpoint and legacy body retain source diagnostics"
    (outcome.warnings.contains ⟨bad_header.source, .diagnostic ⟨"Header", .warning, "Invalid Header"⟩⟩ &&
      outcome.warnings.any (·.source == wrong_viewpoint.source) &&
      outcome.warnings.contains ⟨legacy.source, .diagnostic ⟨"Claim", .warning, "Undeclared section"⟩⟩)
  require "each cycle member and dependent identifies what it waits for"
    (outcome.warnings.contains ⟨first_cycle.source, .dependency_cycle [second_cycle.source]⟩ &&
      outcome.warnings.contains ⟨second_cycle.source, .dependency_cycle [first_cycle.source]⟩ &&
      outcome.warnings.contains ⟨cycle_user.source, .dependency_cycle [first_cycle.source]⟩)
  require "a combined Lean conflict skips that entry only"
    (outcome.warnings.any fun warning => warning.source == conflicting.source &&
      match warning.reason with
      | .diagnostic issue => (issue.message.splitOn "already contains").length > 1
      | _ => false)

private def check_template_additions : IO Unit := do
  let consumer : ModelContribution := ⟨⟨"canonical/Consumer.md", none⟩, `Consumer, .project,
    "import Base\ndef required : String := canonical_value", none⟩
  let override := project "a-override.md" `Base ("import Consumer\n" ++ template_code "replacement" "\"replacement\"")
  let invalid := project "b-invalid.md" `BrokenTemplate ("import Base\n" ++ template_code "broken_template" "123")
  let good := project "c-good.md" `Additional ("import Base\n" ++ template_code "additional" "\"additional\"")
  let duplicate := project "d-duplicate.md" `Additional ("import Base\n" ++ template_code "other" "\"other\"")
  let derived := project "e-lean-field.md" `DerivedField
    ("import Base\n" ++ template_code "computed_token" "by exact \"computed_token\"")
  let canonical := [base, consumer]
  let .ok baseline ← compile canonical
    | throw (IO.userError "Expected the Canonical fixture to compile")
  let committed ← build_stage2_project_model "canonical" (.project baseline) canonical
    [duplicate, derived, override, invalid, good] compile
  let .publish published := committed.result | throw (IO.userError "Expected a fresh Project Config Template")
  require "a canonical module cannot be replaced with a Template"
    (committed.warnings.contains ⟨override.source, .duplicate_module `Base base.source⟩)
  require "the invalid Template has a compiler diagnostic"
    (committed.warnings.any fun warning =>
      warning.source == invalid.source && match warning.reason with
        | .diagnostic issue => (issue.message.splitOn "OfNat String 123").length > 1
        | _ => false)
  require "a second valid declaration is skipped"
    (committed.warnings.contains ⟨duplicate.source, .duplicate_module `Additional good.source⟩)
  let additions := [good, derived].map fun manifest =>
    let code := (formal_lean_source manifest.body "Formal Declaration").toOption.getD ""
    ⟨manifest.source, manifest.module_name, .project, code, some manifest.template_id⟩
  let .ok expected ← compile (canonical ++ additions)
    | throw (IO.userError "Expected the accepted Template additions")
  require "the Canonical compiler accepts a Template field defined in Lean"
    (published == expected && committed.warnings.length == 3)
  let cleared ← build_stage2_project_model "canonical" (.project published) canonical [] compile
  require "removing the last addition returns the canonical content for publication"
    (cleared.result == .publish baseline && cleared.warnings.isEmpty)
  let same_content ← build_stage2_project_model "canonical" (.project baseline) canonical [] compile
  require "the triggered build publishes even if the serving Model matches"
    (same_content.result == .publish baseline)
  let all_skipped ← build_stage2_project_model "canonical" (.project published) canonical [invalid] compile
  require "all supplied but invalid publishes Canonical with warnings"
    (all_skipped.result == .publish baseline && all_skipped.warnings.length == 1)
  let repeated ← build_stage2_project_model "canonical" (.project published) canonical [good, good] compile
  require "repeated Project paths are excluded with a source warning"
    (repeated.result == .publish baseline && repeated.warnings.map (·.source) == [good.source])
  let invalid_base := { base with code := "import model_manifests\n" ++ template_code "invalid_base" "123" }
  let failure ← build_stage2_project_model "canonical" (.project published) [invalid_base] [good] compile
  require "a failed canonical base stops before Project Declarations"
    (failure.warnings.isEmpty && match failure.result with
      | .failed (.canonical_validation_failed _) (.project serving) => serving == published
      | _ => false)

private def check_import_layers : IO Unit := do
  let edsl : ModelContribution := ⟨⟨"canonical/Primitive.md", none⟩, `Primitive, .edsl,
    "import Lean\ndef primitive : Nat := 1", none⟩
  let higher : ModelContribution := ⟨⟨"canonical/Abstract.md", none⟩, `Abstract, .abstract,
    "import Primitive\ndef abstract_value : String := toString primitive", none⟩
  let uses_abstract := project "allowed.md" `Allowed
    ("import Abstract\nimport Base\n" ++ template_code "result" "abstract_value")
  let uses_project := project "peer.md" `Peer ("import Allowed\n" ++ template_code "peer_result" "result.name")
  let blocked := template_code "blocked_template" "\"blocked_template\""
  let uses_edsl := project "edsl.md" `Disallowed ("import Primitive\n" ++ blocked)
  let uses_std := project "standard.md" `UsesLean ("import Lean\n" ++ blocked)
  let uses_unknown := project "unknown.md" `Unknown ("import Missing\n" ++ blocked)
  let reserved := project "reserved.md" `Lean.Local ("import Base\n" ++ blocked)
  let duplicate := project "duplicate.md" `Duplicate ("import Abstract\nimport Abstract\n" ++ blocked)
  let changes_layer := project "layer.md" `Abstract ("import Base\n" ++ blocked)
  let bad := [uses_edsl, uses_std, uses_unknown, reserved, duplicate, changes_layer]
  let attempted ← IO.mkRef ([] : List Lean.Name)
  let validate := fun (model : List ModelContribution) => do
    attempted.modify (· ++ (model.getLast?.map (·.module_name)).toList)
    compile model
  let outcome ← build_stage2_project_model "canonical" (.canonical "canonical") [edsl, higher, base]
    (bad ++ [uses_project, uses_abstract]) validate
  require "only admitted L2 and L3 imports reach compilation"
    ((← attempted.get) == [`Base, `Allowed, `Peer])
  require "all import refusals carry their source warnings"
    ((outcome.warnings.map (·.source)).isPerm (bad.map (·.source)))
  require "the independently admitted Project Model publishes"
    (match outcome.result with | .publish _ => true | _ => false)
  let abstract_override := project "replacement.md" `Abstract blocked
  let override ← build_stage2_project_model "canonical" (.canonical "canonical") [edsl, higher, base]
    [abstract_override, uses_abstract] compile
  require "a canonical abstract layer replacement is refused while a valid addition publishes"
    (override.warnings.contains ⟨abstract_override.source, .duplicate_module `Abstract higher.source⟩ &&
      match override.result with | .publish _ => true | _ => false)

private def check_compiler_outage : IO Unit := do
  let rejected := project "a-reject.md" `Rejected ("import Base\n" ++ template_code "rejected" "true")
  let valid := project "b-valid.md" `Valid ("import Base\n" ++ template_code "retained" "\"retained\"")
  let unavailable := project "c-unavailable.md" `Unavailable
    ("import Base\n" ++ template_code "unavailable" "\"unavailable\"")
  let later := project "d-later.md" `Later ("import Base\n" ++ template_code "later" "\"later\"")
  let prior : ProjectModelPin := ⟨"canonical", "already-serving"⟩
  let diagnostic := "Compiler disconnected before evaluating the candidate"
  let attempts ← IO.mkRef ([] : List Lean.Name)
  let validate := fun (model : List ModelContribution) => do
    attempts.modify (· ++ (model.getLast?.map (·.module_name)).toList)
    if model.any (·.module_name == unavailable.module_name) then
      return .error (.compiler_unavailable diagnostic)
    compile model
  let outcome ← build_stage2_project_model "canonical" (.project prior) [base]
    [later, rejected, unavailable, valid] validate
  require "Project compiler outage selects Canonical without publishing the candidate"
    (outcome.result == .failed (.compiler_unavailable diagnostic) (.canonical "canonical"))
  require "compiler outage stops further compilation and keeps earlier rejection warnings"
    ((← attempts.get) == [`Base, `Rejected, `Valid, `Unavailable] &&
      outcome.warnings.map (·.source) == [rejected.source])
  let calls ← IO.mkRef 0
  let launch_error := IO.userError "Cannot launch the compiler"
  let baseline ← build_stage2_project_model "canonical" (.canonical "canonical") [base] [valid] fun _ => do
    calls.modify (· + 1)
    throw launch_error
  require "compiler IO errors during Canonical validation are typed outages"
    (baseline.result == .failed (.compiler_unavailable launch_error.toString) (.canonical "canonical") &&
      baseline.warnings.isEmpty && (← calls.get) == 1)

private def check_atom_families : IO Unit := do
  let fixture := fun (file : String) (module_name : Lean.Name) (token scope parent : String) =>
    project file module_name
      ("import Base\n" ++ template_code module_name.toString (reprStr token) scope parent ++
        "\n  sections := [\"Notes\"]")
  let spec := fixture "a-spec.md" `ProjectDecision "project_review" "project" "spec_atom_family.node_ref"
  let ticket := fixture "b-ticket.md" `ProjectTask "project_review" "ticket" "task_template.ref"
  let config := fixture "c-config.md" `ProjectConfig "project_review" "project_config" "project_config_atom_family.node_ref"
  let shadow := fixture "d-shadow.md" `ShadowTicket "task" "ticket" "task_template.ref"
  let wrong_scope := fixture "e-family.md" `WrongFamily "wrong_family" "ticket" "spec_atom_family.node_ref"
  let result ← build_stage2_project_model "canonical" (.canonical "canonical") [base]
    [wrong_scope, shadow, config, ticket, spec] compile
  require "one Token can name different additions in three families"
    (match result.result with | .publish _ => true | _ => false)
  require "the checked compiler rejects collisions and scope mismatches"
    ((result.warnings.map (·.source)) == [shadow.source, wrong_scope.source])
  IO.println "PASS compiled Project Config Template additions in all Atom families"

private def check_projected_headings : IO Unit := do
  let fixture := fun path module_name name token (heading : String) =>
    project path module_name ("import Base\n" ++ template_code name token ++ s!"\n  sections := [{repr heading}]")
  let first := fixture "a-first.md" `First "first_review" "\"FIRST\"" "Reviewer note"
  let conflict := fixture "b-conflict.md" `Conflict "later_review" "\"LATER\"" "reviewer note"
  let reused := fixture "c-reused.md" `Reused "other_review" "\"OTHER\"" "Reviewer note"
  let result ← build_stage2_project_model "canonical" (.canonical "canonical") [base]
    [reused, conflict, first] compile
  let retained ← build_stage2_project_model "canonical" (.canonical "canonical") [base] [reused, first] compile
  require "first projected spelling is retained, and an exact reuse still publishes"
    (result.result == retained.result && retained.warnings.isEmpty &&
      (match retained.result with | .publish _ => true | _ => false) && result.warnings.any fun warning =>
      warning.source == conflict.source && match warning.reason with
      | .diagnostic issue => (issue.message.splitOn "conflicting published column").length > 1
      | _ => false)
  require "only the later incompatible declaration warns" (result.warnings.length == 1)

private def await_lanes (first second : Task (Except IO.Error Unit)) : IO Unit := do
  let first_result ← IO.wait first
  let second_result ← IO.wait second
  match first_result, second_result with
  | .ok (), .ok () => pure ()
  | .error error, .ok () => throw error
  | .ok (), .error error => throw error
  | .error first_error, .error second_error =>
    throw (IO.userError s!"Compiled overlay lane one failed: {first_error}\nCompiled overlay lane two failed: {second_error}")

run_cmd do
  let first ← IO.asTask do
    check_order_and_skips
    check_template_additions
    check_atom_families
  let second ← IO.asTask do
    check_projected_headings
    check_import_layers
    check_compiler_outage
  await_lanes first second
  IO.println "PASS Canonical compiler for Project Template additions, order, cycles, skips, import layers and publication"
  IO.println "PASS typed compiler outages stop Canonical and Project validation without publication"
