<script lang="ts">
  import { pageWindow, totalPages } from '$lib/utils/pagination';
  import { btn } from './ui';

  let {
    page,
    total,
    limit,
    onchange,
    href
  }: {
    page: number;
    total: number;
    limit: number;
    /** Button mode: called with the target page. */
    onchange?: (page: number) => void;
    /** Link mode: builds the URL of a page (used by the search page so back/forward work). */
    href?: (page: number) => string;
  } = $props();

  const last = $derived(totalPages(total, limit));
  const items = $derived(pageWindow(page, last));
</script>

{#snippet control(label: string, target: number, disabled: boolean, current: boolean, text: string)}
  {#if href}
    <a
      href={disabled ? undefined : href(target)}
      class="{btn} min-w-10 px-3"
      class:font-bold={current}
      class:pointer-events-none={disabled}
      class:opacity-60={disabled}
      aria-label={label}
      aria-disabled={disabled || undefined}
      aria-current={current ? 'page' : undefined}>{text}</a
    >
  {:else}
    <button
      type="button"
      class="{btn} min-w-10 px-3"
      class:font-bold={current}
      {disabled}
      aria-label={label}
      aria-current={current ? 'page' : undefined}
      onclick={() => onchange?.(target)}>{text}</button
    >
  {/if}
{/snippet}

{#if last > 1}
  <nav aria-label="Pagination" class="flex flex-wrap items-center gap-1">
    {@render control('Previous page', page - 1, page <= 1, false, 'Previous')}
    {#each items as p, i (i)}
      {#if p === null}
        <span class="px-1 text-muted" aria-hidden="true">…</span>
      {:else}
        {@render control(`Page ${p}`, p, false, p === page, String(p))}
      {/if}
    {/each}
    {@render control('Next page', page + 1, page >= last, false, 'Next')}
  </nav>
{/if}
