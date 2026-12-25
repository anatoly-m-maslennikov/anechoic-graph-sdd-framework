"""Send native C211 retained carriers to the paired C213 bootstrap validator."""

import argparse
import json
import os
import subprocess
from pathlib import Path

from decision_validation_checkpoint import capture
from pydantic import ConfigDict, InstanceOf
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.PROCESSORS_C204.PROJECT_MODEL_C213.lean_engine.model_build_receipt import (
    require_model_build,
)

INERT = "this is deliberately not valid Lean"


def model_document(with_fence):
    body = (
        "## Summary\n\nA Model declaration\n\n## Meaning\n\nFixture meaning\n"
    )
    return body + (
        f"\n## Formal Declaration\n\n```lean\n{INERT}\n```\n"
        if with_fence
        else ""
    )


def populate(atoms):
    decision = "## Summary\n\nA Decision\n\n## Decision\n\nUse the resolver\n\n## Details\n\nFixture details\n"
    cases = (
        ("decision", "decision", "SPEC", 1, "C1", decision),
        (
            "declaration",
            "model_declaration",
            "ONT/CONT",
            1,
            "C1",
            model_document(True),
        ),
        (
            "missing_section",
            "model_declaration",
            "ONT/CONT",
            1,
            "C1",
            model_document(False),
        ),
        (
            "revision_zero",
            "model_declaration",
            "ONT/CONT",
            0,
            "C1",
            model_document(True),
        ),
        (
            "foreign",
            "model_declaration",
            "ONT/CONT",
            1,
            "C999",
            model_document(True),
        ),
        (
            "extra_heading",
            "decision",
            "SPEC",
            1,
            "C1",
            decision + "\n## Extra\n\nUndeclared text\n",
        ),
    )
    for index, (
        name,
        template,
        viewpoint,
        version,
        component,
        body,
    ) in enumerate(cases):
        header = {
            "atom_family": "SPEC",
            "atom_id": f"AN-S-{100 + index}",
            "tier": 1,
            "state": {"status": "active", "version": version},
            "container": {"component": component},
            "context": {"template": template, "viewpoint": viewpoint},
        }
        (atoms / f"{name}.md").write_text(
            f"---\n{json.dumps(header)}\n---\n\n{body}"
        )


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class Toolchain:
    lean: InstanceOf[Path]
    model: InstanceOf[Path]
    package: InstanceOf[Path]
    report: InstanceOf[Path]

    @property
    def environment(self):
        return {
            **os.environ,
            "LEAN_PATH": os.pathsep.join(
                map(str, (self.report, self.package))
            ),
        }


def build(tool):
    version = subprocess.check_output(
        [tool.lean, "--version"], text=True
    ).strip()
    basis = require_model_build(tool.model, tool.package, version)
    (tool.report / "verified-image-artifacts.json").write_text(
        json.dumps(basis, indent=2)
    )
    root = Path(__file__).resolve().parents[1]
    subprocess.run(
        [
            tool.lean,
            "-DwarningAsError=true",
            "-o",
            tool.report / "BootstrapCarrierValidation.olean",
            "BootstrapCarrierValidation.lean",
        ],
        cwd=root,
        env=tool.environment,
        check=True,
    )
    return root / "ValidateBootstrapBatch.lean"


def invoke(tool, driver, name, rows):
    source = tool.report / (name + "-source.json")
    output = tool.report / (name + "-reply.json")
    source.write_text(json.dumps(rows))
    result = subprocess.run(
        [
            tool.lean,
            "-DwarningAsError=true",
            "--run",
            driver,
            source,
            output,
            "C1",
        ],
        cwd=tool.report,
        env=tool.environment,
        text=True,
        capture_output=True,
    )
    (tool.report / (name + ".log")).write_text(result.stdout + result.stderr)
    return result, json.loads(output.read_text()) if output.is_file() else None


def test_batch(binary, tool):
    driver = build(tool)
    rows = capture(binary, populate)
    run, verdicts = invoke(tool, driver, "validated", rows)
    assert run.returncode == 0, run.stdout + run.stderr
    assert verdicts is not None, "Missing validation reply"
    assert [item["source"] for item in verdicts] == rows
    mapped = {Path(item["source"]["filename"]).stem: item for item in verdicts}
    assert (
        mapped["decision"]["issue"] is None
        and mapped["decision"]["component_id"] == "C1"
    ), mapped
    assert (
        mapped["declaration"]["issue"] is None
        and mapped["declaration"]["component_id"] == "C1"
    ), mapped
    assert (
        INERT
        in json.loads(mapped["declaration"]["source"]["content"])[
            "Formal Declaration"
        ]
    )
    assert (
        mapped["missing_section"]["issue"]
        == "Formal Declaration: Missing section"
    ), mapped
    assert mapped["revision_zero"]["issue"].startswith(
        "Header.Revision.version:"
    ), mapped
    assert mapped["foreign"]["issue"].endswith("unresolved target C999"), (
        mapped
    )
    assert mapped["extra_heading"]["issue"] == "Extra: Undeclared section", (
        mapped
    )
    header = json.loads(rows[0]["header"])
    header["relations"] = {"IS_CHILD_OF": "AN-S-200"}
    rejected, partial = invoke(
        tool,
        driver,
        "unsupported",
        [{**rows[0], "header": json.dumps(header)}, *rows[1:]],
    )
    assert rejected.returncode != 0 and partial is None, rejected
    assert (
        "Unsupported bootstrap header field or Relation"
        in rejected.stdout + rejected.stderr
    )
    print(
        "PASS paired C213 validation of six C211 carriers; unsupported Relation rejected whole batch"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary", "lean", "model", "package", "report"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if (Path(__file__).resolve().parents[4] / ".git").exists():
        parser.error("Run only in an isolated Git archive")
    report = args.report.resolve()
    report.mkdir()
    tool = Toolchain(
        args.lean.resolve(strict=True),
        args.model.resolve(strict=True),
        args.package.resolve(strict=True),
        report,
    )
    test_batch(args.binary.resolve(strict=True), tool)


if __name__ == "__main__":
    main()
