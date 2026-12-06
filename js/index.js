// RegistryHound client: zero dependencies, uses global fetch (Node 18+, browsers, Deno, Bun).
// Free endpoints need no key. Paid /api/v1 endpoints take an API key (x-api-key) or an x402 payment header.
export class RegistryHoundError extends Error {
  constructor(status, body, url) {
    super(`RegistryHound ${status} for ${url}`);
    this.status = status;
    this.body = body;
    this.url = url;
  }
}

export class RegistryHound {
  /** @param {{ apiKey?: string, baseUrl?: string, fetch?: typeof fetch, userAgent?: string }} [opts] */
  constructor(opts = {}) {
    this.apiKey = opts.apiKey ?? (typeof process !== 'undefined' ? process.env?.REGISTRYHOUND_API_KEY : undefined);
    this.baseUrl = (opts.baseUrl ?? 'https://registryhound.com').replace(/\/+$/, '');
    this.fetch = opts.fetch ?? globalThis.fetch.bind(globalThis);
    this.userAgent = opts.userAgent ?? 'registryhound-js/0.1.0';
  }

  async request(path, { query, paid = false, method = 'GET', body, headers = {}, text = false } = {}) {
    const url = new URL(this.baseUrl + path);
    for (const [k, v] of Object.entries(query ?? {})) if (v !== undefined && v !== null && v !== '') url.searchParams.set(k, Array.isArray(v) ? v.join(',') : String(v));
    const h = { accept: text ? 'text/markdown' : 'application/json', 'user-agent': this.userAgent, ...headers };
    if (paid && this.apiKey) h['x-api-key'] = this.apiKey;
    if (body !== undefined) h['content-type'] = 'application/json';
    const res = await this.fetch(url, { method, headers: h, body: body === undefined ? undefined : JSON.stringify(body) });
    const raw = await res.text();
    if (!res.ok) {
      let parsed = raw;
      try { parsed = JSON.parse(raw); } catch {}
      throw new RegistryHoundError(res.status, parsed, url.toString());
    }
    return text ? raw : JSON.parse(raw);
  }

  // ---- free, keyless
  /** Cross-registry search. */
  search(q, { market, limit } = {}) { return this.request('/search.json', { query: { q, market, limit } }); }
  /** One record as JSON (public page data). */
  entity(market, id) { return this.request(`/${enc(market)}/entity/${enc(id)}.json`); }
  /** One record as a token-efficient Markdown dossier. */
  markdown(market, id) { return this.request(`/${enc(market)}/entity/${enc(id)}.md`, { text: true }); }
  /** Canonical HTML URL of a record (for citations and links). */
  url(market, id) { return `${this.baseUrl}/${enc(market)}/entity/${enc(id)}`; }

  // ---- paid (API key or x402)
  /** Change-detection triggers for a registry. */
  triggers(market, { since, until, type, state, limit, cursor } = {}) {
    return this.request(`/api/v1/${enc(market)}/triggers`, { paid: true, query: { since, until, type, state, limit, cursor } });
  }
  /** Full entity via the paid API. */
  apiEntity(market, id) { return this.request(`/api/v1/${enc(market)}/entity/${enc(id)}`, { paid: true }); }
  /** Resolve a name or identifier across every registry. */
  resolve(params) { return this.request('/api/v1/resolve', { paid: true, query: params }); }
  listWebhooks(market) { return this.request(`/api/v1/${enc(market)}/webhooks`, { paid: true }); }
  createWebhook(market, body) { return this.request(`/api/v1/${enc(market)}/webhooks`, { paid: true, method: 'POST', body }); }
}

const enc = s => encodeURIComponent(String(s));
export default RegistryHound;
