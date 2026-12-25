---
atom_family: TKT
atom_id: AN-T-4520
container:
  component: C14
priority: 2
context:
  template: problem
state:
  status: draft
  version: 1
  updated_at: '2026-12-24T17:50:52Z'
---

## Summary

Raise the C202 execution request limit for full Project staging

## Claim

### Prose Claim

C202 rejects `/execute_query` requests larger than 262,144 bytes, including
HTTP headers. C211 currently sends its capture as one JSON parameter in an
atomic staging transaction. The full live Project capture does not fit.
The Beta MVP release now includes this transport fix. It does not authorize
skipping the live-Project release gate.

## Evidence

- C202 returns HTTP 413 above `EXECUTE_LIMIT` in `DB_KERNEL_beta_C115/src/c202.rs`.
- Actual C211 lowering produced a 1,784,232-byte parameter for `AN-T-1756`.
  That carrier was removed separately. Four remaining carriers sampled
  individually produced 1,509,667, 360,957, 302,504, and 287,536-byte
  parameters before HTTP framing. Removing one carrier does not resolve the
  complete-capture limit.
- Complete read-only measurement with C211's production capture and SQL
  lowering: 61,234 inventory paths, 33,983 parsed carriers, and 27,251
  ingestion issues. The single retained JSON parameter is 126,280,494 bytes;
  encoded as the C209 JSON argument, it is 131,172,488 bytes before SQL and
  HTTP framing. No C202 process or write was used for the measurement.
- The complete C209 execution frame measured after the C200 move is
  144,588,716 bytes, including 27,256 statements and the HTTP header.
  The private C202 execution request cap is now 160 MiB in source. Native
  full-retention and over-cap refusal checks are still required.
- Local evidence: `.anechoic_tmp/beta-orbstack/live-c211-frame.xqkQr0/check.log`,
  `.anechoic_tmp/beta-orbstack/live-wire-sizing.LL3uJV/check.log`, and
  `.anechoic_tmp/beta-orbstack/local-release-audit.md`.
- A staging limit change alone does not establish live readiness. C217 reads
  full candidate contents through C209's 8 MiB reply cap and then invokes a
  validator with a 16 MiB request cap. Verify those boundaries independently;
  neither limit was changed by this measurement.

## Resolution criteria

Set a bounded execution request limit sized for the admitted live Project's
complete encoded staging request. Review memory use and preserve caller and
transaction admission. Verify a full live-inventory capture through C211,
C209 and C202, including an oversized individual carrier and refusal above
the new limit. Require one correlated retention commit on success and no
retained partial generation on refusal. Do not retry unknown settlement.
