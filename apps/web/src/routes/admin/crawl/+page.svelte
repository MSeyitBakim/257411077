<script lang="ts">
  import { onMount } from 'svelte';
  import { api } from '$lib/api';
  import Alert from '$lib/components/Alert.svelte';
  import Pagination from '$lib/components/Pagination.svelte';
  import StatusBadge from '$lib/components/StatusBadge.svelte';
  import { btnPrimary, field, label } from '$lib/components/ui';
  import { createListState } from '$lib/features/admin/list.svelte';
  import { displayUrl, formatDate } from '$lib/utils/format';

  const list = createListState((p) => api.crawl.list(p));
  let url = $state('');
  let maxPages = $state(20);
  let maxDepth = $state(1);
  let starting = $state(false);
  let startError = $state('');

  onMount(() => list.load(1));

  // Poll only while something is active, and stop when leaving the page.
  const active = $derived(list.items.some((j) => j.status === 'queued' || j.status === 'running'));
  $effect(() => {
    if (!active) return;
    const timer = setInterval(() => list.load(), 5000);
    return () => clearInterval(timer);
  });

  async function start(event: SubmitEvent) {
    event.preventDefault();
    starting = true;
    startError = '';
    try {
      await api.crawl.start(url, maxPages, maxDepth);
      url = '';
      await list.load(1);
    } catch (e) {
      startError = e instanceof Error ? e.message : 'Could not start the crawl';
    } finally {
      starting = false;
    }
  }
</script>

<h1 class="mb-4 font-display text-2xl">Crawl jobs</h1>
<p class="mb-4 max-w-prose text-sm text-muted">
  Starting a crawl only queues it. Jobs are executed by the worker process
  (<code>python -m app.worker</code>); until it runs, jobs stay “queued”.
</p>

<form onsubmit={start} class="mb-8 grid items-end gap-4 sm:grid-cols-[1fr_7rem_7rem_auto]" novalidate>
  <div class="sm:col-span-1">
    <label for="c-url" class={label}>Start URL</label>
    <input id="c-url" class={field} type="url" bind:value={url} required placeholder="https://example.com" />
  </div>
  <div>
    <label for="c-pages" class={label}>Max pages</label>
    <input id="c-pages" class={field} type="number" min="1" max="500" bind:value={maxPages} />
  </div>
  <div>
    <label for="c-depth" class={label}>Max depth</label>
    <input id="c-depth" class={field} type="number" min="0" max="5" bind:value={maxDepth} />
  </div>
  <button type="submit" class={btnPrimary} disabled={starting}>{starting ? 'Queueing…' : 'Start crawl'}</button>
  {#if startError}<div class="sm:col-span-4"><Alert>{startError}</Alert></div>{/if}
</form>

{#if list.error}
  <Alert>{list.error} <button class="underline" onclick={() => list.load()}>Retry</button></Alert>
{:else if list.loading && list.items.length === 0}
  <p class="text-muted" role="status">Loading jobs…</p>
{:else if list.items.length === 0}
  <p class="text-muted">No crawl jobs yet.</p>
{:else}
  <div class="overflow-x-auto rounded-control border border-line bg-surface">
    <table class="w-full min-w-[48rem] text-left text-sm">
      <caption class="sr-only">Crawl jobs</caption>
      <thead class="border-b border-line text-muted">
        <tr>
          <th scope="col" class="px-4 py-3 font-medium">Seed</th>
          <th scope="col" class="px-4 py-3 font-medium">Status</th>
          <th scope="col" class="px-4 py-3 font-medium">Crawled</th>
          <th scope="col" class="px-4 py-3 font-medium">Failed</th>
          <th scope="col" class="px-4 py-3 font-medium">Pending</th>
          <th scope="col" class="px-4 py-3 font-medium">Created</th>
        </tr>
      </thead>
      <tbody class="divide-y divide-line">
        {#each list.items as job (job.id)}
          <tr>
            <th scope="row" class="max-w-xs px-4 py-3 font-normal">
              <span class="block truncate">{displayUrl(job.seed_url)}</span>
              {#if job.error}<span class="block truncate text-danger">{job.error}</span>{/if}
            </th>
            <td class="px-4 py-3"><StatusBadge status={job.status} /></td>
            <td class="px-4 py-3">{job.pages_crawled} / {job.max_pages}</td>
            <td class="px-4 py-3">{job.pages_failed}</td>
            <td class="px-4 py-3">{job.urls_pending + job.urls_in_progress}</td>
            <td class="px-4 py-3">{formatDate(job.created_at)}</td>
          </tr>
        {/each}
      </tbody>
    </table>
  </div>
  <div class="mt-4">
    <Pagination page={list.page} total={list.total} limit={list.limit} onchange={(p) => list.load(p)} />
  </div>
{/if}
