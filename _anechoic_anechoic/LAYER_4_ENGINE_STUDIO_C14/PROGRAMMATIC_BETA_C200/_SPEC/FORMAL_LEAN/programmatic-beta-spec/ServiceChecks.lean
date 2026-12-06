import Manifest

namespace Anechoic.Programmatic

def oldResult : RetainedResult := ⟨"result-1", "run-1", "database-1"⟩
def replacementResult : RetainedResult := ⟨"result-2", "run-2", "database-2"⟩
def initialWorkbench : WorkbenchState := ⟨"database-1", [oldResult], [⟨"view", "result-1"⟩]⟩
def rebuilt : WorkbenchState := sourceRefresh initialWorkbench "database-2"

example : pageSnapshot rebuilt "result-1" = some oldResult := by decide
example : rebuilt.dataPin = "database-2" := by decide

theorem ordinaryRefreshKeepsPages (state : WorkbenchState) (pin id : String) :
    pageSnapshot (sourceRefresh state pin) id = pageSnapshot state id := rfl

theorem resultFailureKeepsCommittedData (state : WorkbenchState) (id message : String) :
    settleResultRefresh state id (.failed message) = .failed state message := rfl

example : settleResultRefresh rebuilt "result-1" (.replaced replacementResult) =
    .succeeded ⟨"database-2", [replacementResult], [⟨"view", "result-2"⟩]⟩ := by decide

example :
    let coverage : List GraphCoverage := [⟨⟨.asIs, "import"⟩, [.implementation "src/a"]⟩]
    graphWorkNeeded { previous := coverage, current := coverage } = [] := by decide

example :
    let coverage : List GraphCoverage :=
      [⟨⟨.asIs, "import"⟩, [.implementation "src/a", .architecture "contract"]⟩,
        ⟨⟨.toBe, "directed-edge"⟩, [.architecture "contract"]⟩,
        ⟨⟨.comparison, "site"⟩, [.implementation "src/a", .architecture "contract"]⟩,
        ⟨⟨.asIs, "independent-call"⟩, [.implementation "src/b"]⟩]
    let change : GraphChange := ⟨[.architecture "contract"], coverage, coverage⟩
    graphWorkNeeded change = [.asIs, .toBe, .comparison] ∧
    affectedGraphKeys change = [⟨.asIs, "import"⟩, ⟨.toBe, "directed-edge"⟩, ⟨.comparison, "site"⟩] := by decide

example :
    let coverage : List GraphCoverage :=
      [⟨⟨.asIs, "import"⟩, [.implementation "src/a"]⟩,
        ⟨⟨.specBind, "bind"⟩, [.specBind "bind"]⟩,
        ⟨⟨.comparison, "site"⟩, [.implementation "src/a", .specBind "bind"]⟩]
    graphWorkNeeded { inputs := [.specBind "bind"], previous := coverage, current := coverage } =
      [.specBind, .comparison] := by decide

def touched : List FileEffect := [⟨"atoms/a.md", .present "a-sha"⟩]

example : confirmsEdit ⟨some touched, .verified touched⟩ = true := by decide

example : confirmsEdit ⟨some [⟨"atoms/a.md", .present "other-sha"⟩], .verified touched⟩ =
    false := by decide

example : confirmsEdit ⟨none, .unknown "lost"⟩ = false := by decide
example : triggersIndex .sharedWatcher = true := by decide
example : triggersIndex .toolReply = false := by decide
example : admitsRetiredSurface .offlineProjectModel = false := by decide

end Anechoic.Programmatic
