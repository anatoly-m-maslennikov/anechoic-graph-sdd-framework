import WorkbenchInputs

namespace Anechoic.Programmatic.Endpoint

def savedIdentity : List (String × Shape) :=
  [("saved_query_id", .text), ("saved_at", .text)]

def savedFields (kind : Shape) : List (String × Shape) :=
  savedIdentity ++ [("kind", kind), ("sql", .text)]

def checkFields : List (String × Shape) :=
  [("valid", .literalBool true), ("column_count", .u64), ("columns", .array (.ref "Column")), ("row_count", .u64)]

def pageFields : List (String × Shape) :=
  [("query_id", .ref "ResultID"), ("columns", .array (.ref "Column")), ("row_count", .u64),
   ("source_row_count", .u64), ("column_count", .u64), ("offset", .u64), ("page_size", .u64),
   ("has_more", .boolean)]

def pageOutput (added : List (String × Shape)) (canSave : Bool) : Shape :=
  let base := pageFields ++ added
  let common := [("groups", .array (.ref "GridGroup"))]
  let delivered := [[("rows", Shape.array (.array .json))], [("csv", .text)],
    [("result_file", .ref "ResultFile")]]
  let partialFlag := [("outcome", Shape.literal "partial")]
  let exportFailed := partialFlag ++ [("export_error", Shape.text)]
  let saved := savedIdentity ++ [("kind", Shape.literal "query")]
  let named := common ++ [("name", Shape.text)]
  if canSave then .alternatives (
    delivered.flatMap (fun fields => [
      .record (base ++ fields ++ saved) named,
      .record (base ++ fields ++ partialFlag ++ [("save_error", .text)]) common]) ++
    [.record (base ++ exportFailed ++ saved) named,
     .record (base ++ exportFailed) common])
  else .alternatives (delivered.map (fun fields => .record (base ++ fields) common) ++
    [.record (base ++ exportFailed) common])

def viewResult (success : Bool) : List (String × Shape) :=
  [("status", .literal (if success then "success" else "failed")),
   ("error", if success then .nullValue else .text),
   ("query_id", if success then .ref "ResultID" else .nullValue),
   ("row_count", if success then .u64 else .nullValue),
   ("column_count", if success then .u64 else .nullValue)]

def viewData (sql : Bool) : List (String × Shape) :=
  [("id", .text), ("cursor_position", .u64), ("revision", .u64)] ++
  if sql then [("sql", .text)] else []

def viewOptionals : List (String × Shape) :=
  [("name", .text), ("result", .ref "ViewResult")]

def workspaceFields (sql : Bool) : List (String × Shape) :=
  [workspaceID, ("active_view_id", .text), ("views", .nonemptyArray (.record (viewData sql) viewOptionals))]

def viewRunReply (save : Bool) : Shape :=
  let common := workView ++ [("revision", Shape.u64)]
  let ok := common ++ viewResult true
  let failure := Shape.record (common ++ viewResult false) []
  if save then .alternatives [
    .record (ok ++ savedFields (.literal "query")) [("name", .text)],
    .record (ok ++ [("save_error", .text)]) [], failure]
  else .alternatives [.record ok [], failure]

def workbenchShapes : List (String × Shape) := [
  ("ResultID", .text),
  ("RebuildReceipt", .record [("status", .literal "ready"), ("target", .text),
    ("result_ids", .dictionary (.ref "ResultID"))] []),
  ("Sort", .record [("column", .u64), ("direction", .enum ["asc", "desc"])] []),
  ("Filter", .record [("column", .u64), ("operator", .literal "contains"), ("value", .text)] []),
  ("Grid", .record [] [("sort", .array (.ref "Sort")), ("filters", .array (.ref "Filter")), ("group_by", nullable (.ref "Sort"))]),
  ("GridGroup", .record [("value", .json), ("count", .u64)] []),
  ("Column", .record [("name", .text), ("type", .text), ("has_values", .boolean)] []),
  ("SchemaColumn", .record [("name", .text), ("type", .text)] [("values", strings)]),
  ("SchemaReply", .record [("tables", .dictionary (.array (.ref "SchemaColumn")))] []),
  ("CheckReply", .record checkFields []),
  ("ResultFile", .record [("path", .text), ("format", .enum ["json_matrix", "csv", "toon"]),
    ("row_count", .u64), ("column_count", .u64), ("offset", .u64), ("has_more", .boolean)] []),
  ("PageReply", pageOutput [] false), ("SavedRunPage", pageOutput [] true),
  ("IdentifiedPage", pageOutput workView false),
  ("SavedQuery", .record (savedFields (.enum ["query", "view"])) [("name", .text)]),
  ("SavedView", .record (savedFields (.literal "view")) [("name", .text)]),
  ("SavedList", .record [("items", .array (.record (savedIdentity ++
    [("kind", .enum ["query", "view"]), ("preview", .text)]) [("name", .text)]))] []),
  ("LogRecord", .record [("log_id", .text), ("at", .text), ("sql", .text),
    ("outcome", .enum ["success", "failed"]), ("error", nullable .text),
    ("row_count", nullable .u64), ("column_count", nullable .u64)] []),
  ("Workspace", .record (workspaceFields true ++ [("project_root", .text)]) []),
  ("WorkspaceWithView", .record (workspaceFields true ++ [("project_root", .text), viewID]) []),
  ("WorkspaceList", .record (workspaceFields false) []),
  ("ViewRemoveCleanupError", .record [
    ("code", .enum ["value_error", "workbench_unavailable"]), ("message", .text)] []),
  ("ViewRemoveReply", .alternatives [
    .ref "WorkspaceList",
    .record (workspaceFields false ++ [("outcome", .literal "partial"),
      ("cleanup_error", .ref "ViewRemoveCleanupError")]) []]),
  ("ViewResult", .alternatives [.record (viewResult true) [], .record (viewResult false) []]),
  ("IdentifiedView", .record (workView ++ viewData true) viewOptionals),
  ("IdentifiedCheck", .record (workView ++ checkFields) []),
  ("IdentifiedSavedView", .record (workView ++ savedFields (.literal "view")) [("name", .text)]),
  ("ViewRunReply", viewRunReply false), ("SavedViewRunReply", viewRunReply true)
]

end Anechoic.Programmatic.Endpoint
