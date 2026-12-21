<script lang="ts">
  import { onMount } from 'svelte';
  import { api } from '$lib/api';
  import Alert from '$lib/components/Alert.svelte';
  import ConfirmDialog from '$lib/components/ConfirmDialog.svelte';
  import Dialog from '$lib/components/Dialog.svelte';
  import Icon from '$lib/components/Icon.svelte';
  import Pagination from '$lib/components/Pagination.svelte';
  import { btn, btnIcon, btnPrimary, field, label } from '$lib/components/ui';
  import { createListState, fieldError } from '$lib/features/admin/list.svelte';
  import type { Site } from '$lib/types/api';

  const list = createListState((p) => api.sites.list(p));
  onMount(() => list.load(1));

  let formOpen = $state(false);
  let editing = $state<Site | null>(null);
  let confirmOpen = $state(false);
  let target = $state<Site | null>(null);
  let form = $state({ title: '', main_url: '', description: '', tags: '' });
  let saving = $state(false);
  let saveError = $state<unknown>(null);

  function openForm(site: Site | null) {
    editing = site;
    form = {
      title: site?.title ?? '',
      main_url: site?.main_url ?? '',
      description: site?.description ?? '',
      tags: site?.tags.join(', ') ?? ''
    };
    saveError = null;
    formOpen = true;
  }

  async function save(event: SubmitEvent) {
    event.preventDefault();
    saving = true;
    saveError = null;
    const body = {
      title: form.title,
      main_url: form.main_url,
      description: form.description,
      tags: form.tags.split(',').map((t) => t.trim()).filter(Boolean)
    };
    try {
      if (editing) await api.sites.update(editing.id, body);
      else await api.sites.create(body);
      formOpen = false;
      await list.load();
    } catch (e) {
      saveError = e;
    } finally {
      saving = false;
    }
  }
</script>

<div class="mb-4 flex items-center justify-between gap-4">
  <h1 class="font-display text-2xl">Sites</h1>
  <button type="button" class={btnPrimary} onclick={() => openForm(null)}>
    <Icon name="plus" /> New site
  </button>
</div>

{#if list.error}
  <Alert>{list.error} <button class="underline" onclick={() => list.load()}>Retry</button></Alert>
{:else if list.loading && list.items.length === 0}
  <p class="text-muted" role="status">Loading sites…</p>
{:else if list.items.length === 0}
  <p class="text-muted">No sites yet. Add one, or start a crawl to create sites automatically.</p>
{:else}
  <div class="overflow-x-auto rounded-control border border-line bg-surface">
    <table class="w-full min-w-[40rem] text-left text-sm">
      <caption class="sr-only">Registered sites</caption>
      <thead class="border-b border-line text-muted">
        <tr>
          <th scope="col" class="px-4 py-3 font-medium">Title</th>
          <th scope="col" class="px-4 py-3 font-medium">Domain</th>
          <th scope="col" class="px-4 py-3 font-medium">Tags</th>
          <th scope="col" class="px-4 py-3 text-right font-medium">Actions</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-line">
        {#each list.items as site (site.id)}
          <tr>
            <th scope="row" class="px-4 py-3 font-medium">{site.title}</th>
            <td class="px-4 py-3">{site.base_domain}</td>
            <td class="px-4 py-3">{site.tags.join(', ') || '—'}</td>
            <td class="px-4 py-1 text-right">
              <button type="button" class={btnIcon} aria-label="Edit {site.title}" onclick={() => openForm(site)}>
                <Icon name="pencil" />
              </button>
              <button
                type="button"
                class={btnIcon}
                aria-label="Delete {site.title}"
                onclick={() => { target = site; confirmOpen = true; }}
              >
                <Icon name="trash" />
              </button>
            </td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>
  <div class="mt-4">
    <Pagination page={list.page} total={list.total} limit={list.limit} onchange={(p) => list.load(p)} />
  </div>
{/if}

<Dialog bind:open={formOpen} title={editing ? 'Edit site' : 'New site'}>
  <form onsubmit={save} class="space-y-4" novalidate>
    {#if saveError && !fieldError(saveError, 'title') && !fieldError(saveError, 'main_url')}
      <Alert>{saveError instanceof Error ? saveError.message : 'Save failed'}</Alert>
    {/if}
    <div>
      <label for="site-title" class={label}>Title</label>
      <input id="site-title" class={field} bind:value={form.title} required maxlength="200"
        aria-invalid={fieldError(saveError, 'title') ? 'true' : undefined} aria-describedby="site-title-err" />
      <p id="site-title-err" class="mt-1 text-sm text-danger">{fieldError(saveError, 'title') ?? ''}</p>
    </div>
    <div>
      <label for="site-url" class={label}>Main URL</label>
      <input id="site-url" class={field} type="url" bind:value={form.main_url} required placeholder="https://example.com"
        aria-invalid={fieldError(saveError, 'main_url') ? 'true' : undefined} aria-describedby="site-url-err" />
      <p id="site-url-err" class="mt-1 text-sm text-danger">{fieldError(saveError, 'main_url') ?? ''}</p>
    </div>
    <div>
      <label for="site-desc" class={label}>Description</label>
      <textarea id="site-desc" class="{field} py-2" rows="3" bind:value={form.description} maxlength="2000"></textarea>
    </div>
    <div>
      <label for="site-tags" class={label}>Tags</label>
      <input id="site-tags" class={field} bind:value={form.tags} aria-describedby="site-tags-hint" />
      <p id="site-tags-hint" class="mt-1 text-sm text-muted">Separate tags with commas.</p>
    </div>
    <div class="flex justify-end gap-2">
      <button type="button" class={btn} onclick={() => (formOpen = false)}>Cancel</button>
      <button type="submit" class={btnPrimary} disabled={saving}>{saving ? 'Saving…' : 'Save'}</button>
    </div>
  </form>
</Dialog>

<ConfirmDialog
  bind:open={confirmOpen}
  title="Delete site?"
  message="This also deletes every indexed page belonging to “{target?.title}”. This cannot be undone."
  onconfirm={async () => {
    if (target) await api.sites.remove(target.id);
    await list.load();
  }}
/>
