import EntryManifest

namespace Anechoic.Programmatic.Endpoint

def consoleQueryEntries : List EndpointDeclaration := [
  ⟨queryRun, "Run read-only SQL and retain its Result.",
    [.bindExactScope, .readDataSnapshot, .dispatchSql, .manageResult]⟩,
  ⟨queryRunSaved, "Run read-only SQL and save its SQL definition.",
    [.bindExactScope, .readDataSnapshot, .dispatchSql, .manageResult, .saveSql]⟩,
  ⟨queryPage, "Read the requested page of a retained Result.", [.bindExactScope, .readRetainedResult]⟩,
  ⟨queryCheck, "Check SQL without retaining a Result.", [.bindExactScope, .readDataSnapshot, .dispatchSql]⟩,
  ⟨querySchema, "Read the admitted query schema.", [.bindExactScope, .readDataSnapshot]⟩,
  ⟨queryRebuild, "Rebuild admitted data, then refresh affected Results.",
    [.bindExactScope, .rebuildNamedData, .checkReceipts, .manageResult, .writeWorkspace]⟩,
  ⟨workbenchStatus "workbench_status" (some "status"), "Report Project data and ingestion status.",
    [.bindExactScope, .readMetadata]⟩,
  ⟨workbenchStatus "iwe_console_status" none, "Report status to IWE Console.",
    [.bindExactScope, .readMetadata]⟩,
  ⟨atomDocument, "Read the exact admitted Atom document.", [.bindExactScope, .readDataSnapshot]⟩,
  ⟨viewCheck, "Check SQL selected from the View.", [.bindExactScope, .readWorkspace, .dispatchSql]⟩,
  ⟨viewFetch, "Read the requested page of the View's Result.",
    [.bindExactScope, .readWorkspace, .readRetainedResult]⟩,
  ⟨viewRun, "Clear the View and run its SQL.",
    [.bindExactScope, .readWorkspace, .clearPreviousResult, .dispatchSql, .manageResult, .writeWorkspace]⟩,
  ⟨viewRunSaved, "Clear the View, run its SQL, and save the definition.",
    [.bindExactScope, .readWorkspace, .clearPreviousResult, .dispatchSql, .manageResult, .writeWorkspace, .saveSql]⟩]

def consoleWorkspaceEntries : List EndpointDeclaration := [
  ⟨workspaceOpen, "Open the session's Project Workspace.", [.bindExactScope, .readWorkspace, .writeWorkspace]⟩,
  ⟨workspaceList, "List available Workspaces.", [.bindExactScope, .readWorkspace]⟩,
  ⟨workspaceGet, "Read the selected Workspace.", [.bindExactScope, .readWorkspace]⟩,
  ⟨viewCreate, "Create an empty View in the Workspace.", [.bindExactScope, .writeWorkspace]⟩,
  ⟨viewDuplicate, "Copy a View into the Workspace.", [.bindExactScope, .readWorkspace, .writeWorkspace]⟩,
  ⟨viewList, "List the Workspace Views.", [.bindExactScope, .readWorkspace]⟩,
  ⟨viewGet, "Read one Workspace View.", [.bindExactScope, .readWorkspace]⟩,
  ⟨viewUpdate, "Update the expected View revision.", [.bindExactScope, .verifyPreconditions, .writeWorkspace]⟩,
  ⟨viewFocus, "Set the active View.", [.bindExactScope, .writeWorkspace]⟩,
  ⟨viewRename, "Change the View name.", [.bindExactScope, .writeWorkspace]⟩,
  ⟨viewRemove, "Remove the View and settle Result cleanup.",
    [.bindExactScope, .writeWorkspace, .manageResult, .checkReceipts]⟩]

def consoleSavedEntries : List EndpointDeclaration := [
  ⟨viewSaveSql, "Save a supplied SQL definition.", [.bindExactScope, .saveSql]⟩,
  ⟨queryLoad, "Load a named Bookmark or saved View.", [.bindExactScope, .readSavedSql]⟩,
  ⟨querySavedList, "List saved SQL definitions.", [.bindExactScope, .readSavedSql]⟩,
  ⟨viewSaveExisting, "Save the SQL from an existing View.", [.bindExactScope, .readWorkspace, .saveSql]⟩]

def consoleLogEntries : List EndpointDeclaration := [
  ⟨queryLogList, "List retained query attempts.", [.bindExactScope, .readQueryLog]⟩,
  ⟨queryLogGet, "Read the specified query attempt.", [.bindExactScope, .readQueryLog]⟩]

end Anechoic.Programmatic.Endpoint
