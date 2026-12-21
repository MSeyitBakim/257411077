<script lang="ts">
  import type { Snippet } from 'svelte';
  let { tone = 'error', children }: { tone?: 'error' | 'info'; children: Snippet } = $props();
</script>

<div
  role={tone === 'error' ? 'alert' : 'status'}
  class="rounded-control border px-4 py-3 text-sm {tone === 'error'
    ? 'border-danger text-danger'
    : 'border-line text-muted'}"
>
  {@render children()}
</div>
