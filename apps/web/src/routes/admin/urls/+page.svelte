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
  import type { PageRecord, Site } from '$lib/types/api';
  import { displayUrl, formatDate } from '$lib/utils/format';

  const list = createListState((p) => api.urls.list(p));
  let sites = $state<Site[]>([]);
  onMount(async () => {
    await list.load(1);
    try {
      sites = (await api.sites.list(1, 100)).items;
    } catch {
      /* the create form reports the missing site list itself */
    }
  });

  let formOpen = $state(false);
  let form = $state({ site_id: '', url: '', title: '', description: '', text: '' });
  let saving = $state(false);
  let saveError = $state<unknown>(null);
  let confirmOpen = $state(false);
  let target = $state<PageRecord | null>(null);

  async function save(event: SubmitEvent) {
    event.preventDefault();
    saving = true;
    saveError = null;
    try {
      await api.urls.create({ ...form, site_id: Number(form.site_id) });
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
  <h1 class="font-display text-2xl">Indexed URLs</h1>
  <button
    type="button"
    class={btnPrimary}
    onclick={() => { form = { site_id: sites[0] ? String(sites[0].id) : '', url: '', title: '', description: '', text: '' }; saveError = null; formOpen = true; }}
  >
    <Icon name="plus" /> Add URL
  </button>
</div>

{#if list.error}
  <Alert>{list.error} <button class="underline" onclick={() => list.load()}>Retry</button></Alert>
{:else if list.loading && list.items.length === 0}
  <p class="text-muted" role="status">Loading URLs…</p>
{:else if list.items.length === 0}
  <p class="text-muted">Nothing indexed yet. Add a URL manually or run a crawl.</p>
{:else}
  <div class="overflow-x-auto rounded-control border border-line bg-surface">
    <table class="w-full min-w-[44rem] text-left text-sm">
      <caption class="sr-only">Indexed URLs</caption>
      <thead class="border-b border-line text-muted">
        <tr>
          <th scope="col" class="px-4 py-3 font-medium">Page</th>
          <th scope="col" class="px-4 py-3 font-medium">Terms</th>
          <th scope="col" class="px-4 py-3 font-medium">Crawled</th>
          <th scope="col" class="px-4 py-3 text-right font-medium">Actions</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-line">
        {#each list.items as page (page.id)}
          <tr>
            <th scope="row" class="max-w-md px-4 py-3 font-normal">
              <span class="block truncate font-medium">{page.title || '(untitled)'}</span>
              <span class="block truncate text-muted">{displayUrl(page.url)}</span>
            </th>
            <td class="px-4 py-3">{page.doc_length}</td>
            <td class="px-4 py-3">{formatDate(page.crawled_at)}</td>
            <td class="px-4 py-1 text-right">
              <button type="button" class={btnIcon} aria-label="Delete {page.title || page.url}"
                onclick={() => { target = page; confirmOpen = true; }}><Icon name="trash" /></button>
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

<Dialog bind:open={formOpen} title="Add URL">
  <form onsubmit={save} class="space-y-4" novalidate>
    {#if saveError}<Alert>{saveError instanceof Error ? saveError.message : 'Save failed'}</Alert>{/if}
    <div>
      <label for="u-site" class={label}>Site</label>
      <select id="u-site" class={field} bind:value={form.site_id} required>
        {#each sites as site (site.id)}<option value={String(site.id)}>{site.title} ({site.base_domain})</option>{/each}
      </select>
      {#if sites.length === 0}<p class="mt-1 text-sm text-muted">Create a site first.</p>{/if}
    </div>
    <div>
      <label for="u-url" class={label}>URL</label>
      <input id="u-url" class={field} type="url" bind:value={form.url} required placeholder="https://example.com/page" />
      <p class="mt-1 text-sm text-danger">{fieldError(saveError, 'url') ?? ''}</p>
    </div>
    <div>
      <label for="u-title" class={label}>Title</label>
      <input id="u-title" class={field} bind:value={form.title} maxlength="300" />
    </div>
    <div>
      <label for="u-desc" class={label}>Description</label>
      <input id="u-desc" class={field} bind:value={form.description} maxlength="500" />
    </div>
    <div>
      <label for="u-text" class={label}>Content</label>
      <textarea id="u-text" class="{field} py-2" rows="5" bind:value={form.text}></textarea>
    </div>
    <div class="flex justify-end gap-2">
      <button type="button" class={btn} onclick={() => (formOpen = false)}>Cancel</button>
      <button type="submit" class={btnPrimary} disabled={saving || sites.length === 0}>{saving ? 'Saving…' : 'Save'}</button>
    </div>
  </form>
</Dialog>

<ConfirmDialog
  bind:open={confirmOpen}
  title="Remove URL from index?"
  message="“{target?.title || target?.url}” will no longer appear in search results."
  confirmLabel="Remove"
  onconfirm={async () => {
    if (target) await api.urls.remove(target.id);
    await list.load();
  }}
/>
