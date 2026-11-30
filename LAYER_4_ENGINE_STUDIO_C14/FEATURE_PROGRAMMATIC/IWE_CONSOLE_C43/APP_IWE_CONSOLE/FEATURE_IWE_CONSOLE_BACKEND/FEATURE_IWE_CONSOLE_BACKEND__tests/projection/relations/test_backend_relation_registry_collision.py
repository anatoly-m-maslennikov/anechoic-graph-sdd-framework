"""Case-colliding Relation definitions stay out of the native graph."""

from __future__ import annotations

from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
import os
import unittest


APP_ROOT = Path(__file__).resolve().parents[5]

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.content.content__shared import (  # noqa: E402
    parse_content,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (  # noqa: E402
    QueryStore,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.KERNEL_MIXER_C59__shared import (  # noqa: E402
    materialize,
    relation_registry,
)


def atom(
    reference: str,
    *,
    subjects: str | None = None,
    relations: dict[str, list[str]] | None = None,
) -> dict:
    header = {"relations": relations or {}}
    if subjects is not None:
        header["subjects"] = {"active": subjects}
    name = subjects.rsplit("//", 1)[-1] if subjects is not None else None
    body = (
        (
            '## Claim\n### Formal Claim\n```python\nsubject_path(address="Rela'
            "tion//"
            f"{name}"
            '")\n```\n'
        )
        if name
        else "# Claim\n\nOne claim.\n"
    )
    return {
        "source_path": f"definitions/{reference}.md",
        "status_group": "Current",
        "id": reference,
        "ref": reference,
        "version": 1,
        "status": "Active",
        "current_scope_unit": None,
        "claim_target_scope_unit": None,
        "role": "Requirement",
        "form": "Relation Definition"
        if subjects is not None
        else "Definition",
        "tier": 1,
        "updated_at": None,
        "header_json": header,
        "content_markdown": body,
        "content_properties_json": parse_content(
            body, tolerate_duplicate_siblings=True
        ),
        "relation_edges_json": [],
        "hash": None,
    }


def extension_directory(root: Path) -> Path:
    return Path(
        os.environ.get(
            "ANECHOIC_DUCKPGQ_EXTENSION_DIRECTORY",
            root / ".anechoic_tmp" / "workbench" / "extensions",
        )
    )


class RelationRegistryCollisionTests(unittest.TestCase):
    def setUp(self) -> None:
        self.store = QueryStore(
            extension_directory=extension_directory(APP_ROOT.parents[1])
        )

    def tearDown(self) -> None:
        self.store.close()

    def test_case_collisions_are_warned_omitted_and_do_not_break_duckpgq(
        self,
    ) -> None:
        definitions = [
            atom("CA-R-1", subjects="Subject/Graph/Relation//DEPENDS_ON"),
            atom("CA-R-2", subjects="Subject/Graph/Relation//depends_on"),
            atom("CA-R-3", subjects="Subject/Graph/Relation//CONTAINS"),
        ]
        source = atom(
            "CA-R-4",
            relations={"DEPENDS_ON": ["CA-R-5"], "CONTAINS": ["CA-R-5"]},
        )
        errors = StringIO()
        with redirect_stderr(errors):
            registered, inverse = relation_registry(
                definitions + [source, atom("CA-R-5")]
            )

        self.assertEqual({"CONTAINS"}, registered)
        self.assertEqual({}, inverse)
        self.assertIn("DEPENDS_ON, depends_on", errors.getvalue())
        self.assertIn("definitions/CA-R-1.md", errors.getvalue())
        self.assertIn("definitions/CA-R-2.md", errors.getvalue())
        self.assertEqual(
            {"DEPENDS_ON": ["CA-R-5"], "CONTAINS": ["CA-R-5"]},
            source["header_json"]["relations"],
        )

        with redirect_stderr(StringIO()):
            rows, scopes = materialize(
                definitions + [source, atom("CA-R-5")], []
            )
        self.assertEqual(
            ["CONTAINS"],
            [edge["relation_type"] for edge in rows[3]["relation_edges_json"]],
        )

        self.store.replace(rows, scopes, relation_types=registered)
        result = self.store.run(
            "FROM GRAPH_TABLE (anechoic "
            "MATCH (source:Reference)-[edge:CONTAINS]->(target:Reference) "
            "COLUMNS (source.ref AS source_ref, target.ref AS target_ref))"
        )
        self.assertEqual([["CA-R-4", "CA-R-5"]], result["rows"])

    def test_native_graph_uses_one_canonical_fact_for_legacy_inverse_spelling(
        self,
    ) -> None:
        direct = atom(
            "CA-R-10", subjects="Subject/Graph/Relation//IS_CONTAINED_BY"
        )
        direct["content_markdown"] = (
            '## Claim\n### Formal Claim\n```python\nrelation(source="Relat'
            'ion//IS_CONTAINED_BY", name="HAS_INVERSE", '
            'target="Relation//CONTAINS")\n```\n'
        )
        inverse = atom("CA-R-11", subjects="Subject/Graph/Relation//CONTAINS")
        inverse["content_markdown"] = (
            '## Claim\n### Formal Claim\n```python\nrelation(source="Relat'
            'ion//CONTAINS", name="HAS_INVERSE", '
            'target="Relation//IS_CONTAINED_BY", reverse=True)\n```\n'
        )
        parent = atom("CA-P-1")
        child = atom("CA-P-2", relations={"CONTAINS": ["CA-P-1"]})

        registered, _inverse = relation_registry(
            [direct, inverse, parent, child]
        )
        rows, scopes = materialize([direct, inverse, parent, child], [])
        self.store.replace(rows, scopes, relation_types=registered)
        result = self.store.run(
            "FROM GRAPH_TABLE (anechoic "
            "MATCH (source:Reference)-[edge:IS_CONTAINED_BY]->(target:"
            "Reference) "
            "COLUMNS (source.ref AS source_ref, target.ref AS target_ref, "
            "edge.derived AS derived))"
        )

        self.assertEqual([["CA-P-1", "CA-P-2", False]], result["rows"])


if __name__ == "__main__":
    unittest.main()
