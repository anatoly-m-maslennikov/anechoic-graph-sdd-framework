# Shared host MCP handoff

One external Streamable HTTP MCP service can serve configured Projects through
the retained native Workbench Tool surface.

## Host settings

Start the installed image with `setup.py start <mounted_folder>`. Supply the
absolute directory to mount. For this host the directory is
`/Users/am/Documents/My_Repos`.

The runtime reads the optional
`<mounted_folder>/.anechoic_global_runtime_settings.toml`. When it is absent,
the selected image provides the defaults. A file with only a `[retention]`
section also uses the image's startup defaults. An invalid override fails startup.
For an explicit legacy launch, pass the settings path with `--host-settings`.

```toml
schema_version = 1

[container]
mode = "projects"
http_port = 7777
max_loaded_projects = 2
log_level = "INFO"

[retention]
temporary_hours = 48
release_logs_days = 30
```

`mode = "project"` serves the mounted repository. The `projects` mode serves
repositories under the mounted folder. See the
[Runtime Setup example](../../../../../LAYER_5_USER_SETUP_C65/runtime.example.toml) and
[install guide](../../../../../INSTALL.md) for Project creation defaults. The
`max_loaded_projects` value bounds warm in-memory contexts; it does not limit
which Projects under the configured root may be addressed.

Shared startup reads `container.log_level` and passes it to Studio processes.
Use `DEBUG`, `INFO`, `WARNING`, or `ERROR`. An omitted level uses `INFO`. For a
direct or development start, set `ANECHOIC_LOG_LEVEL` in the launch environment.
The level takes effect when a new runtime process starts. If a direct launcher
reuses a running container, that runtime continues with its original level.

The folder-only startup binds the mounted root at the same absolute path,
read/write. The explicit settings launch also binds its selected settings file
read-only. Project selection and Project storage are scoped in the runtime.

Local Release keeps disposable staging under `.anechoic_tmp/release/staging/`
and gate logs under `.anechoic_tmp/logs/local_release/`. Test reports and runs
use `.anechoic_tmp/tests/reports/` and `.anechoic_tmp/tests/runs/`.
Retained build and container logs use `.anechoic_runtime/logs/local_release/`.
The two TTLs apply independently. Open-release evidence is protected. Retained
transcripts and their metadata expire together after the newest file in the run
passes the archive TTL.

The named volume `anechoic-framework-db` mounts at `/var/lib/anechoic` inside
the container. The runtime rebuilds its database when the delivered Active
Meta-Ontology or Meta-Methodology Atoms change. Workbench SQL can read those
Atoms through `framework.atoms`. Project Atoms and Journal data remain scoped
to the Project.

## Dry-run and explicit start

Set `container.image` or supply `--image` to select an image explicitly. For a
folder-only launch, the launcher resolves a tag to an immutable image ID.
It inspects the selected image when it needs the default HTTP port. The
default action prints the validated Compose command and explicit
`ANECHOIC_*` settings without starting a container. From the repository root,
using the selected Python 3.14 environment:

```sh
UV_PROJECT_ENVIRONMENT="$PWD/LAYER_4_ENGINE_STUDIO_C14/.venv-dev" PYTHONPATH="$PWD/LAYER_4_ENGINE_STUDIO_C14" uv run --no-compile-bytecode --project "$PWD/LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine" --locked --no-sync --python 3.14 --managed-python --no-env-file \
  --group dev python -B \
  LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/MCP_PATCHBAY_C21/FEATURE_MCP/docker/shared_mcp_launcher.py \
  --mounted-folder "/absolute/path/to/repositories"
```

Append `--apply` only as an explicit operator start after the immutable image
includes the intended source changes and the release gate has passed. Readiness
is reported only after Docker readback verifies the image, mounts, loopback
publication, and `/anechoic/health`; a Docker error or unverified readiness is not a
started/ready claim. No `--apply` invocation is implied by this document.

The shared listener publishes one loopback host port configured by
`container.http_port` to container port `8092`, with MCP at `/anechoic/mcp` and health
at `/anechoic/health`. Use a separate port from the existing production listener
until a coordinated replacement is authorized. Tests use non-production ports
and fakes.

The launcher does not claim a build, deployment, scheduling, stop or cleanup
operation beyond the explicit command requested by its Operator.
