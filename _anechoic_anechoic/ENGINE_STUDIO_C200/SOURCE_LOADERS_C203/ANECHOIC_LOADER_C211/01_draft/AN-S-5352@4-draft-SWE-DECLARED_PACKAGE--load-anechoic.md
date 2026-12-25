---
atom_family: SPEC
atom_id: AN-S-5352
container:
  component: C211
tier: 2
context:
  template: declared_package
  viewpoint: SWE
state:
  status: draft
  version: 4
  updated_at: '2026-12-23T11:38:30Z'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5352@3
  - AN-S-5352@2
---

## Summary

load_anechoic

## Purpose

Stage parsed ANECHOIC Atoms and record format failures. Preserve authored
header keys and top-level section names and bodies without interpreting them
against a Project Model. Normalize line endings and outer section newlines
without removing Markdown indentation or trailing spaces.

The issued C201 watcher may add one exact Project Declaration file beside the
control directory. It is not a directory root and never grants access to a
sibling or descendant. The complete foreground capture must contain that
admitted file and fail if it is missing, not a regular file, or changes during
capture. Observe the Project root non-recursively and filter root events by
that exact path. A rename out of the slot removes the old carrier; it never
admits the destination. A regular update at the slot is staged in the next
retained generation. C211 does not interpret the Declaration or validate the
parent chain. C217 must not publish a regular projection without a valid root.

For continuous intake, C203 retains the ordered raw watcher batch and
projects the final effect per admitted path before C211 dispatch. A later
reported removal or move out of a path supersedes an earlier update at that
path within the same batch. Preserve both sides of a move when neither side
is superseded. C211 captures only the surviving inputs; it does not infer a
removal from a missing file or retry capture. Foreground enumeration is
unchanged.

Beta Local Release must handle the complete admitted live capture, including
individual carriers whose SQL parameters exceed the normal C202 frame bound.
Do not exclude large or non-fixture Atoms, publish partially retained source,
or lower the read-back requirement to fit a transport limit. Before dispatch,
measure complete encoded request bytes, not merely the carrier file sizes.
A bounded transfer design must preserve the exact ordered captured effects,
all authored bytes after specified normalization, and all ingestion issues.
If auxiliary transfers are needed, bind their exact membership and completion
to one attempt, the C211 writer, and the selected Project/Runtime/instance
and database. Transferred inputs are not a retained generation. Only one
confirmed final transaction may reconcile the predecessor, publish the
staged rows and issues, and mark the generation retained. Refuse an absent,
foreign, incomplete, or changed transfer without advancing retention. Unknown
transfer or final settlement must not be replayed or count as Ready.

Candidate transfer for review: use bounded byte ranges of the exact capture
encoded as ASCII hex, keeping each fully encoded request inside the existing
limit even at UTF-8 boundaries. Store only attempt-local input on the issued
C211 writer, invisible to staging readers. Pin the intended byte length,
ordered range count and full capture hash before the first transfer. The
final transaction guards exact unique range numbers, lengths and hash of
the reconstructed capture before decoding it. It may then run the existing
staging plan and dispose of the private input in that same transaction.
Check the exact receipt of every transfer before dispatching the next one.
The draft does not authorize auxiliary storage until its owner declaration,
scope, admission and failure handling are reviewed.

Before promotion of the transfer design, verify a full capture on this live
Project's real inventory and an oversized single carrier. Also verify refusal
of missing or foreign input without visible partial retention and success
only after one exact owner commit. This draft does not expand C202/C209
transport admission or declare auxiliary table authority.

An uncertain staging write produces no failed marker. If settlement of a
failure-marker write is itself unknown, retain the original error as primary,
report the overall outcome as unknown, and report only confirmed receipts. Do
not retry either write.

## Formal Identity

```lean
import C211

open Anechoic.Programmatic Anechoic.Programmatic.Endpoint
open Anechoic.Programmatic (WatcherAdmission)
open Anechoic.Foreground Anechoic.AnechoicLoad

def endpoint_identity : EndpointIdentity := ⟨.anechoicLoader, "load_anechoic", some .background⟩
def endpoint_id : String := "EP23"
```

## Formal Access

```lean
def access : FormalSpec.Api.Access := Anechoic.AnechoicLoad.access
```

## Formal Contract

```lean
def load_anechoic (binding : FormalSpec.Api.IpcBinding) : FormalSpec.Api.IpcContract access := Anechoic.AnechoicLoad.contract binding
```

## Formal Solution

```lean
@[endpoint]
def load_anechoic (database : ProjectDatabase) (watcher : WatcherAdmission) (ports : LoadPorts)
    (trace : String) (request : LoadRequest) : PipelineReply StagingCommit :=
  if admits_load database watcher request then
    (record_started ports database request trace).and_then fun _ =>
      let staged := (capture_carriers ports request trace).and_then (commit_staging ports database request trace)
      record_confirmed_failure ports database request trace staged
  else .failure (.invalid_input "Expected an ordered ANECHOIC batch for the Project watcher")
```
