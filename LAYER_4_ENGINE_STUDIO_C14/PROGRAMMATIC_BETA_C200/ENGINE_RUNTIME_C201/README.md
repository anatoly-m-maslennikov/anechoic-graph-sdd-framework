# C201 bounded live staging owner

`live_project_owner.LiveProjectOwner` adds an internal, single-use owning
startup to the pre-issued staging owner below. A trusted
`LiveProjectAdmission` fixes one canonical Project, DB file, private socket,
C202 binary/grant file/runtime health token, C209 bearer and exact issued
contexts. Its `catalog(adapter_for, mode)` fixture port installs/checks C211
DDL using real C209 against that same C202 database. It cannot publish Ready,
issue production grants, or start C217, Canon, Backend, or MCP. This private
single-use rule does **not** change public C201 repeated Start semantics.

`start("fresh", attempt, generation)` probes authenticated C201 health and
exact server instance, provisions once (occupied DB refuses), opens its own RW
writer, prepares the catalog and starts the watcher/staging. `start("reopen",
...)` opens the existing database first (missing DB refuses), checks the
catalog, and stages a new foreground attempt without erasing prior history.
Neither mode falls back to the other. `poll` checks child liveness before
staging. A failed/unknown stage retains the staging cursor for inspection;
unknown create never automatically reopens. `stop` definitely closes/joins
the watcher before terminating/reaping the owned server; failure to close
retains server ownership and does not report completion. A new owner after a
clean stop may explicitly reopen; unknown restart remains unreconciled.

The executable native startup controls are `tests.live_project_process` with
one argument `$C202_BINARY`; run from the disposable archive with the same
Python and dynamic loader settings used below. It checks fresh, occupied
fresh refusal, missing reopen refusal, compatible reopen with retained DB
history, pre-dispatch health/exit failure, and definite watcher/child stop.

`ProjectStagingRuntime` takes a `ProjectStagingBinding`: canonical Project
and control roots, the admitted scope, an issued C209 RW handle, and separate
C211 statement and batch grants. It assumes an already prepared native C202
server and installed C211 catalog. It does not provision a DB, issue grants,
implement EP11 startup, call C217, or report Project readiness.

The owner starts one C30 watcher before C203 inventories the foreground
batch. C211 independently checks that inventory and stages it. `poll` submits
one admitted event batch against the last correlated generation. It advances
that generation only on the matching start and stage receipts. Failures
freeze dispatch and preserve the submitted request and observed events in
memory. An unknown commit is not retried, even if DB readback shows the write.
`stop` closes and joins the watcher before releasing local watcher ownership;
it retains unresolved staging evidence. There is no durable cursor or
restart reconciliation yet.

## Native process check

Use an isolated Git archive with the candidate files overlaid, the Engine
Python environment, and a `c202-native-open` C202 binary with the pinned
DuckDB library on the dynamic loader path. From the archive root:

```sh
PYTHONPATH="$PWD:$PWD/LAYER_4_ENGINE_STUDIO_C14" "$ENGINE_PYTHON" -B -m \
  LAYER_4_ENGINE_STUDIO_C14.PROGRAMMATIC_BETA_C200.ENGINE_RUNTIME_C201.tests.runtime_staging_process \
  "$C202_BINARY"
```

The test provisions disposable DBs and private sockets. It verifies real
foreground staging, edit and rename history, watcher shutdown, foreign
capability refusal, a known DB refusal without cursor advance, and a real
commit whose reply is dropped without redispatch or cursor advance. The test
fixture issues grants; the Runtime owner only consumes them.
