import { ApiError } from '$lib/api/client';
import type { Page } from '$lib/types/api';

/** Loading/error/pagination state shared by every admin list. Always reflects real API data. */
export function createListState<T>(fetcher: (page: number) => Promise<Page<T>>) {
  let items = $state<T[]>([]);
  let total = $state(0);
  let page = $state(1);
  let limit = $state(20);
  let loading = $state(true);
  let error = $state('');

  async function load(target = page) {
    loading = true;
    error = '';
    try {
      const result = await fetcher(target);
      // Deleting the last row of the last page leaves it empty: step back one page.
      if (result.items.length === 0 && target > 1 && result.total > 0) return load(target - 1);
      items = result.items;
      total = result.total;
      limit = result.limit;
      page = result.page;
    } catch (e) {
      error = e instanceof Error ? e.message : 'Failed to load data';
    } finally {
      loading = false;
    }
  }
  return {
    get items() { return items; },
    get total() { return total; },
    get page() { return page; },
    get limit() { return limit; },
    get loading() { return loading; },
    get error() { return error; },
    load
  };
}

export function fieldError(error: unknown, field: string): string | undefined {
  return error instanceof ApiError ? error.details.find((d) => d.field === field)?.message : undefined;
}
