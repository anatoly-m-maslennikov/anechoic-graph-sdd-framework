import type { Route } from '@playwright/test';
import { toolReply } from './tool_rest_fixture';

export function refuseRebuild(route: Route) {
  const message = 'Rebuild refused by fixture';
  return route.fulfill({ json: {
    error: { code: 'rebuild_failed', message, scope: 'tool',
      tool_result: { outcome: 'failed', diagnostics: [`rebuild_failed: ${message}`] } },
    project: toolReply(route, null).project,
  } });
}

