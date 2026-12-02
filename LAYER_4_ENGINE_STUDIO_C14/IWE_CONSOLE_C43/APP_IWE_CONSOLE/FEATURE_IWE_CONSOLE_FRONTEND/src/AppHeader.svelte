<script lang="ts">
  import { SyncStatus } from './lib/lib__shared';
  import type { SourceSyncStatus } from './lib/lib__shared';

  let { projectName, syncStatus, view, showUtility }: {
    projectName: string;
    syncStatus: SourceSyncStatus;
    view: 'settings' | 'saved' | 'diagnostics' | 'view';
    showUtility: (next: 'settings' | 'saved' | 'diagnostics') => void;
  } = $props();
</script>

<header class="app-header">
  <span class="brand-mark">CA</span><span class="app-name">IWE Console</span>
  {#if projectName}
    <span class="project-label">Project: {projectName}</span>
  {/if}
  <div class="header-right">
    <SyncStatus status={syncStatus} />
    <div class="header-utilities" role="tablist"
      aria-label="IWE Console views">
      <button class:active={view === 'settings'} type="button" role="tab"
        aria-selected={view === 'settings'}
        onclick={() => showUtility('settings')}>Settings</button>
      <button class:active={view === 'saved'} type="button" role="tab"
        aria-label="Bookmarks and saved Views"
        title="Bookmarks and saved Views"
        aria-selected={view === 'saved'}
        onclick={() => showUtility('saved')}>Saved</button>
      <button class:active={view === 'diagnostics'} type="button" role="tab"
        aria-selected={view === 'diagnostics'}
        onclick={() => showUtility('diagnostics')}>Diagnostics</button>
    </div>
  </div>
</header>
