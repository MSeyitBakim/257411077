<script lang="ts" module>
  let counter = 0;
</script>

<script lang="ts">
  import type { Snippet } from 'svelte';
  import Icon from './Icon.svelte';
  import { btnIcon } from './ui';

  let {
    open = $bindable(false),
    title,
    children
  }: { open: boolean; title: string; children: Snippet } = $props();

  const titleId = `dialog-title-${++counter}`;
  let dialog: HTMLDialogElement | undefined = $state();

  // The native <dialog> provides the focus trap, Escape handling and inert background.
  $effect(() => {
    if (!dialog) return;
    if (open && !dialog.open) dialog.showModal();
    else if (!open && dialog.open) dialog.close();
  });
</script>

<dialog
  bind:this={dialog}
  aria-labelledby={titleId}
  onclose={() => (open = false)}
  onclick={(event) => {
    if (event.target === dialog) open = false;
  }}
  class="m-auto w-[min(32rem,calc(100vw-2rem))] rounded-control border border-line bg-surface p-0 text-ink shadow-lg backdrop:bg-black/40"
>
  {#if open}
    <div class="flex items-start justify-between border-b border-line px-5 py-4">
      <h2 id={titleId} class="font-display text-xl">{title}</h2>
      <button type="button" class={btnIcon} aria-label="Close dialog" onclick={() => (open = false)}>
        <Icon name="x" />
      </button>
    </div>
    <div class="px-5 py-4">{@render children()}</div>
  {/if}
</dialog>
