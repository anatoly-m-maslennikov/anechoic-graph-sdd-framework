import WorkbenchQuery

namespace Anechoic.Programmatic.Endpoint

def view (name : String) (work : Work) (input : Input) (output : Shape)
    (cases : List OutcomeCase) : Contract :=
  wb name name none work input output cases

def writeView : List OutcomeCase := [success [.workspace], failure [.missing, .conflict, .io], uncertainty]

def readView : List OutcomeCase := [success, failure [.missing, .io]]

def workspaceOpen : Contract :=
  view "workspace_open" .workspace { required := [("session_id", .text)] }
    (.ref "Workspace") writeView

def workspaceList : Contract :=
  view "workspace_list" .workspace {} (.record [("items", .array (.record [workspaceID] []))] []) readView

def workspaceGet : Contract :=
  view "workspace_get" .workspace workspaceInput (.ref "Workspace") readView

def viewCreate : Contract :=
  view "view_create" .workspace
    { required := [workspaceID], optional := [("position", .enum ["first", "last"]), ("name", nullable .text)],
      defaults := [("position", .text "last"), ("name", .nullValue)] }
    (.ref "WorkspaceWithView") writeView

def viewDuplicate : Contract := view "view_duplicate" .workspace viewInput (.ref "WorkspaceWithView") writeView

def viewList : Contract := view "view_list" .workspace workspaceInput (.ref "WorkspaceList") readView

def viewGet : Contract := view "view_get" .workspace viewInput (.ref "IdentifiedView") readView

def viewUpdate : Contract :=
  view "view_update" .workspace
    { required := workView ++ [("sql", .text), ("expected_revision", .u64)],
      optional := [("cursor_position", .u64)] } (.ref "IdentifiedView") writeView

def viewFocus : Contract :=
  view "view_focus" .workspace viewInput (.record [workspaceID, ("active_view_id", .text)] []) writeView

def viewRename : Contract :=
  view "view_rename" .workspace { required := workView ++ [("name", .text)] }
    (.ref "IdentifiedView") writeView

def viewRemove : Contract :=
  view "view_remove" .workspace viewInput (.ref "ViewRemoveReply")
    [success [.workspace, .result], failure [.missing, .conflict, .io],
     partialResult [.cleanup] [.workspace], uncertainty]

def viewSaveExisting : Contract :=
  wb "view_save_existing" "view_save" (some "view-save") .savedViews viewInput
    (.ref "IdentifiedSavedView") [success [.savedSql], failure [.missing, .io], uncertainty]

def viewCheck : Contract :=
  view "view_check" .queryCheck
    { required := workView, optional := cursorOnly, defaults := cursorDefault }
    (.ref "IdentifiedCheck") [success, failure [.missing, .sql, .io]]

def viewFetch : Contract :=
  view "view_fetch" .queryPage viewFetchInput (.ref "IdentifiedPage")
    [success, failure [.missing, .delivery], partialResult [.delivery] [.result]]

def viewRun : Contract :=
  view "view_run" .queryRun (viewRunInput false) (.ref "ViewRunReply")
    [success [.workspace, .result, .diagnostics], failure [.missing, .sql, .io],
     partialResult [.sql, .io] [.workspace], uncertainty]

def viewRunSaved : Contract :=
  wb "view_run_saved" "view_run" none .queryRun (viewRunInput true) (.ref "SavedViewRunReply")
    [success [.workspace, .result, .savedSql, .diagnostics], failure [.missing, .sql, .io],
     partialResult [.sql, .io] [.workspace, .result, .diagnostics], uncertainty]

def workbenchWorkspaceEndpoints : List Contract :=
  [workspaceOpen, workspaceList, workspaceGet, viewCreate, viewDuplicate, viewList, viewGet,
   viewUpdate, viewFocus, viewRename, viewRemove, viewSaveExisting, viewCheck, viewFetch,
   viewRun, viewRunSaved]

end Anechoic.Programmatic.Endpoint
