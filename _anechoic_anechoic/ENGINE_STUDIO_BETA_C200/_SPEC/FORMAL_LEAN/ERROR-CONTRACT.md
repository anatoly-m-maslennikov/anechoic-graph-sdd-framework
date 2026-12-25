# Programmatic Beta error contract

Applies to every declared call in the [Entry inventory](ENTRY-INVENTORY.md).
It covers an API invoked through an imported function and an API invoked
through a separate service or process. Use the same error result in both
cases. Endpoint groups apply the rule to each member. The bootstrap Model
Seed applies it to its acquisition and validation.

## Contract

| Observed condition | Error status | Error code | Required evidence |
| --- | --- | --- | --- |
| Invalid request | 400 | invalid_input | The receiver established which request or input constraint failed during validation. No operation effects were authorized. |
| Internal or dependency failure | 500 | internal_error | An opaque trace ID correlates the same failure and invocation at its owning boundary. The owner retains the detailed diagnostic. |

Invalid input includes malformed JSON, invalid types, missing required
fields, and a rejected request constraint such as a retired rebuild
selector. A positively identified error in caller-supplied SQL is an
input error. Validation must establish that cause before effects.

A filesystem access error, an unavailable database, transport loss,
invalid owner output, or an unexpected exception is an internal error.
A known refusal such as denied access, a documented conflict, or a
Project that has proven it is still starting keeps its declared contract.
A dependency that fails to answer supplies no such proof.

Validation concerns the input to the operation. For example, a Loader
can accept a capture and record malformed files in its declared parse
issue table. Failure to read an admitted file or commit the batch is
an execution failure.

Every failed call returns one typed error with status, code and a safe message.
Internal errors also carry trace_id. An imported API returns these same
fields in its typed result. A call across a process or service boundary
serializes the same error fields.

HTTP also uses error.status as the response status. MCP reports a Tool
error and preserves error.status, code and trace_id. A CLI puts the same
fields in its structured error output and uses its normal process exit
status. IWE Console displays the safe message and the trace ID.

## Solution

- Validate the request and its preconditions before authorizing effects.
  Return invalid_input as soon as a specific input violation is established.
- Attribute an operational failure at the Component that observes it.
  Associate the trace ID with its owning Component, operation, invocation,
  and admitted Project scope when known. Keep the failure step and
  exception or dependency details in the existing owner diagnostic path.
- Forward the exact status, code and trace ID. When a dependency supplies no reply,
  record the failure at the boundary that observed the loss. Return the
  opaque ID and a safe message. Keep raw stack traces, SQL values, local
  paths and credentials out of the response.
- Keep any confirmed effects. Preserve an unknown outcome when the call
  may have produced an effect. Each failed invocation returns one error.
  A later invocation needs a separate request.
- Declare both responses wherever HTTP operations are exported. Route
  actual input and dependency failures through that declared path.
  Build calls, imported APIs, Adapters and Runtime calls return the same
  declaration in their typed result.

For example, an invalid View Run request leaves the View untouched.
If clearing the previous Result completes and the DB becomes
unavailable, return internal_error with the trace ID and keep the
confirmed clear. A lost write reply also returns internal_error.
The actual commit outcome remains unknown.

## Verification

[ErrorPolicy.lean](programmatic-beta-endpoints/ErrorPolicy.lean)
defines the classifier, response and owner trace matching.
[ErrorPolicyChecks.lean](programmatic-beta-endpoints/ErrorPolicyChecks.lean)
checks the rules against every Endpoint Contract and Solution. It
checks group membership and the Seed's error handling. It also checks
filesystem failure, wrong trace identity, missing trace, partial effects,
unknown transaction outcome and identical error fields on every binding.

[Current implementation findings](CURRENT-ERROR-REVIEW.md) identifies
the observed mismatches to correct in the first Beta build.
