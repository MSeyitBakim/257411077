import { describe, expect, it, vi } from 'vitest';
import { ApiError, createHttpClient } from '../src/lib/api/client';

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });

describe('http client', () => {
  it('builds the URL, drops empty query values and parses JSON', async () => {
    const fetchMock = vi.fn().mockResolvedValue(json({ ok: true }));
    const client = createHttpClient('https://api.test', fetchMock);
    await client.get('/search', { q: 'çay', page: 2, empty: '', none: undefined });
    expect(fetchMock.mock.calls[0][0]).toBe('https://api.test/api/v1/search?q=%C3%A7ay&page=2');
  });

  it('sends JSON bodies', async () => {
    const fetchMock = vi.fn().mockResolvedValue(json({ id: 1 }, 201));
    await createHttpClient('', fetchMock).post('/tags', { title: 'a' });
    const init = fetchMock.mock.calls[0][1];
    expect(init.method).toBe('POST');
    expect(init.headers).toEqual({ 'Content-Type': 'application/json' });
    expect(init.body).toBe('{"title":"a"}');
  });

  it('maps the API error envelope to ApiError with field details', async () => {
    const body = { error: { code: 'validation_error', message: 'Invalid request', details: [{ field: 'title', message: 'too short' }] } };
    const client = createHttpClient('', vi.fn().mockResolvedValue(json(body, 422)));
    const error = await client.post('/sites', {}).catch((e) => e);
    expect(error).toBeInstanceOf(ApiError);
    expect(error).toMatchObject({ status: 422, code: 'validation_error', details: [{ field: 'title', message: 'too short' }] });
  });

  it('handles 204, non-JSON failures and network errors', async () => {
    expect(await createHttpClient('', vi.fn().mockResolvedValue(new Response(null, { status: 204 }))).delete('/x')).toBeUndefined();
    const html = createHttpClient('', vi.fn().mockResolvedValue(new Response('<h1>502</h1>', { status: 502 })));
    await expect(html.get('/x')).rejects.toMatchObject({ status: 502, code: 'http_error' });
    const offline = createHttpClient('', vi.fn().mockRejectedValue(new TypeError('fetch failed')));
    await expect(offline.get('/x')).rejects.toMatchObject({ status: 0, code: 'network_error' });
  });
});
