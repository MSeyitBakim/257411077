<script lang="ts">
  import { goto } from '$app/navigation';
  import { navigating } from '$app/state';
  import Alert from '$lib/components/Alert.svelte';
  import Icon from '$lib/components/Icon.svelte';
  import Pagination from '$lib/components/Pagination.svelte';
  import { btnPrimary, field } from '$lib/components/ui';
  import { displayUrl, safeHref } from '$lib/utils/format';
  import type { PageData } from './$types';

  let { data }: { data: PageData } = $props();
  let query = $state(data.q);
  $effect(() => {
    query = data.q;
  });

  const searching = $derived(navigating.to !== null);
  const compact = $derived(Boolean(data.q));

  function submit(event: SubmitEvent) {
    event.preventDefault();
    const q = query.trim();
    if (q) goto(`/?q=${encodeURIComponent(q)}`, { keepFocus: true });
  }
  const pageHref = (p: number) => `/?q=${encodeURIComponent(data.q)}&page=${p}`;
</script>

<svelte:head><title>{data.q ? `${data.q} · Lookup` : 'Lookup'}</title></svelte:head>

<header class="mx-auto flex max-w-3xl flex-col px-4 {compact ? 'pt-6' : 'pt-[18vh]'}">
  <div class="flex items-baseline justify-between">
    <a href="/" class="font-display text-3xl tracking-tight">Lookup</a>
    <a href="/admin/sites" class="text-sm text-muted underline-offset-4 hover:underline">Manage</a>
  </div>
  <form role="search" onsubmit={submit} class="mt-5 flex gap-2">
    <label for="q" class="sr-only">Search</label>
    <input
      id="q"
      name="q"
      type="search"
      class="{field} min-h-12 text-lg"
      placeholder="Search the index"
      autocomplete="off"
      maxlength="200"
      bind:value={query}
    />
    <button type="submit" class="{btnPrimary} min-h-12 px-5" disabled={searching}>
      <Icon name={searching ? 'loader' : 'search'} />
      <span>{searching ? 'Searching' : 'Search'}</span>
    </button>
  </form>
</header>

<main class="mx-auto max-w-3xl px-4 pb-16 pt-6" aria-busy={searching}>
  {#if data.error}
    <Alert>{data.error}</Alert>
  {:else if data.result && data.result.items.length > 0}
    <p class="mb-4 text-sm text-muted" role="status">
      {data.result.total}
      {data.result.total === 1 ? 'result' : 'results'} for “{data.q}”
    </p>
    <ol class="space-y-6">
      {#each data.result.items as item (item.url)}
        <li>
          <p class="text-sm text-muted">
            {item.site.base_domain}
            {#if item.site.tags.length}· {item.site.tags.join(', ')}{/if}
          </p>
          <h2 class="text-xl leading-snug">
            {#if safeHref(item.url)}
              <a
                href={safeHref(item.url)}
                rel="noopener noreferrer"
                class="text-accent underline-offset-4 hover:underline">{item.title || item.url}</a
              >
            {:else}
              {item.title || item.url}
            {/if}
          </h2>
          <p class="truncate text-sm text-muted">{displayUrl(item.url)}</p>
          {#if item.snippet}<p class="mt-1">{item.snippet}</p>{/if}
        </li>
      {/each}
    </ol>
    <div class="mt-10">
      <Pagination page={data.result.page} total={data.result.total} limit={data.result.limit} href={pageHref} />
    </div>
  {:else if data.result}
    <div role="status">
      <p class="text-lg">No results for “{data.q}”.</p>
      <ul class="mt-2 list-disc pl-5 text-muted">
        <li>Check the spelling, or try fewer or more general words.</li>
        <li>Common words such as “the” or “ve” are ignored.</li>
      </ul>
    </div>
  {:else}
    <p class="text-center text-muted">Type a few words to search the indexed pages.</p>
  {/if}
</main>
