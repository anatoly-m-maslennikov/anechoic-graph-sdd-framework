namespace Anechoic.Programmatic.Endpoint

private def stripRebuildMarker (marker : String) (characters : List Char) : List Char :=
  let bytes := marker.toList
  if bytes.isPrefixOf characters then characters.drop bytes.length else characters

/-- These were Result-only selectors. Studio refuses them even if an admitted
    target registry accidentally lists one. `main.` was a compatibility prefix. -/
def retiredResultRebuild (target : String) : Bool :=
  let characters := stripRebuildMarker "main." target.toList
  let fullResultSet := characters == "workbench_results".toList
  let identifier := stripRebuildMarker "query_" (stripRebuildMarker "workbench_results." characters)
  fullResultSet || (identifier.length == 32 && identifier.all "0123456789abcdef".toList.contains)

def retiredPublicTool (name : String) : Bool :=
  ["query_template", "local_release_command", "public_release_command"].contains name

def admitsDataRebuildTarget (target : String) : Bool :=
  let name := stripRebuildMarker "main." target.toList
  !name.isEmpty && name != "all".toList && !name.contains '*' &&
    !retiredResultRebuild target && !retiredPublicTool (String.ofList name)

example : !admitsDataRebuildTarget "workbench_results" &&
    !admitsDataRebuildTarget "main.workbench_results" = true := by decide

example : ["4bd0a502f013496da71f65c0b0fb0487", "query_4bd0a502f013496da71f65c0b0fb0487",
    "workbench_results.4bd0a502f013496da71f65c0b0fb0487",
    "workbench_results.query_4bd0a502f013496da71f65c0b0fb0487",
    "main.workbench_results.query_4bd0a502f013496da71f65c0b0fb0487"].all retiredResultRebuild = true := by decide

example : ["", "all", "main.all", "*", "mrt.*"].all (fun target => !admitsDataRebuildTarget target) =
    true := by decide

example : admitsDataRebuildTarget "mrt.atoms" && admitsDataRebuildTarget "main.atoms" = true := by decide

end Anechoic.Programmatic.Endpoint
