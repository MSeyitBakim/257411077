export interface FieldError {
  field: string;
  message: string;
}

export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public details: FieldError[] = []
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

type Fetch = typeof fetch;
type Query = Record<string, string | number | undefined | null>;

export interface HttpClient {
  get<T>(path: string, query?: Query): Promise<T>;
  post<T>(path: string, body: unknown): Promise<T>;
  patch<T>(path: string, body: unknown): Promise<T>;
  delete(path: string): Promise<void>;
}

/** Thin JSON client. Every failure becomes an ApiError so the UI has one shape to handle. */
export function createHttpClient(baseUrl: string, fetchImpl: Fetch = fetch): HttpClient {
  async function request<T>(method: string, path: string, query?: Query, body?: unknown): Promise<T> {
    const params = new URLSearchParams();
    for (const [key, value] of Object.entries(query ?? {})) {
      if (value !== undefined && value !== null && value !== '') params.set(key, String(value));
    }
    const qs = params.size ? `?${params}` : '';
    let response: Response;
    try {
      response = await fetchImpl(`${baseUrl}/api/v1${path}${qs}`, {
        method,
        headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
        body: body === undefined ? undefined : JSON.stringify(body),
        signal: AbortSignal.timeout(15_000)
      });
    } catch {
      throw new ApiError(0, 'network_error', 'Could not reach the server. Please try again.');
    }
    if (response.status === 204) return undefined as T;
    let payload: unknown = null;
    try {
      payload = await response.json();
    } catch {
      /* non-JSON body */
    }
    if (!response.ok) {
      const error = (payload as { error?: { code?: string; message?: string; details?: FieldError[] } })
        ?.error;
      throw new ApiError(
        response.status,
        error?.code ?? 'http_error',
        error?.message ?? `Request failed (${response.status})`,
        error?.details ?? []
      );
    }
    return payload as T;
  }
  return {
    get: (path, query) => request('GET', path, query),
    post: (path, body) => request('POST', path, undefined, body),
    patch: (path, body) => request('PATCH', path, undefined, body),
    delete: (path) => request('DELETE', path)
  };
}
