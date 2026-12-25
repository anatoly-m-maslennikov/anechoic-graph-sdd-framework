import StudioShapes

namespace Anechoic.Programmatic.Endpoint

def runOptions : List (String × Shape) :=
  [("cursor_position", nullable .u64), ("preview", nullable .u64)]
def nullRunDefaults : List (String × Default) :=
  [("cursor_position", .nullValue), ("preview", .nullValue)]
def deliveryOptions : List (String × Shape) :=
  [("page_size", .range 1 1000), ("result_delivery", .enum ["inline", "auto", "file"]),
    ("result_format", .enum ["json_matrix", "csv", "toon"])]
def deliveryDefaults : List (String × Default) :=
  [("page_size", .number 100), ("result_delivery", .text "file"), ("result_format", .text "json_matrix")]
def saveSwitch (save : Bool) : Shape := .literalBool save

def runInput (save : Bool) : Input :=
  { required := [("sql", .text)] ++ (if save then [("save", saveSwitch true)] else [])
    optional := runOptions ++ deliveryOptions ++ (if save then [("name", .text)] else [("save", saveSwitch false)])
    defaults := nullRunDefaults ++ (("page_size", .autoPageSize) :: deliveryDefaults.drop 1) ++ (if save then [] else [("save", .boolean false)]) }

def workspaceID : String × Shape := ("workspace_id", .text)
def viewID : String × Shape := ("view_id", .text)
def workView : List (String × Shape) := [workspaceID, viewID]
def viewInput : Input := { required := workView }
def workspaceInput : Input := { required := [workspaceID] }
def viewRunInput (save : Bool) : Input :=
  { required := workView ++ (if save then [("save", saveSwitch true)] else [])
    optional := runOptions ++ (if save then [("name", .text)] else [("save", saveSwitch false)])
    defaults := nullRunDefaults ++ (if save then [] else [("save", .boolean false)]) }
def cursorOnly : List (String × Shape) := [("cursor_position", nullable .u64)]
def cursorDefault : List (String × Default) := [("cursor_position", .nullValue)]
def listLimit : Input :=
  { optional := [("limit", .range 1 1000)], defaults := [("limit", .number 20)] }


def runPageSize (delivery format : String) : Nat :=
  if delivery == "auto" && format != "toon" then 1000 else 100

def pageInput : Input :=
  { required := [("query_id", .ref "ResultID")]
    optional := deliveryOptions ++ [("offset", .u64), ("preview", nullable .u64), ("grid", .ref "Grid")]
    defaults := deliveryDefaults ++ [("offset", .number 0), ("preview", .nullValue)] }

def viewFetchInput : Input :=
  { required := workView
    optional := pageInput.optional
    defaults := pageInput.defaults }

def emptyInput : Input := {}

end Anechoic.Programmatic.Endpoint
