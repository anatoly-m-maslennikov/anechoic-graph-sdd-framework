import WorkbenchShapes

namespace Anechoic.Programmatic.Endpoint

def workbenchCallers : List Principal := [.component .apiBackend]

def wb (name operation : String) (path : Option String) (work : Work) (input : Input)
    (output : Shape) (cases : List OutcomeCase) : Contract :=
  contract .workbench name work (.workbench operation path) workbenchCallers input output cases

def queryRun : Contract :=
  wb "query_run" "query_run" (some "run") .queryRun (runInput false) (.ref "PageReply")
    [success [.result, .diagnostics], failure [.sql, .io, .delivery], partialResult [.delivery] [.result], uncertainty]

def queryRunSaved : Contract :=
  wb "query_run_saved" "query_run" (some "run") .queryRun (runInput true) (.ref "SavedRunPage")
    [success [.result, .savedSql, .diagnostics], failure [.sql, .io, .delivery],
     partialResult [.io, .delivery] [.result, .savedSql], uncertainty]

def queryPage : Contract :=
  wb "query_page" "query_page" (some "page") .queryPage pageInput (.ref "PageReply")
    [success, failure [.missing, .delivery], partialResult [.delivery] [.result]]

def queryCheck : Contract :=
  wb "query_check" "query_check" (some "check") .queryCheck
    { required := [("sql", .text)], optional := cursorOnly, defaults := cursorDefault }
    (.ref "CheckReply") [success, failure [.sql, .io]]

def querySchema : Contract :=
  wb "query_schema" "query_schema" (some "schema") .queryCheck {} (.ref "SchemaReply")
    [success, failure [.io]]

/-- A data rebuild requires an admitted named target. Request validation
    refuses aggregate and Result-only selectors. -/
def queryRebuild : Contract :=
  wb "query_rebuild" "query_rebuild" (some "rebuild") .explicitRebuild
    { required := [("target", .text)] } (.ref "RebuildReceipt")
    [success [.result, .workspace], failure [.sql, .validation, .invalidBasis],
     partialResult [.sql, .io] [.result, .workspace], uncertainty]

def viewSaveSql : Contract :=
  wb "view_save_sql" "view_save" (some "view-save") .savedViews
    { required := [("sql", .text)], optional := [("name", nullable .text)],
      defaults := [("name", .nullValue)] }
    (.ref "SavedView") [success [.savedSql], failure [.io], uncertainty]

def queryLoad : Contract :=
  wb "query_load" "query_load" (some "load") .savedViews
    { required := [("reference", .text)] } (.ref "SavedQuery") [success, failure [.missing, .io]]

def querySavedList : Contract :=
  wb "query_saved_list" "query_saved_list" (some "saved-list") .savedViews
    listLimit (.ref "SavedList") [success, failure [.io]]

def queryLogList : Contract :=
  wb "query_log_list" "query_log_list" none .retainedResults listLimit
    (.record [("items", .array (.ref "LogRecord"))] []) [success, failure [.io]]

def queryLogGet : Contract :=
  wb "query_log_get" "query_log_get" none .retainedResults
    { required := [("log_id", .text)] } (.ref "LogRecord") [success, failure [.missing, .io]]

def statusShape : Shape :=
  .alternatives [
    .record [("mode", .literal "live_index")] [],
    .record [("mode", .literal "live_index"), ("health", .record [("state", .literal "ready")] []),
      ("indexed_atom_count", .u64), ("archive_state", .enum ["pending", "complete"]),
      ("ingestion_issue_count", .u64), ("ingestion_issues", .array .json)] [("worker_runs", .json)],
    .record [("mode", .literal "startup_snapshot"), ("health", .record [("state", .literal "pending")] [])]
      [("worker_runs", .json)],
    .record [("mode", .literal "unavailable"), ("health", .record [("state", .literal "unavailable"),
      ("error", .record [("message", .text)] [])] [])] [("worker_runs", .json)]]

def workbenchStatus (operation : String) (path : Option String) : Contract :=
  wb operation operation path .queryCheck
    { optional := [("include_health", .boolean)], defaults := [("include_health", .boolean false)] }
    statusShape [success, failure [.io]]

def isWorkbenchStatus (spec : Contract) : Bool :=
  spec.owner == .workbench && ["workbench_status", "iwe_console_status"].contains spec.name

def atomDocumentShape : Shape :=
  let revision := Shape.record [("ref_id", .text), ("version", .u64), ("status", .text), ("filename", .text)] []
  let relation := Shape.record [("type", .text), ("ref_id", .text),
    ("direction", .enum ["incoming", "outgoing"]), ("derived", .boolean)] []
  let reference := Shape.record [("ref_id", .text), ("filename", .text)] []
  .record [("ref_id", .text), ("exact_ref", .text), ("version", .u64), ("status", .text),
    ("filename", .text), ("body", .text), ("template", nullable .text), ("updated_at", .text),
    ("history", .array revision), ("relations", .array relation), ("contained", .array reference),
    ("archive_pending", .boolean)]
    [("authored_relations", .array (.record [("type", .text), ("ref_id", .text)] [])),
     ("ticket_statuses", strings)]

def atomDocument : Contract :=
  wb "iwe_console_atom_document" "iwe_console_atom_document" none .queryPage
    { required := [("ref_id", .text)] }
    atomDocumentShape [success, failure [.missing, .sourceRead]]

def workbenchQueryEndpoints : List Contract :=
  [queryRun, queryRunSaved, queryPage, queryCheck, querySchema, queryRebuild,
   viewSaveSql, queryLoad, querySavedList, queryLogList, queryLogGet,
   workbenchStatus "workbench_status" (some "status"), workbenchStatus "iwe_console_status" none,
   atomDocument]

end Anechoic.Programmatic.Endpoint
