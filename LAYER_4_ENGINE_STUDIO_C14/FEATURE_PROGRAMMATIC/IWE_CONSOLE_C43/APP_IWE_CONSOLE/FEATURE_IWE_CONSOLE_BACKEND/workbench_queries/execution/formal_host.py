"""Reconcile committed Project inputs and dispatch the formal workers."""

import json
from contextlib import ExitStack
from dataclasses import replace
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from threading import Condition

from FEATURE_PROGRAMMATIC.DATABASE_ADAPTER.compatibility import (
    KernelRead,
)
from pydantic.dataclasses import dataclass

from ...MANIFEST_RUNTIME_C62.MANIFEST_RUNTIME_C62__shared import (
    compile_committed_generation,
    open_committed_model,
)

_CURRENT = """
SELECT instance_id, source_generation, catalog_generation, manifest_sha256
FROM int.formal_committed_basis
"""
_BIND = """
SELECT 1 FROM int.formal_committed_basis
WHERE instance_id = ? AND source_generation = ? AND catalog_generation = ?
"""


@dataclass(frozen=True)
class _DirectoryPlan:
    project: str
    component_id: str
    source: PurePosixPath
    destination: PurePosixPath
    witness: str
    requires_realization: bool
    realization_paths: tuple[PurePosixPath, ...] = ()


class FormalHost:
    """Coordinate the C45 side of the Project's formal publication lifecycle."""

    def __init__(self, client, bind):
        self.client = client
        self.bind = bind
        self.reader = KernelRead(
            client.database_socket,
            client.selection.instance_id,
        )
        self.staged = None
        self._described = None
        self.resources = ExitStack()
        self.changed = Condition()
        self.generation = None
        self.closed = False
        self._restaged_job = None

    def start(self):
        ((self.generation,),) = self.reader.select(
            "SELECT id FROM ontology.applicable_model"
        )
        self.client._orchestrator.start_formal_rebuilds(
            self.pending, self.rebuild
        )

    def wait_ready(self, previous, timeout):
        with self.changed:
            changed = self.changed.wait_for(
                lambda: self.closed or self.generation != previous, timeout
            )
            if changed and not self.closed:
                return self.client.selection.instance_id, self.generation
        return None

    def close(self):
        with self.changed:
            self.closed = True
            self.changed.notify_all()
        self.resources.close()

    def _request(self, selection, job):
        if selection.instance_id != job.project:
            raise ValueError("Formal input Project differs")
        ((descriptor,),) = self.reader.select(
            "SELECT model FROM ontology.applicable_model"
        )
        return {
            "spec_rows": self.client.read_committed_specs(job),
            "manifest_path": selection.manifest_path.relative_to(
                selection.root
            ).as_posix(),
            "accepted_model": json.loads(descriptor),
            "model_inputs": None,
            "alias_issues": [],
        }

    def _binding(self):
        client = self.client
        selection = client._current_selection or client._admitted
        rows = self.reader.select(_CURRENT)
        if len(rows) != 1 or rows[0][3] != selection.manifest_sha256:
            return None
        project, source, catalog, _ = rows[0]
        return selection, client._orchestrator.formal_job(
            project, (source, catalog)
        )

    def _stage(self, selection, job, description):
        """Replace comparison inputs only while the Project basis is still current."""
        inputs = description["inputs"]
        parameters = [job.project, *job.basis]
        self.client.sql_writer.execute(
            [
                {
                    "sql": "DELETE FROM int.formal_rebuild_inputs WHERE project = ? AND EXISTS ("
                    + _BIND
                    + ")",
                    "parameters": [job.project, *parameters],
                },
                {
                    "sql": """
                    INSERT INTO int.formal_rebuild_inputs
                    SELECT ?, json_extract_string(value, '$[0]'),
                        json_extract_string(value, '$[1]'), json_extract_string(value, '$[2]'), ?
                    FROM json_each(?::JSON) WHERE EXISTS ("""
                    + _BIND
                    + ")",
                    "parameters": [
                        job.project,
                        job.basis[0],
                        json.dumps(inputs),
                        *parameters,
                    ],
                },
                {
                    "sql": """
                    INSERT INTO int.formal_rebuild_inputs
                    SELECT a.project, a.rebuilder, a.scope, NULL, ?
                    FROM ops.formal_rebuild_applied a
                    JOIN mrt.project_structure c ON c.component_id = a.scope
                    JOIN ops.source_generations g ON g.scope = 'atoms' AND g.generation::VARCHAR = ?
                    WHERE a.rebuilder = 'structure_refresh' AND ?
                      AND EXISTS (
                          SELECT 1 FROM unnest(g.coverage) AS scopes(scope)
                          WHERE scope = '.' OR starts_with(? || c.source_path || '/', scope || '/')
                      )
                      AND NOT EXISTS (
                          SELECT 1 FROM unnest(g.deferred) AS scopes(scope)
                          WHERE scope = '.' OR starts_with(? || c.source_path || '/', scope || '/')
                      )
                      AND a.project = ? AND EXISTS ("""
                    + _BIND
                    + """)
                      AND NOT EXISTS (
                          SELECT 1 FROM int.formal_rebuild_inputs i
                          WHERE (i.project, i.rebuilder, i.scope) = (a.project, a.rebuilder, a.scope)
                      )
                    """,
                    "parameters": [
                        job.basis[0],
                        job.basis[0],
                        description["structure_examined"],
                        selection.control_relative.as_posix() + "/",
                        selection.control_relative.as_posix() + "/",
                        job.project,
                        *parameters,
                    ],
                },
            ]
        )

    def _describe(self, selection, job, request):
        return compile_committed_generation(
            selection,
            selection.structure_snapshot.parent,
            job.basis,
            request,
            orchestrator=self.client._orchestrator,
            describe=True,
        )

    def pending(self):
        if not self.client._archive_complete:
            return ()
        current = self._binding()
        if current is None:
            return ()
        _, job = current
        if self.staged != job.basis:
            return (job,)
        return self.client._orchestrator.pending_formal_jobs(self.reader)

    def _stage_current(self, selection, job):
        if self.reader.select("""
            SELECT 1 FROM src.atom_carriers
            WHERE read_error IS NOT NULL
               OR (
                  classified_template IN ('component_manifest', 'component_seed_manifest', 'project_manifest')
                  AND NOT regexp_matches(relative_path, '(^|/)(01_draft|09_archived|000_draft|099_archived)(/|$)')
                  AND EXISTS (
                      SELECT 1 FROM ops.ingestion_issues_atoms i
                      WHERE NOT i.attempted AND i.relative_path = atom_carriers.relative_path
                  )
               )
            LIMIT 1
        """):
            self.staged = job.basis
            return False
        ((catalog, witness),) = self.reader.select("""
            SELECT basis.catalog_generation,
                   sha256(to_json(list([spec.relative_path, spec.sha256] ORDER BY spec.relative_path)))
            FROM int.formal_committed_basis basis
            LEFT JOIN int.formal_committed_specs spec
                ON spec.source_generation = basis.source_generation
               AND spec.catalog_generation = basis.catalog_generation
            GROUP BY basis.catalog_generation
        """)
        key = catalog, witness
        if self._described is not None and self._described[0] == key:
            description = self._described[1]
        else:
            request = self._request(selection, job)
            description = self._describe(selection, job, request)
            if catalog == job.basis[1]:
                self._described = key, description
        self._stage(selection, job, description)
        self.staged = job.basis
        return True

    def _compile(self, selection, job, directory):
        request = self._request(selection, job)
        if job.rebuilder == "model_build":
            request["model_inputs"] = self._describe(selection, job, request)[
                "model_inputs"
            ]
        return compile_committed_generation(
            selection,
            directory,
            job.basis,
            request,
            orchestrator=self.client._orchestrator,
        )

    def rebuild(self, job):
        """Keep the admitted basis stable until this formal operation settles."""
        with self.client._interface_lock:
            return self._rebuild_locked(job)

    def _rebuild_locked(self, job):
        current = self._binding()
        if current is None or current[1].basis != job.basis:
            return False
        selection = current[0]
        if job.rebuilder == "formal_inputs":
            return self._stage_current(selection, job)
        with ExitStack() as candidate:
            directory = Path(
                candidate.enter_context(
                    TemporaryDirectory(
                        dir=selection.structure_snapshot.parent.parent,
                        prefix="generation-",
                    )
                )
            )
            result = self._compile(selection, job, directory)
            move = self._plan(selection, job, result["structure"])
            if move is False:
                return False
            if move is not None:
                return self._rename(selection, job, move)
            binding, model = self._prepare(
                selection, candidate, directory, result
            )
            receipt = self._publish(job, binding, model)
            old = self.resources
            self.resources = candidate.pop_all()
            old.close()
            with self.changed:
                self.generation = receipt["catalog_generation"]
                self.changed.notify_all()
            return True

    def _plan(self, selection, job, structure):
        components = structure["components"]
        moves = {
            cid: item
            for cid, item in components.items()
            if item.get("intended_spec_directory")
            and item["intended_spec_directory"] != item.get("spec_directory")
        }
        records = self.reader.select("""
            SELECT scope, digest, source, destination, witness, requires_realization,
                   realization_paths, pre_move_generation
            FROM ops.formal_component_renames
        """)
        if records:
            if len(records) != 1:
                return False
            (
                cid,
                digest,
                source,
                destination,
                witness,
                graph,
                paths,
                pre_move,
            ) = records[0]
            if cid != job.scope:
                return self._redirect(cid, job)
            item = components.get(cid, {})
            declared = item.get("intended_spec_directory")
            if (
                not declared
                or (selection.control_relative / declared).as_posix()
                != destination
            ):
                return False
            if (
                self._restaged_job == job
                and digest == job.digest
                and job.basis[0] != pre_move
                and item.get("spec_directory") == declared
            ):
                return None
            return _DirectoryPlan(
                job.project,
                cid,
                PurePosixPath(source),
                PurePosixPath(destination),
                witness,
                graph,
                tuple(map(PurePosixPath, paths)),
            )
        if not moves:
            return None
        if len(moves) != 1:
            return False
        cid, item = next(iter(moves.items()))
        if cid != job.scope:
            return self._redirect(cid, job)
        return self._new_plan(selection, job, cid, item)

    def _redirect(self, cid, job):
        for pending in self.client._orchestrator.pending_formal_jobs(
            self.reader
        ):
            if (
                pending.scope == cid
                and pending.basis == job.basis
                and pending != job
            ):
                self.rebuild(pending)
                break
        return False

    def _new_plan(self, selection, job, cid, item):
        ((raw,),) = self.reader.select(
            "SELECT structure FROM ontology.applicable_model"
        )
        accepted = json.loads(raw)["components"].get(cid)
        if (
            not accepted
            or not item.get("spec_directory")
            or accepted.get("spec_directory") != item.get("spec_directory")
        ):
            return False
        control = PurePosixPath(selection.control_relative.as_posix())
        source = control / item["spec_directory"]
        destination = control / item["intended_spec_directory"]
        info = (selection.root / source).stat(follow_symlinks=False)
        graph_enabled = (
            self.bind(selection, self.client._model).realization_options
            is not None
        )
        return _DirectoryPlan(
            job.project,
            cid,
            source,
            destination,
            f"{info.st_dev}:{info.st_ino}",
            graph_enabled,
            self._affected_realization(accepted, source)
            if graph_enabled
            else (),
        )

    def _affected_realization(self, component, source):
        manifest_atom = component["ref"].partition("@")[0]
        prefix = source.as_posix() + "/"
        atom = manifest_atom.replace("'", "''")
        scope = prefix.replace("'", "''")
        rows = self.reader.select(f"""
            SELECT DISTINCT binding.owner_path, binding.relative_path
            FROM stg.realization_bindings binding, unnest(binding.pins) AS pins(pin)
            WHERE pin.atom_id = '{atom}' OR EXISTS (
                SELECT 1 FROM stg.atoms staged
                WHERE staged.atom_id = pin.atom_id AND staged.admitted
                  AND starts_with(staged.relative_path, '{scope}')
            )
        """)
        return tuple(
            sorted({PurePosixPath(path) for row in rows for path in row})
        )

    def _remember(self, job, plan):
        self.client.sql_writer.execute(
            [
                {
                    "sql": """
                INSERT INTO ops.formal_component_renames
                SELECT ?, ?, ?, ?, ?, ?, ?, ?::VARCHAR[], ?
                FROM int.pending_formal_rebuilds
                WHERE project = ? AND rebuilder = ? AND scope = ? AND digest = ?
                  AND source_generation = ? AND catalog_generation = ?
                ON CONFLICT (project, scope) DO UPDATE SET digest = EXCLUDED.digest
                WHERE formal_component_renames.source = EXCLUDED.source
                  AND formal_component_renames.destination = EXCLUDED.destination
                  AND formal_component_renames.witness = EXCLUDED.witness
                  AND formal_component_renames.requires_realization = EXCLUDED.requires_realization
                  AND formal_component_renames.realization_paths = EXCLUDED.realization_paths
                """,
                    "parameters": [
                        job.project,
                        job.scope,
                        job.digest,
                        plan.source.as_posix(),
                        plan.destination.as_posix(),
                        plan.witness,
                        plan.requires_realization,
                        [path.as_posix() for path in plan.realization_paths],
                        job.basis[0],
                        job.project,
                        job.rebuilder,
                        job.scope,
                        job.digest,
                        *job.basis,
                    ],
                }
            ]
        )
        records = self.reader.select("""
            SELECT project, scope, digest, source, destination, witness
            FROM ops.formal_component_renames
        """)
        return records == [
            [
                job.project,
                job.scope,
                job.digest,
                plan.source.as_posix(),
                plan.destination.as_posix(),
                plan.witness,
            ]
        ] and job in self.client._orchestrator.pending_formal_jobs(self.reader)

    def _rename(self, selection, job, plan):
        client = self.client
        with client._interface_lock:
            if not self._remember(job, plan):
                return False
            receipt = client._orchestrator.rename_component(
                plan, job.basis, selection
            )
            basis, _ = client.restage_formal_rename(receipt)
            refreshed = replace(job, basis=basis)
            if (
                not self._stage_current(selection, refreshed)
                or refreshed not in self.pending()
            ):
                return False
            self._restaged_job = refreshed
            try:
                return self.rebuild(refreshed)
            finally:
                self._restaged_job = None

    def _prepare(self, selection, candidate, directory, result):
        descriptor = result["model"]
        model = candidate.enter_context(
            open_committed_model(directory, descriptor)
        )
        snapshot = directory / "structure.json"
        snapshot.write_text(
            json.dumps(
                result["structure"], sort_keys=True, separators=(",", ":")
            ),
            encoding="utf-8",
        )
        return self.bind(
            replace(selection, structure_snapshot=snapshot), model
        ), model

    def _publish(self, job, binding, model):
        graph = None
        generation = None
        with self.client._interface_lock:
            if binding.realization_options is not None:
                graph = self.client.write_request(
                    "graph_basis", {"events": [], "full": True}
                )["graph"]
                graph["structure_snapshot"] = str(
                    binding.selection.structure_snapshot
                )
                ((generation,),) = self.reader.select("""
                    SELECT generation::VARCHAR FROM ops.realization_source_generation
                    WHERE scope = 'realization'
                """)
        return self.client.publish_formal_rebuild(
            job,
            binding,
            model,
            graph=graph,
            realization_generation=generation,
        )
