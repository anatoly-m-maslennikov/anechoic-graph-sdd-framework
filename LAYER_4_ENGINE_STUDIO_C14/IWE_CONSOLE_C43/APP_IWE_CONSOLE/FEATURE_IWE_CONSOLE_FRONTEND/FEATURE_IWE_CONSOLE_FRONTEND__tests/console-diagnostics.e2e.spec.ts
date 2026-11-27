import { expect, test } from '@playwright/test';
import { matchesToolPath, toolReply, toolRequest } from './tool_rest_fixture';
import { refuseRebuild } from './console-diagnostics-fixture';

test('diagnostics displays health and reports both rebuild outcomes',
  async ({ page }) => {
  const targets: string[] = [];
  const statusRequests: Record<string, unknown>[] = [];
  let unhealthy = false;
  const workspace = { workspace_id: 'test', project_name: 'Fixture', active_view_id: 'v1', views: [{ id: 'v1', name: 'View 1', sql: 'SELECT 1', cursor_position: 0, revision: 1 }] };
  await page.route(matchesToolPath, async (route) => {
    if (route.request().method() !== 'POST') return route.fallback();
    const { name, arguments: args } = toolRequest(route);
    let value: unknown;
    switch (name) {
      case 'iwe_console_status':
        statusRequests.push(args);
        value = unhealthy
          ? { mode: 'unavailable', health: { state: 'degraded' }, last_synced_at: null, archive: { state: 'failed' }, ingestion_issues: [{ atom_ref: 'AN-S-1', message: 'Bad source' }] }
          : { mode: 'live_index', health: { state: 'ready' }, last_synced_at: '2026-01-01T00:00:00Z', archive: { state: 'ready' }, ingestion_issues: [] };
        break;
      case 'query_rebuild':
        targets.push(args.target as string);
        if (args.target === 'all') return refuseRebuild(route);
        unhealthy = true; value = { outcome: 'completed' }; break;
      case 'workspace_open': case 'workspace_get': value = workspace; break;
      case 'query_schema': value = { tables: [] }; break;
      case 'query_saved_list': case 'query_log_list': value = { items: [] };
      break;
      default: return route.fallback();
    }
    return route.fulfill({ json: toolReply(route, value) });
  });
  await page.goto(process.env.WORKBENCH_E2E_URL!);
  await page.getByRole('tab', { name: 'Diagnostics' }).click();
  const panel = page.getByRole('region', { name: 'Diagnostics' });
  await expectHealthy(panel, statusRequests);
  await panel.getByRole('button', { name: 'Rebuild Realization Graph' }).click();
  await expect(panel.getByRole('status')).toHaveText('Realization Graph rebuild complete.');
  await expect(panel).toContainText('Unavailable');
  await expect(panel).toContainText('Unhealthy');
  await expect(panel).toContainText('failed');
  await panel.getByText('Ingestion issues', { exact: true }).last().click();
  await expect(panel).toContainText('Bad source');
  await expect(panel.getByRole('button', { name: 'AN-S-1' })).toBeVisible();
  await panel.getByRole('button', { name: 'Rebuild Project database from source' }).click();
  await expect(panel.getByRole('alert')).toHaveText('Rebuild refused by fixture');
  expect(targets).toEqual(['realization_graph', 'all']);
});


async function expectHealthy(panel: import('@playwright/test').Locator,
  statusRequests: Record<string, unknown>[]) {
  await expect(panel).toContainText('Available');
  await expect(panel).toContainText('Healthy');
  expect(statusRequests).toContainEqual({ include_health: true });
  await expect(panel).toContainText('2026-01-01T00:00:00Z');
  await expect(panel).toContainText('ready');
}
