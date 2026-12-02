<script lang="ts">
  import { Button, SqlEditor } from './lib/lib__shared';
  import type { Schema } from './lib/lib__shared';
  import type { Tab } from './app_actions';

  let { active, collapsed, workspaceReady, savedBusy, schema, toggle,
    savedLink, edit, action, formatActive, requestSave, saveView }: {
    active: Tab;
    collapsed: boolean;
    workspaceReady: boolean;
    savedBusy: boolean;
    schema: Schema;
    toggle: () => void;
    savedLink: (event: MouseEvent, id: string) => void;
    edit: (sql: string, cursor: number) => void;
    action: (kind: 'run' | 'check', cursor?: number) => unknown;
    formatActive: () => void;
    requestSave: () => void;
    saveView: () => unknown;
  } = $props();
</script>

<div class="panel-heading">
  <button class="editor-heading" type="button" aria-expanded={!collapsed}
    aria-controls={`query-editor-${active.id}`} onclick={toggle}>
    <span>Query editor</span>
    <span class="editor-heading-state">
      {collapsed ? 'Show editor' : 'Hide editor'}
    </span>
  </button>
  {#if active.saved}
    <span class="saved-reference">Saved:
      <a href={active.saved.saved_query_url}
        onclick={(event) =>
          savedLink(event, active.id)}>{active.saved.saved_query_id}</a>
    </span>
  {/if}
</div>
<div class="editor-content" id={`query-editor-${active.id}`}
  hidden={collapsed}>
  {#key active.id}
    <SqlEditor value={active.sql} cursor={active.cursor}
      disabled={!workspaceReady || active.busy} {schema} onchange={edit}
      onaction={(kind, cursor) => action(kind, cursor)} />
  {/key}
</div>
<div class="query-actions">
  <Button disabled={!workspaceReady || active.busy || savedBusy}
    onclick={() => action('run')}>Run <span class="shortcut">Cmd+Enter</span>
  </Button>
  <Button disabled={!workspaceReady || active.busy || savedBusy}
    onclick={() => action('check')}>Check
    <span class="shortcut">Shift+Cmd+Enter</span>
  </Button>
  <Button disabled={!workspaceReady || active.busy || savedBusy}
    onclick={formatActive}>Format</Button>
  <Button disabled={!workspaceReady || active.busy || savedBusy}
    onclick={requestSave}>Run &amp; Save</Button>
  <Button disabled={!workspaceReady || active.busy || savedBusy}
    onclick={() => saveView()}>Save View</Button>
</div>
{#if active.error}<p class="error" role="alert">{active.error}</p>{/if}
{#if active.saveError}<p class="error" role="alert">{active.saveError}</p>{/if}
