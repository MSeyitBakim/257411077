import { createApi } from '$lib/api';
import { ApiError } from '$lib/api/client';
import type { SearchResponse } from '$lib/types/api';
import type { PageLoad } from './$types';

export const load: PageLoad = async ({ url, fetch }) => {
  const q = (url.searchParams.get('q') ?? '').trim();
  const page = Math.max(1, Number.parseInt(url.searchParams.get('page') ?? '1', 10) || 1);
  if (!q) return { q, page, result: null as SearchResponse | null, error: null as string | null };
  try {
    return { q, page, result: await createApi(fetch).search(q, page, 10), error: null };
  } catch (e) {
    const message =
      e instanceof ApiError && e.status === 0
        ? 'The search service is unreachable right now. Please try again in a moment.'
        : e instanceof Error
          ? e.message
          : 'Search failed.';
    return { q, page, result: null, error: message };
  }
};
