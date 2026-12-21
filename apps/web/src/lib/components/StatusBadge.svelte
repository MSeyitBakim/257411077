<script lang="ts">
  let { status }: { status: string } = $props();
  const tones: Record<string, string> = {
    queued: 'text-muted',
    running: 'text-warn',
    completed: 'text-ok',
    failed: 'text-danger'
  };
</script>

<!-- Text label plus a dot: status is never conveyed by colour alone. -->
<span class="inline-flex items-center gap-2 text-sm font-medium {tones[status] ?? 'text-muted'}">
  <span class="size-2 rounded-full bg-current" aria-hidden="true"></span>{status}
</span>
