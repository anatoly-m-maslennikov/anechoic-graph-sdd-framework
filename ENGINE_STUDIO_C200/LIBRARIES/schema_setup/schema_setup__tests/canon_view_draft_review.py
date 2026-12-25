"""Review C213/C214 Draft SQL against the exported Model and a Structure fixture."""

import argparse
import json
from hashlib import sha256
from pathlib import Path

import duckdb

from ..declarations import IDENTITY, owner_catalog, reflect_views
from ..schema_setup__shared import Declaration

DRAFTS = {
    "C213": ("AN-S-5919", "AN-S-5920", "AN-S-5921"),
    "C214": ("AN-S-5922", "AN-S-5923"),
}
PINS = {
    "AN-S-5919": "8c9122df6558e96b27876c6b9ee22db7f600a02f08d44bd21910a3e5573aa0e5",
    "AN-S-5920": "f9b1e0ce7c1e27af43282769bffced7433b10d07e6fd8b089fd1fc62ee19c99b",
    "AN-S-5921": "80b90b2d8fb60b879234cb23914a33c239753dde3a36b4cf5b4b9fad6c259ac9",
    "AN-S-5922": "b3014ce49884a981a8a753bab55161db69ab8572f3dd8ae9d73e9319296f839d",
    "AN-S-5923": "8acc52ce31af0d4568d14d8e5e1fea9d665d4ae24bae5e6c5b4469812362d707",
}


def draft_catalog(atoms, owner):
    rows = []
    for atom in DRAFTS[owner]:
        (path,) = atoms.rglob(f"{atom}@1-draft-SWE-VIEW_DDL--*.md")
        raw = path.read_bytes()
        pin = sha256(raw).hexdigest()
        if pin != PINS[atom]:
            raise ValueError(f"{atom}@1 does not match the reviewed Draft")
        body = raw.decode("utf-8")
        identity = IDENTITY.search(body)
        assert identity and identity[1] == owner
        sql = body.split("## Formal DDL\n\n```sql\n", 1)[1].split("\n```", 1)[
            0
        ]
        rows.append(Declaration(f"{atom}@1", owner, identity[2], sql, ""))
        print(f"{atom}@1 {pin}")
    return reflect_views(
        atoms, owner_catalog(atoms, owner, regular_canon=True), rows
    )


def verify_model(db, basis, model):
    templates = model["templates"]
    identities = db.execute(
        "SELECT * FROM canon.v_resolved_template_identities ORDER BY template_id"
    ).fetchall()
    assert identities == sorted(
        (t["id"], basis, t["address"], t["scope"], t["formal_language"])
        for t in templates
    )
    sections = db.execute(
        "SELECT * FROM canon.v_resolved_template_sections ORDER BY template_id, layout, position"
    ).fetchall()
    expected = [
        (
            t["id"],
            basis,
            layout,
            position,
            name,
            t.get("formal_section_languages", {}).get(name),
        )
        for t in templates
        for layout, names in enumerate(
            [t["sections"], *t.get("section_alternatives", [])]
        )
        for position, name in enumerate(names, 1)
    ]
    assert sections == sorted(expected)
    relations = db.execute(
        "SELECT * FROM canon.v_resolved_relation_catalog ORDER BY relation_id"
    ).fetchall()
    expected_relations = sorted(
        (basis, node["id"], node["label"], node)
        for node in model["nodes"]
        if isinstance(node.get("endpoint_pairs"), list)
    )
    assert [
        (pin, identifier, name, json.loads(payload))
        for pin, identifier, name, payload in relations
    ] == expected_relations
    print(
        f"PASS C213 exact Model export: {len(identities)} Templates, {len(sections)} sections, {len(relations)} Relations"
    )


def verify_structure(db, basis):
    db.execute(
        "INSERT INTO canon.mrt_project (basis, model_basis, identity_basis, identity) VALUES (?, ?, ?, ?)",
        ["s1", basis, "i1", '{"id":"C00","source":"root.md"}'],
    )
    db.execute(
        "INSERT INTO canon.mrt_components (id, basis, identity) VALUES (?, ?, ?), (?, ?, ?)",
        [
            "C14",
            "s1",
            '{"parent":"C00","source":"studio.md"}',
            "C200",
            "s1",
            '{"parent":"C14","source":"studio.md"}',
        ],
    )
    db.execute(
        "INSERT INTO canon.mrt_endpoints (id, basis, identity) VALUES (?, ?, ?)",
        ["EP91", "s1", '{"owner":"C14","source":"studio.md"}'],
    )
    ancestry = db.execute(
        "SELECT * FROM canon.v_component_ancestry ORDER BY component_id, distance"
    ).fetchall()
    assert ancestry == [
        ("C14", "C00", 1, basis, "s1"),
        ("C200", "C14", 1, basis, "s1"),
        ("C200", "C00", 2, basis, "s1"),
    ], ancestry
    sources = db.execute(
        "SELECT * FROM canon.v_structure_source_owners ORDER BY kind, identity_id"
    ).fetchall()
    assert sources == [
        ("component", "C14", "C14", "studio.md", basis, "s1"),
        ("component", "C200", "C200", "studio.md", basis, "s1"),
        ("endpoint", "EP91", "C14", "studio.md", basis, "s1"),
        ("project", "C00", "C00", "root.md", basis, "s1"),
    ], sources
    print(
        "PASS C214 exact fixture ancestry, shared declared source and Endpoint owner"
    )


def check(atoms, exported):
    raw = exported.read_bytes()
    model, basis = json.loads(raw), sha256(raw).hexdigest()
    with duckdb.connect(":memory:") as db:
        for owner in DRAFTS:
            catalog = draft_catalog(atoms, owner)
            catalog.verify(catalog.basis)
            for sql, args in catalog.statements():
                db.execute(sql, args)
        db.execute(
            "INSERT INTO canon.mrt_model VALUES (?, ?)",
            [basis, raw.decode("utf-8")],
        )
        db.executemany(
            "INSERT INTO canon.mrt_resolved_templates VALUES (?, ?, ?)",
            [
                (row["id"], basis, json.dumps(row))
                for row in model["templates"]
            ],
        )
        verify_model(db, basis, model)
        verify_structure(db, basis)
        db.execute("UPDATE canon.mrt_model SET basis = ?", ["candidate-model"])
        assert (
            db.execute(
                "SELECT * FROM canon.v_resolved_template_identities"
            ).fetchall()
            == []
        )
        assert (
            db.execute(
                "SELECT * FROM canon.v_resolved_template_sections"
            ).fetchall()
            == []
        )
        assert (
            db.execute("SELECT * FROM canon.v_component_ancestry").fetchall()
            == []
        )
        assert (
            db.execute(
                "SELECT * FROM canon.v_structure_source_owners"
            ).fetchall()
            == []
        )
        assert db.execute(
            "SELECT DISTINCT model_basis FROM canon.v_resolved_relation_catalog"
        ).fetchall() == [("candidate-model",)]
        print(
            "PASS neither C213 nor C214 exposes superseded basis rows during the fixture handoff"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("atoms", type=Path)
    parser.add_argument("exported", type=Path)
    args = parser.parse_args()
    check(args.atoms, args.exported)
