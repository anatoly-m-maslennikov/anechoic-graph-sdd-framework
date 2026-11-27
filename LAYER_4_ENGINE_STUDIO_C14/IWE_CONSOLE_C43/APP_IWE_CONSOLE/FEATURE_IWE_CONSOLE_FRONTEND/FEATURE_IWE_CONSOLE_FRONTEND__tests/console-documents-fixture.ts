import type { Page } from '@playwright/test';
import { graphQueryResponse } from './console-graph-mock';
import { matchesToolPath, toolReply, toolRequest } from './tool_rest_fixture';

export async function mockDocuments(page: Page, graph = false, refs =
  ['AN-S-1', 'AN-S-1@1']) {
  const requests: string[] = [];
  const run = { status: 'success', query_id: 'q1', revision: 1 };
  const views = [{ id: 'v1', name: 'Source', sql:
    `SELECT reference FROM atoms${graph ? ' VIEW GRAPH' : ''}`, cursor_position: 0, revision: 1, result: run }];
  const selected = { active: 'v1' };
  const state = () => ({ project_name: 'Fixture', workspace_id: 'test', active_view_id: selected.active, views });
  const result = () => ({ query_id: 'q1', columns: [{ name: 'ref', type: 'VARCHAR', has_values: true }],
    rows: refs.map((ref) => [ref]), row_count: refs.length, offset: 0, page_size: 100, has_more: false });
  await routeDocuments(page, refs, requests, views, run, selected, state, result);
  return requests;
}

async function routeDocuments(
  page: Page, refs: string[], requests: string[],
  views: { id: string; name: string; sql: string; cursor_position: number;
    revision: number; result: { status: string; query_id: string;
      revision: number } }[],
  run: { status: string; query_id: string; revision: number },
  selected: { active: string }, state: () => object, result: () => object,
) {
  await page.route(matchesToolPath, async (route) => {
    if (route.request().method() !== 'POST') return route.fallback();
    const { name, arguments: args } = toolRequest(route);
    let value: unknown;
    switch (name) {
      case 'query_run': value = graphQueryResponse(args.sql as string); break;
      case 'query_schema': value = { tables: [] }; break;
      case 'iwe_console_status': value = { mode: 'unavailable' }; break;
      case 'query_saved_list': case 'query_log_list': value = { items: [] }; break;
      case 'workspace_get': case 'workspace_open': value = state(); break;
      case 'view_fetch': {
        value = documentGrid(result(), refs, args.grid);
        break;
      }
      case 'view_focus': selected.active = args.view_id as string; value = state(); break;
      case 'view_create':
        selected.active = `v${views.length + 1}`;
        views.push({ id: selected.active, name: args.name as string, sql: '',
          cursor_position: 0, revision: 1, result: run });
        value = { ...state(), view_id: selected.active }; break;
      case 'view_update': {
        const view = views.find((item) => item.id === args.view_id)!;
        view.sql = args.sql as string; view.revision++; value = view; break;
      }
      case 'view_run': value = { ...run,
        revision: views.find((item) => item.id === args.view_id)!.revision }; break;
      case 'iwe_console_atom_document': {
        const ref = args.ref_id as string; requests.push(ref);
        value = documentResponse(ref); break;
      }
      default: return route.fallback();
    }
    await route.fulfill({ json: toolReply(route, value) });
  });
}

function documentGrid(result: object, refs: string[], input: unknown) {
  const grid = input as { group_by?: unknown } | undefined;
  return { ...result, ...(Boolean(grid?.group_by) &&
    { groups: refs.map((ref) => ({ value: ref, count: 1 })) }) };
}

function documentResponse(ref: string) {
  return { ref_id: 'AN-S-1', exact_ref: ref.includes('@') ?
    ref : 'AN-S-1@2', version: ref.includes('@') ? 1 : 2,
        status: 'Current', filename: ref.includes('@') ?
          'AN-S-1@1.md' : 'AN-S-1.md', body: 'Body AN-S-2',
        history: ref.includes('@') ? [] : [
          { ref_id: 'AN-S-1@1', version: 1, status:
            'Archived', filename: 'AN-S-1@1.md' },
          { ref_id: 'AN-S-1@3-ready', version: 3, status:
            'Ready', filename: 'AN-S-1@3-ready.md' },
          { ref_id: 'AN-S-1@4-draft', version: 4, status:
            'Draft', filename: 'AN-S-1@4-draft.md' },
        ], relations: [{ type: 'USES', ref_id: 'AN-S-2',
          direction: 'outgoing', derived: false }],
        contained: [{ ref_id: 'AN-T-5', filename: 'AN-T-5.md' }] };
}
