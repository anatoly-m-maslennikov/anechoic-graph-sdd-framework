import WorkbenchReplySemantics

namespace Anechoic.Programmatic.Endpoint

def receiptPayload (fields : List (String × Value)) : Option Value := some (.object fields)

example : matchesWorkbenchReplyRequest queryPage (.object [("query_id", .text "result-1")])
    (receiptPayload [("query_id", .text "result-1")]) := by decide

example : matchesWorkbenchReplyRequest queryPage (.object [("query_id", .text "result-1")])
    (receiptPayload [("query_id", .text "other-result")]) = false := by decide

example : matchesWorkbenchReplyRequest viewCheck (.object [("workspace_id", .text "scope-a"), ("view_id", .text "view")])
    (receiptPayload [("workspace_id", .text "scope-b"), ("view_id", .text "view")]) = false := by decide

example : matchesWorkbenchReplyRequest viewRun (.object [("workspace_id", .text "scope"), ("view_id", .text "view-a")])
    (receiptPayload [("workspace_id", .text "scope"), ("view_id", .text "view-b")]) = false := by decide

example : matchesWorkbenchReplyRequest viewRemove (.object [("workspace_id", .text "scope"), ("view_id", .text "removed")])
    (receiptPayload [("workspace_id", .text "scope"),
      ("views", .array [.object [("id", .text "removed")]])]) = false := by decide

end Anechoic.Programmatic.Endpoint
