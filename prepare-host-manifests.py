"""Prepare the C62 and C66 ownership rehearsal from exact carrier preimages."""

from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
import re

from yaml import safe_load

root = Path.cwd()
control = root / "_anechoic_anechoic"
scope = control / "LAYER_4_ENGINE_STUDIO_C14" / "FEATURE_PROGRAMMATIC_C15"
old_owner = scope / "KERNEL_MIXER_C59"
backend = scope / "IWE_CONSOLE_C43" / "FEATURE_IWE_CONSOLE_BACKEND_C45"
code = "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND"
old_code = "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_C59"
manifest_runtime = "MANIFEST_RUNTIME_C62"
orchestrator = "ORCHESTRATOR_C66"
runtime_test = f"{code}/{manifest_runtime}/{manifest_runtime}__tests"
now = datetime.now(UTC).isoformat()


def exact(text, previous, replacement):
    assert text.count(previous) == 1, (text.count(previous), previous)
    return text.replace(previous, replacement)


def split(text):
    start, header, body = text.split("---\n", 2)
    assert start == ""
    return header, body


def status(header, value):
    return re.sub(
        r"(?m)^  status: [^\n]+$", f"  status: {value}", header, count=1
    )


def active(identity):
    [path] = [
        path for path in scope.rglob(f"AN-S-{identity}-*.md")
        if safe_load(split(path.read_text())[0])["state"]["status"] == "active"
    ]
    return path


def facts(value):
    return sha256(value.encode()).hexdigest()


def archive(path, raw, version):
    header, body = split(raw)
    archived = path.parent
    if re.match(r"^(_[A-Z]|\d\d_TIER_)", archived.name):
        archived = archived.parent
    identity, tail = path.name.split("-", 3)[:3], path.name.split("-", 3)[3]
    destination = archived / "09_archived" / ("-".join(identity) + f"@{version}-" + tail)
    assert not destination.exists(), destination
    destination.parent.mkdir(exist_ok=True)
    destination.write_text("---\n" + status(header, "archived") + "---\n" + body)
    return destination


def revision(identity, target, change, *, header_change=lambda header: header):
    path = active(identity)
    original = path.read_text()
    header, body = split(original)
    metadata = safe_load(header)
    previous = metadata["state"]["version"]
    used = [
        int(match[1]) for candidate in scope.rglob(f"AN-S-{identity}@*.md")
        if (match := re.match(rf"AN-S-{identity}@(\d+)", candidate.name))
    ]
    version = max([previous, *used]) + 1
    updated = header_change(header)
    inserted = f"  - AN-S-{identity}@{previous}\n"
    if "  IS_REPLACEMENT_FOR:\n" in updated:
        updated = exact(updated, "  IS_REPLACEMENT_FOR:\n", "  IS_REPLACEMENT_FOR:\n" + inserted)
    elif "\nrelations:\n" in updated:
        updated = exact(updated, "\nstate:\n", "\n  IS_REPLACEMENT_FOR:\n" + inserted + "state:\n")
    else:
        updated = exact(updated, "\nstate:\n", "\nrelations:\n  IS_REPLACEMENT_FOR:\n" + inserted + "state:\n")
    updated = exact(updated, f"  version: {previous}\n", f"  version: {version}\n")
    updated = re.sub(r"(?m)^  updated_at: [^\n]+$", f"  updated_at: '{now}'", updated, count=1)
    result = "---\n" + updated + "---\n" + change(body)
    prior = archive(path, original, previous)
    destination = target(path)
    destination.parent.mkdir(exist_ok=True, parents=True)
    if destination != path:
        assert not destination.exists(), destination
        path.unlink()
    destination.write_text(result)
    print(f"AN-S-{identity}@{previous} → AN-S-{identity}@{version}")
    print("  current", destination.relative_to(root), facts(result))
    print("  archive", prior.relative_to(root))
    return version


for folder in (manifest_runtime, orchestrator):
    destination = backend / folder
    assert not destination.exists(), destination
    (old_owner / folder).rename(destination)


def c62(body):
    body = exact(body, "'private': ['C59']", f"'private': ['{code}/workbench_queries/execution']")
    body = exact(body, f"{old_code}/{manifest_runtime}/{manifest_runtime}__tests", runtime_test)
    body = exact(body, "                      'model_host_CS2__shared.open_model_binding',\n", "")
    for name in ("ARCHIVE_DIRECTORY", "DRAFT_DIRECTORY", "READY_DIRECTORY"):
        body = exact(body, f"ADAPTERS_C30__shared.{name}", f"carriers.header.header__shared.{name}")
    body = exact(body, "ADAPTERS_C30__shared.owned_temporary_root", "settings.project.project__shared.owned_temporary_root")
    body = exact(body, "kernel_runtime.watch.watch__shared.SourceWatcher", "sources.watch.watch__shared.SourceWatcher")
    body = exact(
        body, "'io': {'client': [{'component': 'C66', 'interface': 'compiler_worker'}]}",
        """'io': {'client': [{'component': 'C66', 'interface': 'compiler_worker'},
                   {'component': 'C50', 'interface': 'image_model_compile'},
                   {'component': 'C53', 'interface': 'model_runtime_binding'}]}""",
    )
    body = exact(
        body, "'state': {'reads': ['pinned Project Manifest and compiler output'],\n           'writes': ['admitted Model and Structure generation']}",
        """'state': {'channels': {'PROJECT_MOUNT': 'rw'},
           'reads': ['admitted Project declarations and compiler output'],
           'writes': ['Project .anechoic_tmp/manifest_runtime generation and Structure snapshot']}""",
    )
    return exact(
        body,
        "For a selected native Project, host the admitted Model and validated\nStructure in the Kernel process. Provide the compiled Model directory,",
        "For an admitted Project, host its Model and validated Structure in the\nBackend Runtime. Give C45 the compiled Model directory,",
    )


def c66(body):
    body = exact(
        body,
        "'exports': {'ORCHESTRATOR_C66__shared.Orchestrator': None}",
        """'exports': {'ORCHESTRATOR_C66__shared.Orchestrator': {'private': ['C45', 'C62']}}""",
    )
    body = exact(
        body,
        """'worker_runs': {'transport': 'http',
                                   'socket': 'private Kernel Unix socket',
                                   'path': 'GET /jobs/worker-runs',
                                   'query': {'instance_id': '<instance-id>'}}""",
        """'worker_runs': {'transport': 'in_process',
                                   'entry': 'ORCHESTRATOR_C66__shared.Orchestrator.worker_runs'}}""",
    )
    body = exact(body, "'component': 'C50', 'interface': 'manifest_compile'", "'component': 'C75', 'interface': 'compile_project'")
    return exact(
        body,
        "through the declared Worker Run interface. Each record identifies the\nrun, its kind, the process if it started, and its status.",
        "to C45 through the Worker Run interface. C45 serves the Project-bound\nstatus route. Each record identifies the run, kind, process if started,\nand Status.",
    )


def under_backend(path):
    return backend / path.parent.name / path.name


def backend_parent(header):
    return exact(header, "  component: C59\n", "  component: C45\n")


rev62 = revision(3088, under_backend, c62, header_change=backend_parent)
rev66 = revision(3315, under_backend, c66, header_change=backend_parent)


def cs2(body):
    body = exact(body, "model_runtime_client__shared.open_model_binding", "runtime_contracts.runtime_contracts__shared.open_model_binding")
    body = exact(body, '                            "C59",\n', "")
    return body.replace(f"{old_code}/{manifest_runtime}", f"{code}/{manifest_runtime}")


def cs3(body):
    body = exact(body, "ADAPTERS_C30__shared.read_structure", "structure.structure__shared.read_structure")
    body = exact(body, f"{old_code}/{manifest_runtime}", f"{code}/{manifest_runtime}")
    return exact(body, "Publish the Structure snapshot inside the Kernel process.", "Publish the validated Structure snapshot from the Backend Runtime.")


rev2 = revision(3090, lambda path: path, cs2)
rev3 = revision(3091, lambda path: path, cs3)


def solution(identity, previous_claim, new_manifest, host):
    target = backend / host
    def solution_header(header):
        header = exact(header, "tier: 1\n", "tier: 0\n")
        header = exact(header, "  template: DECISION\n", "  template: solution\n")
        return exact(header, f"  IS_SOLUTION_FOR:\n  - {previous_claim}\n", f"  ANSWERS:\n  - {new_manifest}\n")
    action = (
        "Manifest Runtime requests a build, opens the admitted Model, publishes its"
        if host == manifest_runtime
        else "Start and track one compiler run."
    )
    note = (
        "In the Backend Runtime, Manifest Runtime requests a build, opens the\nadmitted Model, and publishes its"
        if host == manifest_runtime
        else "In the Backend Runtime, start and track one compiler run."
    )
    return revision(
        identity,
        lambda path: target / path.name.replace("-DECISION--", "-SOLUTION--"),
        lambda body: exact(body, action, note),
        header_change=solution_header,
    )


sol62 = solution(3379, "AN-S-3186@4", f"AN-S-3088@{rev62}", manifest_runtime)
sol66 = solution(3383, "AN-S-3316@2", f"AN-S-3315@{rev66}", orchestrator)


def pin(relative, old, new):
    path = root / code / relative
    path.write_text(exact(path.read_text(), old, new))


pin(f"{manifest_runtime}/{manifest_runtime}__spec_bind.yaml", "AN-S-3186@3", f"AN-S-3379@{sol62}")
pin(f"{orchestrator}/{orchestrator}__spec_bind.yaml", "AN-S-3316@1", f"AN-S-3383@{sol66}")
pin(f"{manifest_runtime}/model_host_CS2/model_host_CS2__spec_bind.yaml", "AN-S-3090@11", f"AN-S-3090@{rev2}")
pin(f"{manifest_runtime}/structure_host_CS3/structure_host_CS3__spec_bind.yaml", "AN-S-3091@9", f"AN-S-3091@{rev3}")
