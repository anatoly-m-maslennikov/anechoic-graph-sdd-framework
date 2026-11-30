import { defineConfig } from '@playwright/test';
import { browserTimeout, browserDeadlinesEnabled } from './unit/support/support__shared';

const baseURL = process.env.WORKBENCH_E2E_URL;

if (!baseURL) throw new Error(
  'WORKBENCH_E2E_URL is required for Workbench browser E2E tests.');

const projectTests = [
  '**/lifecycle/**/*.e2e.spec.ts',
  '**/navigation/standalone-url.e2e.spec.ts',
];

export default defineConfig({
  testDir: '.',
  testMatch: '**/*.e2e.spec.ts',
  outputDir: '../../../../../../.anechoic_tmp/workbench/browser-results',
  timeout: browserTimeout(120_000),
  expect: { timeout: browserTimeout(5_000) },
  workers: 1,
  retries: 0,
  projects: [
    { name: 'workspaces', testIgnore: projectTests },
    { name: 'project', testMatch: projectTests },
  ],
  use: {
    baseURL,
    browserName: 'chromium',
    channel: 'chromium',
    actionTimeout: 0,
    navigationTimeout: 0,
    launchOptions: { timeout: browserDeadlinesEnabled ? undefined : 0 },
  },
});
