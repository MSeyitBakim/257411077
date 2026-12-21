<script lang="ts">
  import '../app.css';
  import type { Snippet } from 'svelte';
  let { children }: { children: Snippet } = $props();
</script>

<a
  href="#main"
  class="sr-only focus:not-sr-only focus:absolute focus:left-2 focus:top-2 focus:z-10 focus:rounded-control focus:bg-accent focus:px-3 focus:py-2 focus:text-accent-ink"
  >Skip to content</a
>
<div id="main" tabindex="-1" class="min-h-dvh outline-none">{@render children()}</div>
