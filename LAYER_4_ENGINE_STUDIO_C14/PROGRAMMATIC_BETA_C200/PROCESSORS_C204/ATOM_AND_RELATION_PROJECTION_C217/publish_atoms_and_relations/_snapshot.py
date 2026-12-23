"""Read exact retained rows and installed Model images in one native RO query."""

from dataclasses import dataclass
import json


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


@dataclass(frozen=True)
class Snapshot:
    model_rows: str
    template_rows: str
    candidates: list


def read_snapshot(binding, job, request, image):
    reply = binding.reader_adapter.read_sql(
        binding.reader, f"{job.job_id}/basis", READ_BASIS, [request.attempt_id, request.generation],
        context=binding.read_context,
    )
    (count, models, templates, sources), = reply["data"]["rows"]
    if count != 1:
        raise ValueError("Exact foreground staging attempt is not retained")
    (model,), installed = json.loads(models), json.loads(templates)
    if model["basis"] != image.basis or model["model"] != image.document:
        raise ValueError("Installed Model does not match the paired image")
    expected = {row["id"]: row for row in image.document["templates"]}
    if (len(installed) != len(expected) or len({row["id"] for row in installed}) != len(expected)
            or any(row["basis"] != image.basis or expected.get(row["id"]) != row["template"] for row in installed)):
        raise ValueError("Installed Templates do not match the paired image")
    candidates = json.loads(sources)
    if not isinstance(candidates, list):
        raise ValueError("Invalid retained candidate manifest")
    return Snapshot(models, templates, candidates)
