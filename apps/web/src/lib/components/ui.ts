/** Shared class variants so buttons and fields look and behave the same everywhere. */
const base =
  'inline-flex min-h-10 items-center justify-center gap-2 rounded-control px-4 text-sm font-medium transition-colors disabled:cursor-not-allowed disabled:opacity-60';
export const btn = `${base} border border-line bg-surface text-ink hover:bg-paper`;
export const btnPrimary = `${base} bg-accent text-accent-ink hover:opacity-90`;
export const btnDanger = `${base} bg-danger text-paper hover:opacity-90`;
export const btnIcon =
  'inline-flex size-10 items-center justify-center rounded-control text-muted hover:bg-paper hover:text-ink';
export const field =
  'min-h-10 w-full rounded-control border border-line bg-surface px-3 text-base text-ink placeholder:text-muted';
export const label = 'mb-1 block text-sm font-medium';
