"""Read exact retained rows and installed Model images in one native RO query."""

import json

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

from ...PROJECT_MODEL_C213.committed_basis import verify_committed_basis

READ_BASIS = """
WITH retained AS (
  SELECT generation_no FROM anechoic_loader.stg_ops_load_attempts
  WHERE attempt_id = ? AND generation = ? AND status = 'done' AND retained
), stage AS (
  SELECT filepath AS path, filename, header::VARCHAR AS header, content::VARCHAR AS content
  FROM anechoic_loader.stg_atoms CROSS JOIN retained
  WHERE valid_from <= generation_no AND (valid_until IS NULL OR generation_no < valid_until)
)
SELECT (SELECT count(*) FROM retained),
       coalesce((SELECT to_json(list(to_json(m) ORDER BY to_json(m)::VARCHAR)) FROM canon.mrt_model m), '[]'::JSON)::VARCHAR,
       coalesce((SELECT to_json(list(to_json(t) ORDER BY to_json(t)::VARCHAR)) FROM canon.mrt_resolved_templates t), '[]'::JSON)::VARCHAR,
       coalesce((SELECT to_json(list(stage ORDER BY path)) FROM stage), '[]'::JSON)::VARCHAR;
"""


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class Snapshot:
    model_rows: str
    template_rows: str
    candidates: list[object]


def read_snapshot(binding, job, request, image):
    reply = binding.reader_adapter.read_sql(
        binding.reader,
        f"{job.job_id}/basis",
        READ_BASIS,
        [request.attempt_id, request.generation],
        context=binding.read_context,
    )
    ((count, models, templates, sources),) = reply["data"]["rows"]
    if count != 1:
        raise ValueError("Exact foreground staging attempt is not retained")
    try:
        model_rows, template_rows, candidates = map(
            json.loads, (models, templates, sources)
        )
        verify_committed_basis(
            image.basis, image.document, model_rows, template_rows
        )
    except (TypeError, KeyError, json.JSONDecodeError) as error:
        raise ValueError("Invalid retained Model or candidate data") from error
    if not isinstance(candidates, list):
        raise ValueError("Invalid retained candidate manifest")
    return Snapshot(models, templates, candidates)
