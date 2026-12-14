# Current HTTP error review

Source commit 7c2939f2b38b6a21eecd65332f5558cbd7c01361. Static inspection of the existing Backend and gateway.

## Findings

1. The Backend groups invalid Tool input and generic ValueError as HTTP 400.
   It uses tool_input_invalid or value_error. Other operational failures may
   return 200. Generic exceptions and reply rendering failures return 500
   with code internal and no public trace ID. Blob 32eefa0c7fd4622de523e81d2c36a266bde129e0.
   LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/workbench_queries/execution/backend_tool_api.py, lines 51–58, 95–112 and 285–303.
2. The Workbench gateway maps most failures to 400, including unexpected
   operation failures. A Project receipt mismatch returns 502. Some
   branches return plain error text. Frontend filesystem and decode
   failures share the same 503 response as missing build output.
   Blob 1eb5f7af3e38bfe1d495163dc729622721acb567.
   LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/gateway/workbench_web.py, lines 76–93, 170–173, 187–201 and 254–259.

## Programmatic Beta repair

Keep input classification at validation. Normalize an observed owner
failure at the Backend and preserve its settlement and trace through
the gateway. Distinguish confirmed unavailable configuration from
an operational failure in reading a required file. Reuse the existing
owner diagnostic sink. Record the open routed checks with the public
forwarding work in AN-T-4311, and the DB settlement checks in AN-T-4313.

Qualification needs a malformed request, an inaccessible file and an
unavailable DB on the admitted paths. Check the same status and code
through direct imported API calls and through service calls. For each
internal error correlate the trace ID to the observing owner's diagnostic
and verify any confirmed or unknown effects. The HTTP observations above
establish no verdict for the other call paths.
