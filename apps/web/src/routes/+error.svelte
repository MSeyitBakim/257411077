<script lang="ts">
  import { page } from '$app/state';
</script>

<svelte:head><title>{page.status} · Lookup</title></svelte:head>
<main class="mx-auto max-w-xl px-4 py-24 text-center">
  <h1 class="font-display text-4xl">{page.status}</h1>
  <p class="mt-3 text-muted">{page.error?.message ?? 'Something went wrong.'}</p>
  <a href="/" class="mt-6 inline-block underline underline-offset-4">Back to search</a>
</main>
