"""EP15: discover builder triggers from one native, read-only hash snapshot."""

from enum import IntEnum

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from ENGINE_STUDIO_C200.LIBRARIES.DB_ADAPTER_C209.db_adapter__shared import (
    AdmissionContext,
    C209Adapter,
    Connection,
)


class FormalTrigger(IntEnum):
    MODEL = 0
    STRUCTURE = 1
    FORMAL_SPEC = 2


PENDING_SQL = r"""WITH routes(section, owner, builder_rank) AS (
    VALUES ('formal_claim', 'C213', 0), ('identity', 'C214', 1),
           ('formal_endpoints', 'C214', 1), ('access', 'C215', 2),
           ('contract', 'C215', 2), ('solution', 'C215', 2)
), applied AS (
    SELECT 'C213' AS owner, id, section, version, hash FROM canon.ops_model_applied
    UNION ALL SELECT 'C214', id, section, version, hash FROM canon.ops_structure_applied
    UNION ALL SELECT 'C215', id, section, version, hash FROM canon.ops_formal_spec_applied
), hash_rows AS (
    SELECT routes.owner, routes.builder_rank, live.id, live.section, live.version, live.hash, true AS live,
           routes.owner IS NOT NULL AS routed
    FROM atom_processor.mrt_current_hashes AS live LEFT JOIN routes USING (section)
    UNION ALL
    SELECT applied.owner, routes.builder_rank, applied.id, applied.section, applied.version, applied.hash, false,
           coalesce(applied.owner = routes.owner, false)
    FROM applied LEFT JOIN routes USING (section)
), keyed AS (
    SELECT owner, id, section, builder_rank,
           count(*) FILTER (WHERE live) AS live_count,
           count(*) FILTER (WHERE NOT live) AS applied_count,
           max(hash) FILTER (WHERE live) AS live_hash,
           max(hash) FILTER (WHERE NOT live) AS applied_hash,
           bool_and(coalesce(routed AND version > 0 AND regexp_matches(id, '[^\x09\x0A\x0D\x20]')
               AND regexp_matches(hash, '[^\x09\x0A\x0D\x20]'), false)) AS row_valid
    FROM hash_rows GROUP BY owner, id, section, builder_rank
), result AS (
    SELECT coalesce(bool_and(row_valid AND live_count <= 1 AND applied_count <= 1), true) AS valid,
           coalesce(list(DISTINCT builder_rank ORDER BY builder_rank)
               FILTER (WHERE live_hash IS DISTINCT FROM applied_hash AND builder_rank IS NOT NULL),
               []::INTEGER[]) AS pending
    FROM keyed
)
SELECT valid, CASE WHEN valid THEN pending ELSE []::INTEGER[] END AS builder_ranks FROM result"""


@dataclass(
    frozen=True,
    config=ConfigDict(
        strict=True, extra="forbid", arbitrary_types_allowed=True
    ),
)
class FormalWorkReader:
    adapter: C209Adapter
    handle: Connection
    grant: AdmissionContext

    def pending(
        self, publication_binding, invocation: str
    ) -> tuple[FormalTrigger, ...]:
        scope = ("project", "runtime", "instance_id", "database", "storage_id")
        if (
            self.handle.original_component != "C201"
            or self.grant.original_component != "C201"
            or self.grant.operation != "read_sql"
            or self.grant.target != publication_binding.read_context.target
            or self.adapter._server_instance
            != publication_binding.writer_adapter._server_instance
            or any(
                getattr(self.handle, key)
                != getattr(publication_binding.writer, key)
                for key in scope
            )
        ):
            raise ValueError(
                "Pending formal work requires the Runtime-issued C201 read handle on this Project DB"
            )
        reply = self.adapter.read_sql(
            self.handle, invocation, PENDING_SQL, context=self.grant
        )
        ((valid, ranks),) = reply["data"]["rows"]
        if (
            valid is not True
            or not isinstance(ranks, list)
            or any(type(rank) is not int for rank in ranks)
        ):
            raise ValueError("Invalid formal hash snapshot")
        if ranks != sorted(set(ranks)):
            raise ValueError("Uncorrelated builder trigger order")
        return tuple(FormalTrigger(rank) for rank in ranks)
