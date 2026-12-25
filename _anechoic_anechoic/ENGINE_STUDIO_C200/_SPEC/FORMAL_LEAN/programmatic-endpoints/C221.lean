import WorkbenchViewState
import EndpointAdmission
import ReleaseQueryOwnerSolution

namespace Anechoic.Programmatic.Endpoint

structure ConsoleSessionWorkspace where
  session : String
  workspace : WorkbenchWorkspaceState
  deriving DecidableEq, Repr

def endConsoleSession (project session : String) (openWorkspaces : List ConsoleSessionWorkspace) :
    List ConsoleSessionWorkspace :=
  openWorkspaces.filter fun entry => entry.workspace.project != project || entry.session != session

example :
    let ended : ConsoleSessionWorkspace := ⟨"s", workbenchWorkspaceFixture⟩
    let neighbor : ConsoleSessionWorkspace := ⟨"other", workbenchWorkspaceFixture⟩
    let otherProject : ConsoleSessionWorkspace := ⟨"s", { workbenchWorkspaceFixture with project := "other" }⟩
    endConsoleSession "project" "s" [ended, neighbor, otherProject] =
      [neighbor, otherProject] := by decide


end Anechoic.Programmatic.Endpoint
