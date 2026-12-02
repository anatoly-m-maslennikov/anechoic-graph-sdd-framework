"""Compare the reviewed C88 public witness with fresh implementation Lean."""

import json
import shutil
import subprocess
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from ._c88_compare_lean import _EXPORT_CHECK
from .c88_report import _ROWS, _result_status
from ..diagnostics.diagnostics__shared import _execute

_REL = Path(
    "LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/SPEC_ENGINE_C75/"
    "LAYER_2_FORMAL_SPECIFICATION_C94"
)
C88_SOURCE_PINS = {
    "LAYER_4_SPEC_COMPARISON_C88/top_down__pub.py": (
        "7818340c89f04f8b713513f8c5789bebb164441239bd2d7c6f357a38d3cc7a9c"
    ),
    "LAYER_1_DIAGNOSTICS_C90/diagnostics__pub.py": (
        "4d947f9f58626c36932676eb569c994fd1eb5d2d5881c64af2a6391fb7838867"
    ),
    "LAYER_1_DIAGNOSTICS_C90/_package__shared.py": (
        "0940be82328ebe15ed38853cb06d54b803f5a93de06bd194815292f856b4991a"
    ),
    "LAYER_3_LEAN_TRANSLATOR_C84/lean_values__pub.py": (
        "2c3fb106c68f4feb9885985b513fa914614d69c9aba557d8497468650d969d59"
    ),
    "LAYER_3_LEAN_TRANSLATOR_C84/lean_check__pub.py": (
        "522f6180c62c1da6f4ecaba924f904af173047da2769b7e5f2bd00a1ee94877d"
    ),
    "LAYER_3_LEAN_TRANSLATOR_C84/_package__shared.py": (
        "3918b45176d98536c8cdaf26cb9b8c15df417fcb383c5c590c14e4e9cd25bcb2"
    ),
    "LAYER_4_SPEC_COMPARISON_C88/_package__shared.py": (
        "f19b02509c932bafb53776c3e7da2ab51634bca05d520f2ced56f98bfe893cb1"
    ),
}
_SPEC_BASE = (
    "_anechoic_anechoic/LAYER_4_ENGINE_STUDIO_C14/"
    "FEATURE_PROGRAMMATIC_C15/SPEC_ENGINE_C75/"
    "LAYER_2_FORMAL_SPECIFICATION_C94/"
)
SPEC_PINS = {
    "manifest": {
        "atom_id": "AN-S-4935",
        "version": 3,
        "status": "active",
        "container_component": "C94",
        "path": _SPEC_BASE + "01_TIER_1_ARCHITECTURE/"
        "AN-S-4935-SPEC-COMPONENT_MANIFEST--"
        "declare-spec-comparison.md",
        "sha256": "9a0704638b0706dbf5cc806d52a1a6da"
        "0a2c23683f91de315e1cb08664422eed",
    },
    "solution": {
        "atom_id": "AN-S-5030",
        "version": 2,
        "status": "active",
        "container_component": "C88",
        "path": _SPEC_BASE + "LAYER_4_SPEC_COMPARISON_C88/"
        "AN-S-5030-DES-SOLUTION--compare-formal-spec-obligations.md",
        "sha256": "5a88695a6b6a1813e91bcc2f98410f78"
        "96c8b076f4927890e13c2bd3611d7046",
    },
}
_DECLS = (
    "def manifest : List (String × String) := "
    '[("a", "2"), ("m", "8"), ("z", "1")]\n'
    "def contract : List (String × String) := "
    '[("a", "2"), ("z", "1")]\n'
    'def solution : List (String × String) := [("a", "2"), ("z", "3")]'
)
_CALLS = (
    "compare manifest contract, compare manifest solution, "
    "compare contract solution"
)
_WORKER_SHA = (
    "ecd51442045a764fe51a9bceb74f248d4b86c48b5d6d800cc8fe909e5a3276b6"
)
_TRANSLATOR = Path(__file__).parent.parent / "code_to_lean.py"


def _lean_value(value):
    if value is None:
        return ".unit"
    if isinstance(value, str):
        return "(.str " + json.dumps(value, ensure_ascii=False) + ")"
    if type(value) is int:
        return f"(.int {value})"
    if isinstance(value, dict):
        pairs = ", ".join(
            f"({_lean_value(k)}, {_lean_value(v)})" for k, v in value.items()
        )
        return "(.dict [" + pairs + "])"
    raise ValueError("unsupported source pin value")


def _read_pin(root, relative, digest):
    path = root / relative
    if path.resolve(strict=True) != path or not path.is_file():
        raise ValueError(f"noncanonical source: {relative}")
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"source digest changed: {relative}")
    return path


def _admit(root, request):
    pins = {role: request[role] for role in ("manifest", "solution")}
    if pins != SPEC_PINS or any(
        type(pin.get("version")) is not int for pin in pins.values()
    ):
        raise ValueError("C88 witness requires the exact reviewed Spec pins")
    if request["implementation_sha256"] != C88_SOURCE_PINS:
        raise ValueError("C88 witness requires the exact reviewed source pins")
    for pin in pins.values():
        _read_pin(root, pin["path"], pin["sha256"])
    for relative, digest in C88_SOURCE_PINS.items():
        _read_pin(root, _REL / relative, digest)
    return pins


def _quoted(value):
    return json.dumps(value, ensure_ascii=False)


def _input_defs(sources, worker_path, lean):
    return (
        "\nopen Autoform.Core Autoform.Generated.Implementation\n"
        + "def c88ObservedSources : Val := "
        + _lean_value(sources)
        + "\n"
        + "def c88ObservedDeclarations := "
        + _quoted(_DECLS)
        + "\n"
        + "def c88ObservedCalls := "
        + _quoted(_CALLS)
        + "\n"
        + "def c88WorkerPath := "
        + _quoted(str(worker_path))
        + "\n"
        + "def c88ObservedRunner := "
        + _quoted(lean)
        + "\n"
    )


def _observed_defs(worker, rows):
    values = ", ".join(
        "[" + ", ".join(map(_quoted, row)) + "]" for row in rows
    )
    return (
        "def c88ObservedWorker := "
        + _quoted(worker)
        + "\n"
        + "def c88ObservedRows : List (List String) := ["
        + values
        + "]\n"
    )


def _emit_worker(source, harness, path, lean):
    prefix, separator, _ = harness.partition("\ndef withJoins :")
    if not separator:
        raise ValueError("C88 worker harness is missing")
    path.write_text(
        source
        + prefix
        + """
#eval show IO Unit from do
  match renderWorker with
  | .val (.str text) => IO.FS.writeFile c88WorkerPath text
  | other => throw (IO.userError (reprStr other))
end C88PublicWitness
""",
        encoding="utf-8",
    )
    _execute([lean, str(path)], 120)


def _translate(paths, selected, model):
    hashes = [
        part
        for name in selected
        for part in ("--sha256", C88_SOURCE_PINS[name])
    ]
    _execute(
        [
            sys.executable,
            "-B",
            str(_TRANSLATOR),
            *map(str, paths),
            *hashes,
            "--output",
            str(model),
        ],
        1800,
    )


def _observe(root, pins, authored, lean):
    names = list(C88_SOURCE_PINS)
    selected = names[:3] + [names[-1]]
    paths = [root / _REL / name for name in selected]
    with TemporaryDirectory(prefix="anechoic-c88-lean-") as folder:
        folder = Path(folder)
        model, worker = folder / "Implementation.lean", folder / "Worker.lean"
        _translate(paths, selected, model)
        source = model.read_text(encoding="utf-8")
        sources = {**pins, "contract": pins["manifest"]}
        data = _input_defs(sources, worker, lean)
        artifact = Path(__file__).with_name("c88_public_witness.lean")
        harness = artifact.read_text(encoding="utf-8")
        _emit_worker(source + data, harness, folder / "Render.lean", lean)
        worker_bytes = worker.read_bytes()
        if sha256(worker_bytes).hexdigest() != _WORKER_SHA:
            raise ValueError("generated worker differs from reviewed witness")
        rows = json.loads(_execute([lean, str(worker)], 120))
        if rows != _ROWS:
            raise ValueError("worker output differs from the reviewed witness")
        program = folder / "PublicComparison.lean"
        authored = authored.lstrip().removeprefix("import Lean\n")
        program.write_text(
            source
            + "\n"
            + authored
            + data
            + _observed_defs(worker_bytes.decode(), rows)
            + _EXPORT_CHECK
            + harness,
            encoding="utf-8",
        )
        result = json.loads(_execute([lean, str(program)], 120))
        evidence = {
            "model_sha256": sha256(source.encode()).hexdigest(),
            "worker_sha256": _WORKER_SHA,
            "harness_sha256": sha256(harness.encode()).hexdigest(),
            "lean": lean,
            "lean_sha256": sha256(Path(lean).read_bytes()).hexdigest(),
        }
        return result, evidence


def compare_c88(root, request, formal_verifier, lean):
    """Check one pinned mixed-input public call and report its limits."""
    report = {
        "status": "unresolved",
        "formal": {},
        "public_report": None,
        "implementation": {},
        "unresolved": [
            "Other inputs, serialization, importability, and process "
            "effects are unverified.",
            "The join and worker observations cover one fixed input.",
        ],
    }
    try:
        root = Path(root).resolve(strict=True)
        pins = _admit(root, request)
        report["implementation"] = {
            (_REL / name).as_posix(): digest
            for name, digest in C88_SOURCE_PINS.items()
        }
        _compare_admitted(root, pins, formal_verifier, lean, report)
    except (
        OSError,
        ValueError,
        SyntaxError,
        KeyError,
        TypeError,
        subprocess.TimeoutExpired,
    ) as error:
        report["unresolved"].append(str(error))
    return report


def _compare_admitted(root, pins, formal_verifier, lean, report):
    formal = report["formal"] = formal_verifier(
        root, "C88", **pins, action="compare_obligations", lean=lean
    )
    if formal.get("sources") != pins or formal.get("outcome") != "compared":
        raise ValueError("C88 Specs were not compared against their pins")
    if formal.get("translation", {}).get("status") != "matched":
        raise ValueError("C88 Spec translation is unresolved")
    directions = formal.get("directions", {})
    if not directions or any(
        row.get("status") != "matched" for row in directions.values()
    ):
        raise ValueError("C88 Spec directions are not matched")
    executable = shutil.which(lean)
    if executable is None:
        raise ValueError("Lean executable unavailable")
    selected = str(Path(executable).resolve(strict=True))
    observed, report["witness"] = _observe(
        root, pins, formal["lean"], selected
    )
    report["status"] = _result_status(observed, pins)
    report["public_report"] = observed["report"]
    report["direction_order"] = observed["direction_order"]
    directions = report["public_report"]["directions"]
    report["public_report"]["directions"] = {
        name: directions[name] for name in report["direction_order"]
    }
    report["formal_path"] = observed["formal_path"]
    report["observations"] = observed["observations"]
    report["unresolved"].extend(observed["unresolved"])
    if observed["formal_path"] != "matched":
        report["unresolved"].append("C88 authored path is unresolved.")
