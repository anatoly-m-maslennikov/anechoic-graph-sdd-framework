"""Qualify lifecycle role storage and public SQL on an isolated Project file."""

import json
from contextlib import ExitStack, closing, contextmanager
from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock, patch

import duckdb
import pytest
from FEATURE_PROGRAMMATIC.DATABASE_READ_ONLY.lifecycle_catalog__pub import (
    read_catalog,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.sources.inventory.inventory__shared import (
    capture_native,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_query.query_database.sql_read import (
    sql_read_route,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.lifecycle_catalog import (
    publish_lifecycle_catalog,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_runtime.native_query_projection import (
    NativeQueryProjection,
)
from FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.query_store import QueryStore
from FEATURE_PROGRAMMATIC.test_support.test_support__shared import (
    extension_directory,
)
from pydantic import BaseModel
from starlette.applications import Starlette
from starlette.testclient import TestClient


class _Selection(BaseModel):
    root: Path
    structure_snapshot: Path
    manifest_ref: str
    manifest_sha256: str
    instance_id: str
    project_name: str
    project_prefix: str = "AN"
    control_relative: Path = Path("_anechoic_test")

    @property
    def control_root(self):
        return self.root / self.control_relative

    @property
    def manifest_path(self):
        return self.control_root / "AN-S-1-PROJECT_MANIFEST--manifest.md"


class _ModelInputs(BaseModel):
    model_generation: tuple[Path, str, str]
    relation_types: set[str]
    inverses: dict[str, str]


def _binding(root, name):
    root.mkdir()
    model = {"model_sha256": name, "module_sources": {}}
    raw = json.dumps(model).encode()
    (root / "model.json").write_bytes(raw)
    snapshot = root / "structure.json"
    project = {"ref": "AN-S-1@1", "sha256": name}
    snapshot.write_text(
        json.dumps(
            {
                "project": project,
                "model_sha256": name,
                "components": {
                    "C1": {
                        "ref": "AN-S-2@1",
                        "sha256": name,
                        "parent": "C00",
                        "spec_directory": name,
                        "fields": {"name": name},
                        "source_path": "AN-S-2--shared.md",
                    },
                },
            }
        )
    )
    selection = _Selection(
        root=root,
        structure_snapshot=snapshot,
        manifest_ref=project["ref"],
        manifest_sha256=name,
        instance_id=name,
        project_name=name,
    )
    return (root, name, sha256(raw).hexdigest()), selection


class _Read:
    def __init__(self, store, instance):
        @contextmanager
        def database():
            with closing(store._connection.cursor()) as reader:
                yield reader

        self.client = TestClient(
            Starlette(routes=[sql_read_route(database, instance)])
        )
        self.instance = instance

    def select(self, sql):
        response = self.client.post(
            "/database/read", json={"instance_id": self.instance, "sql": sql}
        ).json()
        if "error" in response:
            raise ValueError(response["error"]["code"])
        return response["result"]["rows"]


def _open(db):
    return QueryStore(
        extension_directory=extension_directory(
            Path(__file__).resolve().parents[4]
        ),
        database_path=db,
        native=True,
    )


def _publish(store, pin, selection):
    store.replace(
        [],
        [],
        before_commit=lambda _: publish_lifecycle_catalog(
            store._connection, pin, selection
        ),
    )


def test_reopen_requires_an_admitted_binding(tmp_path):
    path = tmp_path / "project.duckdb"
    first, alpha = _binding(tmp_path / "alpha", "alpha")
    second, beta = _binding(tmp_path / "beta", "beta")
    store = _open(path)
    try:
        _publish(store, first, alpha)
        reader = _Read(store, "alpha")
        catalog = read_catalog(reader)
        assert catalog.components["C1"]["spec_directory"] == "alpha"
        assert reader.select(
            "SELECT id, instance_id FROM ontology.applicable_model"
        ) == [[catalog.generation, "alpha"]]
        assert reader.select(
            "SELECT generation FROM mrt.project_structure GROUP BY generation"
        ) == [[catalog.generation]]
    finally:
        store.close()

    with duckdb.connect(str(path), read_only=True) as disk:
        assert disk.execute(
            "SELECT instance_id FROM ontology.applicable_model"
        ).fetchall() == [("alpha",)]

    store = _open(path)
    try:
        reader = _Read(store, "beta")
        for table in (
            "ontology.applicable_model",
            "mrt.project_structure",
            "main.int_lifecycle_generation",
            "main.mrt_project_structure",
        ):
            with pytest.raises(ValueError, match="query_error"):
                reader.select(f"SELECT * FROM {table}")
        with pytest.raises(
            ValueError, match="differs from the Project binding"
        ):
            publish_lifecycle_catalog(store._connection, first, beta)
        publish_lifecycle_catalog(store._connection, None, beta)
        assert "mrt.project_structure" not in store.schema()["tables"]
        _publish(store, second, beta)
        admitted = read_catalog(reader)
        assert admitted.components["C1"]["spec_directory"] == "beta"
        assert admitted.generation != catalog.generation
        assert store.schema()["tables"]["mrt.project_structure"]
        assert store.run("SELECT instance_id FROM ontology.applicable_model")[
            "rows"
        ] == [["beta"]]
    finally:
        store.close()


def test_refresh_uses_the_callers_transaction(tmp_path):
    pin, selection = _binding(tmp_path / "alpha", "alpha")
    updated, refresh = _binding(tmp_path / "changed", "updated")
    refresh.instance_id = selection.instance_id
    store = _open(tmp_path / "project.duckdb")
    try:
        _publish(store, pin, selection)
        reader = _Read(store, selection.instance_id)
        original = read_catalog(reader)

        store._connection.begin()
        publish_lifecycle_catalog(store._connection, updated, refresh)
        assert store._connection.execute(
            "SELECT model_sha256 FROM ontology.applicable_model"
        ).fetchall() == [("updated",)]
        store._connection.rollback()
        assert read_catalog(reader) == original

        with pytest.raises(ValueError, match="Project instance changed"):
            publish_lifecycle_catalog(
                store._connection,
                pin,
                selection.model_copy(update={"instance_id": "foreign"}),
            )
        assert read_catalog(reader) == original
    finally:
        store.close()


@pytest.mark.parametrize("writable", [False, True])
def test_journal_attachment_excludes_previous_generation(tmp_path, writable):
    path = tmp_path / "project.duckdb"
    pin, alpha = _binding(tmp_path / "alpha", "alpha")
    disk = _open(path)
    try:
        _publish(disk, pin, alpha)
        disk._connection.execute(
            "CREATE TABLE main.work_journal (record_id VARCHAR PRIMARY KEY, "
            "position BIGINT NOT NULL, author VARCHAR NOT NULL, "
            "local_date VARCHAR NOT NULL, event JSON NOT NULL)"
        )
        disk._connection.execute(
            "INSERT INTO main.work_journal VALUES ('journal-id', 1, 'a', "
            "'2026-12-01', '{}')"
        )
    finally:
        disk.close()

    memory = QueryStore(
        extension_directory=extension_directory(Path.cwd()),
        journal_path=path,
        journal_disk=writable,
        native=True,
    )
    try:
        reader = _Read(memory, "beta")
        for table in (
            "main.work_journal",
            "ops.work_journal",
            "journal_store.main.work_journal",
        ):
            assert reader.select(f"SELECT record_id FROM {table}") == [
                ["journal-id"]
            ]
        for table in (
            "journal_store.ontology.applicable_model",
            "journal_store.mrt.project_structure",
        ):
            with pytest.raises(ValueError, match="query_error"):
                reader.select(f"SELECT * FROM {table}")
        pin, beta = _binding(tmp_path / "beta", "beta")
        _publish(memory, pin, beta)
        assert (
            read_catalog(reader).components["C1"]["spec_directory"] == "beta"
        )
        assert reader.select(
            "SELECT instance_id FROM ontology.applicable_model"
        ) == [["beta"]]
    finally:
        memory.close()


def test_inbox_retries_if_the_mirror_write_fails(tmp_path):
    source = tmp_path / "durable.duckdb"
    inbox = tmp_path / ".anechoic_runtime/workbench/journal-inbox"
    inbox.mkdir(parents=True)
    record_id = "01940000-0002-7000-8000-000000000003"
    record = inbox / f"{record_id}.json"
    record.write_text(
        json.dumps(
            {
                "author": "a",
                "local_date": "2026-12-01",
                "event": {"kind": "query"},
            },
            sort_keys=True,
            separators=(",", ":"),
        )
    )
    store = QueryStore(
        extension_directory=extension_directory(Path.cwd()),
        journal_path=source,
        journal_disk=True,
    )
    try:
        connection = Mock(wraps=store._connection)
        connection.execute.side_effect = RuntimeError("mirror write failed")
        with (
            patch.object(store, "_connection", connection),
            pytest.raises(RuntimeError, match="mirror write failed"),
        ):
            store.sync_work_journal(tmp_path)
        assert record.is_file()
        assert store.work_journal_events("a") == []
        assert store._journal_source.execute(
            "SELECT record_id FROM main.work_journal"
        ).fetchall() == [(record_id,)]

        store.sync_work_journal(tmp_path)
        assert not record.exists()
        assert store.work_journal_events("a") == [{"kind": "query"}]
        assert store.run(
            "SELECT record_id, position FROM journal_store.main.work_journal"
        )["rows"] == [[record_id, 1]]
    finally:
        store.close()


def test_startup_clears_reviewed_current_legacy_tables(tmp_path):
    path = tmp_path / "project.duckdb"
    with duckdb.connect(str(path)) as old:
        old.execute(
            "CREATE TABLE main.int_lifecycle_generation AS SELECT 'prior' AS id"
        )
        old.execute(
            "CREATE TABLE main.mrt_project_structure AS SELECT 'prior' AS component_id"
        )

    store = _open(path)
    try:
        reader = _Read(store, "alpha")
        for table in (
            "main.int_lifecycle_generation",
            "main.mrt_project_structure",
        ):
            with pytest.raises(ValueError, match="query_error"):
                reader.select(f"SELECT * FROM {table}")
        pin, selection = _binding(tmp_path / "alpha", "alpha")
        _publish(store, pin, selection)
        assert (
            read_catalog(reader).components["C1"]["spec_directory"] == "alpha"
        )
    finally:
        store.close()


def _project_with_relation(stack, root, name, *, allows_relation):
    pin, selection = _binding(root, name)
    selection.control_root.mkdir()
    carrier = (
        "---\nidentity: {atom_id: AN-S-1}\n"
        "context: {container: {component: C00}}\n"
        "state: {status: active, version: 1}\n---\n"
        "\n## Summary\n\nCurrent Project\n"
    )
    selection.manifest_path.write_text(
        "---\natom_family: SPEC\natom_id: AN-S-1\n"
        "container: {component: C00}\ntier: -1\n"
        "context: {template: project_manifest, lens: SPEC}\n"
        "state: {status: active, version: 1, updated_at: '2026-11-19T00:00:00Z'}\n"
        "---\n\n## Summary\n\nCurrent Project\n\n"
        "## Claim\n\n### Formal Claim\n\n```python\n"
        "from anechoic.formal_claims import declare_entity\n"
        "from anechoic.model import ProjectManifest\n"
        "declare_entity(entity_name='Project Manifest', "
        f"instance=ProjectManifest(name='{name}', prefix='AN'))\n```\n"
    )
    selection.manifest_sha256 = sha256(
        selection.manifest_path.read_bytes()
    ).hexdigest()
    structure = json.loads(selection.structure_snapshot.read_bytes())
    structure["project"]["sha256"] = selection.manifest_sha256
    selection.structure_snapshot.write_text(json.dumps(structure))
    atom = selection.control_root / "AN-S-2--shared.md"
    atom.write_text(
        carrier.replace("AN-S-1}", "AN-S-2}")
        .replace("state:", "relations: {RELATED: [AN-S-1]}\nstate:")
        .replace("Current Project", name)
    )
    store = stack.enter_context(closing(_open(root / "project.duckdb")))
    owner = NativeQueryProjection()
    owner.selection = selection
    owner._capture = None
    owner._realization_options = None
    relations = {"CONTAINED_BY", "CONTAINS"}
    if allows_relation:
        relations.add("RELATED")
    owner._inputs = _ModelInputs(
        model_generation=pin,
        relation_types=relations,
        inverses={"CONTAINED_BY": "CONTAINS"},
    )

    def publish(*_):
        publish_lifecycle_catalog(store._connection, pin, selection)

    owner._capture = owner._project(
        store, capture=capture_native(selection), before_commit=publish
    )
    return store, _Read(store, name), owner, publish


def test_two_projects_keep_overlapping_atoms_and_relation_admission_scoped(
    tmp_path,
):
    with ExitStack() as stack:
        a, read_a, owner, publish_a = _project_with_relation(
            stack, tmp_path / "alpha", "alpha", allows_relation=False
        )
        b, read_b, _, _ = _project_with_relation(
            stack, tmp_path / "beta", "beta", allows_relation=True
        )
        for name, store, reader in (("alpha", a, read_a), ("beta", b, read_b)):
            assert reader.select(
                "SELECT model_sha256 FROM ontology.applicable_model"
            ) == [[name]]
            assert (
                read_catalog(reader).components["C1"]["spec_directory"] == name
            )
            sql = """SELECT "content.summary" FROM main.atoms WHERE reference = 'AN-S-2'"""
            assert reader.select(sql) == store.run(sql)["rows"] == [[name]]
        edge = "SELECT source_ref, target_ref FROM mrt.atom_graph_relations WHERE relation_type = 'RELATED'"
        issue = "SELECT atom_ref FROM ops.ingestion_issues_atoms WHERE code = 'undeclared_relation'"
        assert read_a.select(edge) == read_b.select(issue) == []
        assert read_a.select(issue) == [["AN-S-2@1"]]
        assert read_b.select(edge) == [["AN-S-2", "AN-S-1"]]
        baseline = read_catalog(read_a)
        broken = owner.selection.control_root / "AN-S-3--invalid.md"
        broken.write_text("---\nidentity: [\n---\n")
        candidate = capture_native(owner.selection)
        assert len(candidate.ingestion_issues) == 1

        def fail():
            raise ValueError("fixture admission failure")

        for _ in range(2):
            with pytest.raises(ValueError, match="fixture admission failure"):
                owner._project(
                    a,
                    capture=candidate,
                    before_commit=publish_a,
                    after_stage=fail,
                )
        attempted = "SELECT relative_path FROM ops.ingestion_issues_atoms WHERE attempted"
        assert read_a.select(attempted) == [
            [broken.relative_to(owner.selection.root).as_posix()]
        ]
        assert read_b.select(attempted) == []
        assert read_catalog(read_a) == baseline
        assert read_a.select(issue) == [["AN-S-2@1"]]
        assert read_b.select(edge) == [["AN-S-2", "AN-S-1"]]
        assert read_b.select("SELECT * FROM ops.runtime_diagnostics") == []
        broken.unlink()
        owner._project(
            a, capture=capture_native(owner.selection), before_commit=publish_a
        )
        assert read_a.select(attempted) == []
        assert read_a.select(issue) == [["AN-S-2@1"]]
        assert read_b.select(edge) == [["AN-S-2", "AN-S-1"]]
