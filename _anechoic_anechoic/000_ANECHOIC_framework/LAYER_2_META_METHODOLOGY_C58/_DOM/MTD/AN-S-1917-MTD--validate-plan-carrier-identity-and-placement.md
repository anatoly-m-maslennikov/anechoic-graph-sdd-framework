---
atom_family: SPEC
atom_id: AN-S-1917
container:
  component: C58
tier: 4
context:
  lens: DOM/MTD
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1917@33
state:
  status: active
  version: 34
  updated_at: '2026-12-01T17:43:10+00:00'
---
## Summary
Validate Plan Carrier identity **and** placement

## Claim

Check planning Ticket identity, placement, and containment under AN-S-5255 and AN-S-1604.

- Read the ID, Status, Version, and Container from the Ticket. A companion folder shares the Carrier basename and holds the descendants. Moving a Carrier preserves the declared containment and historical revisions.
- Check each filename and destination, including the derived Draft or Archive marker and Summary slug. Report a mismatch and keep the Ticket indexed under its declared Container.
- When a Current Task becomes Done or Canceled, check that its
  unfinished Current descendant Tasks at every depth become Canceled.
  Verify that Complete descendants keep their Statuses, Draft and
  Archived descendants remain intact, and referenced Tickets outside
  the containment tree retain their Statuses.
- Check that changing Label or placement preserves the Ticket ID and its intended work. Verify the Definition of Done against its own evidence under AN-S-2306.
