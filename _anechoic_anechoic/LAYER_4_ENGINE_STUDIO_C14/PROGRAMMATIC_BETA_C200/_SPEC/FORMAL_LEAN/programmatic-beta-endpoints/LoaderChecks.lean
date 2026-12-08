import ReplyChecks

namespace Anechoic.Programmatic.Endpoint

def loaderScope : RuntimeScope := ⟨"project", "runtime", "instance"⟩

def loaderWatcher : WatcherAdmission := ⟨loaderScope, "shared", ["atoms"], ["src"]⟩

def loaderTestBasis : FormalBasis :=
  ⟨⟨loaderScope, "formal-job", "manifest", "atoms-0", ⟨"models", "templates", "identities", "declarations"⟩⟩, "model", "structure", "architecture"⟩

def loaderRuntime : RuntimeState :=
  let boot : BootInput := ⟨loaderScope, "framework", "settings", "manifest", "bootstrap",
    ["atoms"], ["src"], ⟨"project-db", "store"⟩, "open", .existing, []⟩
  { stage := .anechoicRunning, config := some boot, watcher := some loaderWatcher, activeBasis := some loaderTestBasis,
    anechoicPin := some "atoms-0", foregroundPin := some "atoms-0",
    bootstrapManifest := some "manifest",
    foreground := some ⟨loaderScope, .atomProjection, "framework", "bootstrap", "manifest", "atoms-0", "published"⟩,
    implementation := some ⟨loaderScope, "shared", loaderTestBasis, "cursor-1"⟩ }

def anechoicBatch : LoaderBatch :=
  ⟨loaderScope, "shared", "atoms-1", some "atoms-0", .continuous, ["atoms"], none, none, none,
    [.renamed "atoms/old" "atoms/new", .removed "atoms/gone"]⟩

def implementationBatch : LoaderBatch :=
  ⟨loaderScope, "shared", "code-1", none, .continuous, ["src"], some loaderTestBasis,
    some "cursor-1", some "cursor-2", [.changed "src/lib.rs"]⟩

def anechoicIssueTable : LoaderIssueTable := ⟨loaderScope, ⟨"atoms_issues", .anechoicParseIssues, false⟩⟩

def implementationIssueTable : LoaderIssueTable := ⟨loaderScope, ⟨"code_issues", .implementationParseIssues, false⟩⟩

def anechoicCommit : LoaderCommit :=
  ⟨{ scope := loaderScope, loader := .anechoic, watcher := "shared", generation := "atoms-1",
     previousGeneration := some "atoms-0", phase := .continuous, coveredPaths := ["atoms"],
     effects := [.renamed "atoms/old" "atoms/new", .removed "atoms/gone"], parseIssues := ["issue-1"] },
   "atoms_issues"⟩

def implementationCommit : LoaderCommit :=
  ⟨{ scope := loaderScope, loader := .implementation, watcher := "shared", generation := "code-1",
     previousGeneration := none, phase := .continuous, coveredPaths := ["src"],
     effects := [.changed "src/lib.rs"], parseIssues := [], schemaBasis := some loaderTestBasis,
     coveredSince := some "cursor-1", coveredThrough := some "cursor-2" }, "code_issues"⟩

example : acceptsReply load_anechoic (.succeeded (loaderCommitValue anechoicCommit)) = true ∧
    acceptsReply load_implementation (.succeeded (loaderCommitValue implementationCommit)) = true ∧
    acceptsReply load_anechoic (.succeeded (loaderCommitValue implementationCommit)) = false ∧
    acceptsReply load_implementation (.succeeded (loaderCommitValue anechoicCommit)) = false ∧
    conforms 32 stagingEffects
      (.array [.object [("operation", .text "move"), ("path", .text "atoms/new")]]) = false := by decide

example : (do
    let staged ← settleAnechoicLoad loaderRuntime anechoicBatch anechoicIssueTable anechoicCommit
    let complete ← settleImplementationLoad staged implementationBatch implementationIssueTable implementationCommit
    pure (complete.watcher, complete.anechoicPin, complete.implementationPin, complete.implementationCursor)) =
    some (some loaderWatcher, some "atoms-1", some "code-1", some "cursor-2") := by decide

example : settleAnechoicLoad loaderRuntime implementationBatch implementationIssueTable implementationCommit = none ∧
    settleImplementationLoad loaderRuntime anechoicBatch anechoicIssueTable anechoicCommit = none := by decide

example : let wrongWatcher := "other";
    settleAnechoicLoad loaderRuntime { anechoicBatch with watcher := wrongWatcher }
      anechoicIssueTable { anechoicCommit with receipt := { anechoicCommit.receipt with watcher := wrongWatcher } } =
      none := by decide

example : let otherScope := { loaderScope with instanceId := "another-instance" };
    settleImplementationLoad loaderRuntime { implementationBatch with scope := otherScope }
      { implementationIssueTable with scope := otherScope }
      { implementationCommit with receipt := { implementationCommit.receipt with scope := otherScope } } =
      none := by decide

example : settleAnechoicLoad loaderRuntime anechoicBatch anechoicIssueTable
    { anechoicCommit with parseIssueTable := implementationIssueTable.table.id } = none ∧
    settleAnechoicLoad loaderRuntime anechoicBatch
      { anechoicIssueTable with table := { anechoicIssueTable.table with role := .implementationParseIssues } }
      anechoicCommit = none ∧
    settleAnechoicLoad loaderRuntime anechoicBatch anechoicIssueTable
      { anechoicCommit with receipt := { anechoicCommit.receipt with parseIssues := [""] } } = none := by decide

example : let limitedPaths := ["atoms/current"];
    let move : ChangeEffect := .renamed "atoms/old" "atoms/current/new";
    settleAnechoicLoad loaderRuntime { anechoicBatch with coveredPaths := limitedPaths, observedEffects := [move] }
      anechoicIssueTable { anechoicCommit with receipt :=
        { anechoicCommit.receipt with
          coveredPaths := limitedPaths
          effects := [move] } } = none := by decide

example :
    let both : List ChangeEffect := [.renamed "atoms/old" "atoms/new", .renamed "atoms/file" "src/file",
      .renamed "outside/old" "outside/new"]
    let atomsBatch := { anechoicBatch with
      observedEffects := both
      coveredSince := some "cursor-1"
      coveredThrough := some "cursor-2" }
    let codeBatch := { implementationBatch with observedEffects := both }
    let atomsCommit := { anechoicCommit with receipt := { anechoicCommit.receipt with
      coveredSince := atomsBatch.coveredSince, coveredThrough := atomsBatch.coveredThrough,
      effects := [.renamed "atoms/old" "atoms/new", .removed "atoms/file"] } }
    let codeCommit := { implementationCommit with receipt := { implementationCommit.receipt with
      effects := [.created "src/file"] } }
    let settled := do
      let atoms ← settleAnechoicLoad loaderRuntime atomsBatch anechoicIssueTable atomsCommit
      settleImplementationLoad atoms codeBatch implementationIssueTable codeCommit
    settled.map (fun state => (state.anechoicPin, state.implementationPin)) =
      some (some "atoms-1", some "code-1") ∧
    settleAnechoicLoad loaderRuntime atomsBatch anechoicIssueTable
      { atomsCommit with receipt := { atomsCommit.receipt with effects := both } } = none ∧
    settleImplementationLoad loaderRuntime codeBatch implementationIssueTable
      { codeCommit with receipt := { codeCommit.receipt with effects := [] } } = none := by decide

example : settleAnechoicLoad loaderRuntime { anechoicBatch with generation := "unrelated" }
    anechoicIssueTable anechoicCommit = none ∧
    settleAnechoicLoad { loaderRuntime with anechoicPin := some "previous-generation" }
      anechoicBatch anechoicIssueTable anechoicCommit = none := by decide

example : let archiveBatch := { anechoicBatch with phase := .archiveComplete };
    let archiveCommit := { anechoicCommit with receipt := { anechoicCommit.receipt with phase := .archiveComplete } };
    settleAnechoicLoad loaderRuntime archiveBatch anechoicIssueTable anechoicCommit = none ∧
    (settleAnechoicLoad loaderRuntime archiveBatch anechoicIssueTable archiveCommit).bind RuntimeState.archivePin =
      some "atoms-1" := by decide

example : settleImplementationLoad { loaderRuntime with implementation := none } implementationBatch
    implementationIssueTable implementationCommit = none ∧
    settleImplementationLoad { loaderRuntime with activeBasis := some { loaderTestBasis with model := "new-model" } }
      implementationBatch implementationIssueTable implementationCommit = none := by decide

example : let wrongCursor := some "cursor-0";
    settleImplementationLoad loaderRuntime { implementationBatch with coveredSince := wrongCursor }
      implementationIssueTable { implementationCommit with receipt :=
        { implementationCommit.receipt with coveredSince := wrongCursor } } = none := by decide

example : let partialRoots := ["src/subtree"];
    settleImplementationLoad loaderRuntime { implementationBatch with coveredPaths := partialRoots, observedEffects := [] }
      implementationIssueTable { implementationCommit with receipt :=
        { implementationCommit.receipt with coveredPaths := partialRoots, effects := [] } } = none := by decide

example :
    let continued := { loaderRuntime with
      implementationPin := some "code-0"
      implementationSchemaBasis := some loaderTestBasis
      implementationCursor := some "cursor-1" }
    let batch := { implementationBatch with previousGeneration := some "code-0", coveredPaths := ["src/lib.rs"] }
    let commit := { implementationCommit with receipt :=
      { implementationCommit.receipt with previousGeneration := some "code-0", coveredPaths := ["src/lib.rs"] } }
    (settleImplementationLoad continued batch implementationIssueTable commit).bind RuntimeState.implementationPin =
      some "code-1" ∧
    settleImplementationLoad { continued with implementationCursor := some "different-cursor" } batch
      implementationIssueTable commit = none := by decide

example : [load_anechoic, load_implementation].all (fun loader =>
    (observedCase loader .succeeded).map OutcomeCase.effects == some [.staging, .diagnostics] &&
    (observedCase loader .failed).map OutcomeCase.effects == some [] &&
    (observedCase loader .unknown).map OutcomeCase.effects == some [] &&
    acceptsReply loader (.failed ⟨.sql, "staging_commit_failed", "The staging transaction failed"⟩)) =
    true ∧
    parserScope .anechoic = .sourceFormat ∧ parserScope .implementation = .implementationSchema ∧
    roleAdmitsWrite .anechoicLoader .publish .anechoicStage = true ∧
    roleAdmitsWrite .implementationLoader .publish .implementationStage = true ∧
    roleAdmitsWrite .anechoicLoader .publish .implementationParseIssues = false ∧
    roleAdmitsWrite .implementationLoader .publish .anechoicParseIssues = false ∧
    roleAdmitsWrite .implementationLoader .publish .implementationAnalysis = false := by decide

end Anechoic.Programmatic.Endpoint
