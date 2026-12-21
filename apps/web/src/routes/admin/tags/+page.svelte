<script lang="ts">
  import { onMount } from 'svelte';
  import { api } from '$lib/api';
  import Alert from '$lib/components/Alert.svelte';
  import ConfirmDialog from '$lib/components/ConfirmDialog.svelte';
  import Dialog from '$lib/components/Dialog.svelte';
  import Icon from '$lib/components/Icon.svelte';
  import Pagination from '$lib/components/Pagination.svelte';
  import { btn, btnIcon, btnPrimary, field, label } from '$lib/components/ui';
  import { createListState } from '$lib/features/admin/list.svelte';
  import type { Tag } from '$lib/types/api';

  const list = createListState((p) => api.tags.list(p));
  onMount(() => list.load(1));

  let formOpen = $state(false);
  let editing = $state<Tag | null>(null);
  let title = $state('');
  let saving = $state(false);
  let saveError = $state('');
  let confirmOpen = $state(false);
  let target = $state<Tag | null>(null);

  async function save(event: SubmitEvent) {
    event.preventDefault();
    saving = true;
    saveError = '';
    try {
      if (editing) await api.tags.rename(editing.id, title);
      else await api.tags.create(title);
      formOpen = false;
      await list.load();
    } catch (e) {
      saveError = e instanceof Error ? e.message : 'Save failed';
    } finally {
      saving = false;
    }
  }
</script>

<div class="mb-4 flex items-center justify-between gap-4">
  <h1 class="font-display text-2xl">Tags</h1>
  <button type="button" class={btnPrimary}
    onclick={() => { editing = null; title = ''; saveError = ''; formOpen = true; }}>
    <Icon name="plus" /> New tag
  </button>
</div>

{#if list.error}
  <Alert>{list.error} <button class="underline" onclick={() => list.load()}>Retry</button></Alert>
{:else if list.loading && list.items.length === 0}
  <p class="text-muted" role="status">Loading tags…</p>
{:else if list.items.length === 0}
  <p class="text-muted">No tags yet. Tags are created here or when you tag a site.</p>
{:else}
  <ul class="divide-y divide-line rounded-control border border-line bg-surface">
    {#each list.items as tag (tag.id)}
      <li class="flex items-center justify-between px-4 py-1">
        <span>{tag.title}</span>
        <span>
          <button type="button" class={btnIcon} aria-label="Rename {tag.title}"
            onclick={() => { editing = tag; title = tag.title; saveError = ''; formOpen = true; }}><Icon name="pencil" /></button>
          <button type="button" class={btnIcon} aria-label="Delete {tag.title}"
            onclick={() => { target = tag; confirmOpen = true; }}><Icon name="trash" /></button>
        </span>
      </li>
    {/each}
  </ul>
  <div class="mt-4">
    <Pagination page={list.page} total={list.total} limit={list.limit} onchange={(p) => list.load(p)} />
  </div>
{/if}

<Dialog bind:open={formOpen} title={editing ? 'Rename tag' : 'New tag'}>
  <form onsubmit={save} class="space-y-4" novalidate>
    {#if saveError}<Alert>{saveError}</Alert>{/if}
    <div>
      <label for="tag-title" class={label}>Title</label>
      <input id="tag-title" class={field} bind:value={title} required maxlength="50" />
    </div>
    <div class="flex justify-end gap-2">
      <button type="button" class={btn} onclick={() => (formOpen = false)}>Cancel</button>
      <button type="submit" class={btnPrimary} disabled={saving}>{saving ? 'Saving…' : 'Save'}</button>
    </div>
  </form>
</Dialog>

<ConfirmDialog
  bind:open={confirmOpen}
  title="Delete tag?"
  message="“{target?.title}” will be removed from every site that uses it."
  onconfirm={async () => {
    if (target) await api.tags.remove(target.id);
    await list.load();
  }}
/>
