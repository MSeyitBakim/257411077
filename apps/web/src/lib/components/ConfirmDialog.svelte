<script lang="ts">
  import Alert from './Alert.svelte';
  import Dialog from './Dialog.svelte';
  import { btn, btnDanger } from './ui';

  let {
    open = $bindable(false),
    title,
    message,
    confirmLabel = 'Delete',
    onconfirm
  }: {
    open: boolean;
    title: string;
    message: string;
    confirmLabel?: string;
    onconfirm: () => Promise<void>;
  } = $props();

  let busy = $state(false);
  let error = $state('');

  async function confirm() {
    busy = true;
    error = '';
    try {
      await onconfirm();
      open = false;
    } catch (e) {
      error = e instanceof Error ? e.message : 'Something went wrong';
    } finally {
      busy = false;
    }
  }
</script>

<Dialog bind:open {title}>
  <p class="mb-4 text-sm">{message}</p>
  {#if error}<div class="mb-4"><Alert>{error}</Alert></div>{/if}
  <div class="flex justify-end gap-2">
    <button type="button" class={btn} onclick={() => (open = false)}>Cancel</button>
    <button type="button" class={btnDanger} disabled={busy} onclick={confirm}>
      {busy ? 'Working…' : confirmLabel}
    </button>
  </div>
</Dialog>
