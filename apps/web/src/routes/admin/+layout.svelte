<script lang="ts">
  import { page } from '$app/state';
  import type { Snippet } from 'svelte';

  let { children }: { children: Snippet } = $props();
  const links = [
    { href: '/admin/sites', label: 'Sites' },
    { href: '/admin/urls', label: 'URLs' },
    { href: '/admin/tags', label: 'Tags' },
    { href: '/admin/crawl', label: 'Crawl jobs' }
  ];
</script>

<svelte:head><title>Manage · Lookup</title></svelte:head>
<header class="border-b border-line bg-surface">
  <div class="mx-auto flex max-w-6xl flex-wrap items-center gap-x-6 gap-y-2 px-4 py-3">
    <a href="/" class="font-display text-xl">Lookup</a>
    <nav aria-label="Administration" class="-mx-2 flex flex-wrap">
      {#each links as link (link.href)}
        <a
          href={link.href}
          class="rounded-control px-3 py-2 text-sm hover:bg-paper"
          aria-current={page.url.pathname.startsWith(link.href) ? 'page' : undefined}
          class:font-semibold={page.url.pathname.startsWith(link.href)}
          class:underline={page.url.pathname.startsWith(link.href)}
          class:underline-offset-8={page.url.pathname.startsWith(link.href)}>{link.label}</a
        >
      {/each}
    </nav>
  </div>
</header>
<main class="mx-auto max-w-6xl px-4 py-6">{@render children()}</main>
