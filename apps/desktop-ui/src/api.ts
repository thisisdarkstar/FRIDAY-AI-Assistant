/**
 * Shared API helper for the FRIDAY HUD.
 *
 * - Resolves the backend base URL (dev vs served).
 * - Fetches the per-runtime session token once and attaches it as `X-Friday-Token`
 *   on mutating requests, so the backend can enforce FRIDAY_STRICT_AUTH=1 without
 *   breaking the local HUD.
 */

export const getApiBase = (): string => {
  if (typeof window === 'undefined' || !window.location) {
    return 'http://127.0.0.1:9999';
  }
  const origin = window.location.origin;
  if (
    !origin ||
    origin === 'null' ||
    origin.startsWith('file:') ||
    window.location.protocol === 'file:' ||
    window.location.port === '5173' ||
    window.location.port === '5174'
  ) {
    return 'http://127.0.0.1:9999';
  }
  return origin;
};

let _sessionToken: string | null = null;
let _tokenPromise: Promise<string | null> | null = null;

export async function loadSessionToken(forceRefresh = false): Promise<string | null> {
  if (!forceRefresh && _sessionToken) return _sessionToken;
  if (_tokenPromise) return _tokenPromise;
  _tokenPromise = fetch(`${getApiBase()}/api/session/token`)
    .then((r) => (r.ok ? r.json() : null))
    .then((data) => {
      _sessionToken = data?.token || null;
      return _sessionToken;
    })
    .catch(() => null)
    .finally(() => {
      _tokenPromise = null;
    });
  return _tokenPromise;
}

/** POST JSON with the session token attached. */
export async function apiPost(path: string, body: unknown): Promise<Response> {
  let token = await loadSessionToken();
  const headers: Record<string, string> = { 'Content-Type': 'application/json' };
  if (token) headers['X-Friday-Token'] = token;
  let res = await fetch(`${getApiBase()}${path}`, {
    method: 'POST',
    headers,
    body: JSON.stringify(body),
  });
  if (res.status === 401 || res.status === 403) {
    _sessionToken = null;
    token = await loadSessionToken(true);
    if (token) headers['X-Friday-Token'] = token;
    res = await fetch(`${getApiBase()}${path}`, {
      method: 'POST',
      headers,
      body: JSON.stringify(body),
    });
  }
  return res;
}

/** DELETE with the session token attached. */
export async function apiDelete(path: string): Promise<Response> {
  let token = await loadSessionToken();
  const headers: Record<string, string> = {};
  if (token) headers['X-Friday-Token'] = token;
  let res = await fetch(`${getApiBase()}${path}`, { method: 'DELETE', headers });
  if (res.status === 401 || res.status === 403) {
    _sessionToken = null;
    token = await loadSessionToken(true);
    if (token) headers['X-Friday-Token'] = token;
    res = await fetch(`${getApiBase()}${path}`, { method: 'DELETE', headers });
  }
  return res;
}

/**
 * Build the authenticated WebSocket URL.
 *
 * Browsers cannot set custom headers on a WebSocket handshake, so the session token is passed
 * as a query parameter. The backend rejects unauthenticated /ws connections because that
 * channel can execute agent commands.
 */
export async function getAuthenticatedWsUrl(forceRefresh = false): Promise<string> {
  const base = getApiBase().replace(/^http/, 'ws');
  const token = await loadSessionToken(forceRefresh);
  return token ? `${base}/ws?token=${encodeURIComponent(token)}` : `${base}/ws`;
}

/** Fire-and-forget stop signal used by the Stop/Cancel button and barge-in. */
export function stopSpeechAndTask(cancelTask: boolean = false): void {
  const base = getApiBase();
  loadSessionToken().then((token) => {
    const headers: Record<string, string> = { 'Content-Type': 'application/json' };
    if (token) headers['X-Friday-Token'] = token;
    fetch(`${base}/api/tts/stop${cancelTask ? '?cancel_task=true' : ''}`, { method: 'POST', headers }).catch(() => {});
  });
}
