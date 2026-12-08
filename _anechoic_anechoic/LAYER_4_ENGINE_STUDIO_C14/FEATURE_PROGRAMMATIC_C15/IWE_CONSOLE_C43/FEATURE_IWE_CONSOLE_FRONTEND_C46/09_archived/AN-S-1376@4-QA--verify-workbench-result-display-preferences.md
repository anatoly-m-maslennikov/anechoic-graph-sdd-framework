---
atom_family: SPEC
atom_id: AN-S-1376
container:
  component: C46
tier: 5
context:
  viewpoint: QA
state:
  status: archived
  version: 4
  updated_at: 2026-11-09 00:09:26 +0400
---

## Summary

Verify Workbench result-display preferences

## Claim scope

The Workbench frontend's result sizing and content presentation remain user-controlled, persisted, and query-stable.

## Claim

In a fresh browser context, verify Theme = System, Interface text zoom = 100%, Content text zoom = 100% and whole-Interface zoom = 100%, alongside the specified embedded/standalone density defaults.

### Prose Claim

A real-browser evaluation **must**:

- begin with a query result large enough to exercise paging and a value longer than 150 Unicode characters. With no saved preference, Results show Adaptive row sizing and Limited content up to N=150; the retained Fixed value is 100 and its numeric field is not shown until Fixed is selected.
- switch Settings to Fixed, confirm the retained 100-row value is shown, enter a positive integer page size within 1..1000, reload, and confirm the selected value and displayed page size persist. Values outside the existing 1..1000 page-size boundary are rejected without changing the previous valid choice; returning to Adaptive hides the Fixed numeric field.
- switch to Adaptive and confirm the visible Results fit the available area. Resize the browser and change Interface text zoom, Content text zoom, whole-Interface zoom and Density; the displayed page size adapts without losing the current query result.
- navigate to another page after a display-only change and confirm the existing query_id/page flow is reused and SQL is not run again.
- use the inline ResultsTable header control to switch between Limited and Full, reload, and confirm the preference persists. Limited mode accepts any positive integer N (150 by default) and displays exactly the first N Unicode characters; the N field is hidden when Full is selected, while the complete returned value remains unchanged for the query/MCP result.
- exercise the same result-display actions from Settings, the ResultsTable header and the command palette, confirming they produce one consistent persisted preference rather than divergent controls.
- switch to Dark theme and confirm Tabulator headers, cells, borders and hover/focus/selected states remain readable; result names stay prominent and SQL types/formats remain smaller and pale.
- confirm the result grid is read-only with no cell or row editor. Its context menu exposes only Cell Copy value, Cell Show full value, Row Copy row, Column Sort ascending, Column Sort descending, Group by, Filter and Clear filter; these actions preserve the full result and do not rerun the current View query.
- verify Content cells and full-value views render each source newline as a visible line break with pre-wrap presentation, without requiring a blank line or collapsing a single newline into a space.

- open a View with an already-cached result, let Adaptive sizing fetch its page, then resize, change the grid and leave or rebuild the result. Capture uncaught browser errors throughout these actions; no delayed grid callback may update a destroyed instance.

The evaluation passes only when the browser-visible behavior meets every case and no presentation change causes a new SQL execution or an uncaught browser exception.
