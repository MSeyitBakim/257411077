import type {
  CrawlJob, Page, PageInput, PageRecord, SearchResponse, Site, SiteInput, Tag
} from '$lib/types/api';
import { createHttpClient, type HttpClient } from './client';

const baseUrl = (import.meta.env.VITE_API_BASE_URL as string | undefined) ?? '';

export function createApi(fetchImpl?: typeof fetch, http: HttpClient = createHttpClient(baseUrl, fetchImpl)) {
  return {
    search: (q: string, page = 1, limit = 10) =>
      http.get<SearchResponse>('/search', { q, page, limit }),
    sites: {
      list: (page = 1, limit = 20) => http.get<Page<Site>>('/sites', { page, limit }),
      create: (body: SiteInput) => http.post<Site>('/sites', body),
      update: (id: number, body: Partial<SiteInput>) => http.patch<Site>(`/sites/${id}`, body),
      remove: (id: number) => http.delete(`/sites/${id}`)
    },
    urls: {
      list: (page = 1, limit = 20) => http.get<Page<PageRecord>>('/urls', { page, limit }),
      create: (body: PageInput) => http.post<PageRecord>('/urls', body),
      remove: (id: number) => http.delete(`/urls/${id}`)
    },
    tags: {
      list: (page = 1, limit = 50) => http.get<Page<Tag>>('/tags', { page, limit }),
      create: (title: string) => http.post<Tag>('/tags', { title }),
      rename: (id: number, title: string) => http.patch<Tag>(`/tags/${id}`, { title }),
      remove: (id: number) => http.delete(`/tags/${id}`)
    },
    crawl: {
      list: (page = 1, limit = 20) => http.get<Page<CrawlJob>>('/crawl/jobs', { page, limit }),
      start: (url: string, max_pages: number, max_depth: number) =>
        http.post<CrawlJob>('/crawl', { url, max_pages, max_depth })
    }
  };
}

export const api = createApi();
