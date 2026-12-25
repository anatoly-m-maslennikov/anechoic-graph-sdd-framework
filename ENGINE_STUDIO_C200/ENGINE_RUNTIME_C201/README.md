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
  ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.runtime_staging_process \
  "$C202_BINARY"
```

The test provisions disposable DBs and private sockets. It verifies real
foreground staging, edit and rename history, watcher shutdown, foreign
capability refusal, a known DB refusal without cursor advance, and a real
commit whose reply is dropped without redispatch or cursor advance. The test
fixture issues grants; the Runtime owner only consumes them.

## Local OrbStack Studio candidate

The `studio_db_kernel` stage builds the pinned native crate at
[`DB_SERVER_C202/DB_KERNEL_C115`](../DB_SERVER_C202/DB_KERNEL_C115/README.md).
The packaged stage copies the linked kernel and DuckDB library, not the crate
source, verification files, or tests.

This path is independent of the Current image and release defaults. It admits
fresh Project databases only. It starts the native C202 child, watcher,
foreground C211/C217 publication, private C206 and C207 Streamable HTTP. It
does not start background Canon rebuilds or expose Current routes. A bundle
with the complete C214 schema exposes the two lifecycle tools after C214
publishes Structure and C218 opens its reader. The same startup binds
`query_run` to the Project's RO connection for one DuckDB `SELECT`, including
CTEs. A readiness-only bundle does not expose tools. Use an explicit TOML
file containing `enabled_projects = ["/project"]` and
mount a Project with its root Project Declaration and declared control folder.

The `studio_canon` named context must be produced with the pinned **Linux** Lean
release. A macOS Model receipt does not attest a Linux compiler. To prepare
it in a disposable directory, mount a hash-recorded repository source snapshot
and the verified Linux Lean sysroot as read-only inputs. For example, with
`JOB` an absolute working directory containing `src`, and `LINUX_LEAN` the
verified extracted toolchain directory:

```sh
BASE='python:3.14.7-slim@sha256:51dafde81dbdb6ebde285137a295cf18a47ca95234fe388a343719cb97305b3d'
docker --context orbstack run --rm --platform linux/arm64 --network none \
  -v "$JOB/src:/src:ro" -v "$LINUX_LEAN:/lean:ro" -v "$JOB:/out" "$BASE" \
  python3 -B "/src/ENGINE_STUDIO_C200/ENGINE_RUNTIME_C201/prepare_container_canon.py" \
  /src /lean /out/canon /out/compiler-work
sh ENGINE_STUDIO_C200/ENGINE_RUNTIME_C201/build_studio_candidate.sh \
  "$HOST_PACKAGE" "$JOB/canon" anechoic-studio:local "$CANDIDATE_EVIDENCE"
```

Start a **new** container for each disposable run. Publish the host port only
on loopback. C207 binds the container interface so that port forwarding works;
C206 does not publish a port. `PROJECT` and `SETTINGS` must be absolute host
paths, readable by the container. The mode-0600 session file is ephemeral and
contains the Project credential; do not copy it to logs or share its contents.

```sh
docker --context orbstack run -d --name anechoic-studio-local \
  -p 127.0.0.1:8000:8000 \
  --mount "type=bind,source=$PROJECT,target=/project,readonly" \
  --mount "type=bind,source=$SETTINGS,target=/etc/anechoic/settings.toml,readonly" \
  anechoic-studio:local --settings /etc/anechoic/settings.toml --listen 0.0.0.0
# After the start_shared_services completion record:
uv run --project LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine \
  --locked --no-compile-bytecode --no-default-groups --group runtime \
  python -B ENGINE_STUDIO_C200/ENGINE_RUNTIME_C201/ENGINE_RUNTIME_C201__tests/orbstack_mcp_smoke.py \
  anechoic-studio-local http://127.0.0.1:8000
docker --context orbstack stop --time 20 anechoic-studio-local
docker --context orbstack inspect anechoic-studio-local --format '{{.State.ExitCode}}'
```

The Linux ARM64 smoke run passed on image ID
`sha256:0249c0da58234b29e35d454ead4ef20037dfc08b1b6770798af8048f79debf67`.
It verified retained staging and projection receipts, the MCP handshake and
Project readiness, and container exit `0` after `docker stop`. The run used
`ENGINE_RUNTIME_C201__tests/run_orbstack_smoke.sh` on host port `18870`; `anechoic-studio:local`
is the local tag. For an exact-image repeat, pass the verified image ID rather
than the mutable tag. Evidence: `.anechoic_tmp/beta-orbstack/acceptance.md`.

### Packaged MCP tool gate

For a candidate expected to provide tools, run the separate functional gate:

```sh
sh "ENGINE_STUDIO_C200/ENGINE_RUNTIME_C201/ENGINE_RUNTIME_C201__tests/run_orbstack_smoke.sh" \
  "$IMAGE_ID" "$NEW_EVIDENCE_DIRECTORY" 18870 --require-tools
```

This requires the exact three-tool catalog, an inline query on the selected
Model basis, real create/status/revision/copy file and publication effects,
and absence of those Atom IDs from the peer. The runner records the candidate
image ID and the disposable container's exit and removal. Readiness and MCP
ping alone do not pass. The historical readiness-only image failed at
`tools/list` (`.anechoic_tmp/beta-orbstack/tool-contract.uT4f1H/`). No new
image has passed this gate; use `build_studio_candidate.sh` and the Local Release
acceptance gates for release candidates, not the developer build example above.
