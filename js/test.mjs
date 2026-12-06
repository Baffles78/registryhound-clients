import { test } from 'node:test';
import assert from 'node:assert/strict';
import { RegistryHound, RegistryHoundError } from './index.js';

const mock = (status, body) => {
  const calls = [];
  const fetch = async (url, init) => { calls.push({ url: String(url), init }); return new Response(typeof body === 'string' ? body : JSON.stringify(body), { status }); };
  return { fetch, calls };
};

test('free endpoints build the right URLs and send no key', async () => {
  const m = mock(200, { ok: 1 });
  const rh = new RegistryHound({ apiKey: 'k', fetch: m.fetch });
  await rh.search('acme trucking', { market: 'fmcsa', limit: 5 });
  await rh.entity('faa', 'N 123');
  assert.equal(m.calls[0].url, 'https://registryhound.com/search.json?q=acme+trucking&market=fmcsa&limit=5');
  assert.equal(m.calls[1].url, 'https://registryhound.com/faa/entity/N%20123.json');
  assert.equal(m.calls[0].init.headers['x-api-key'], undefined);
});

test('paid endpoints send x-api-key, arrays join with commas, errors carry status', async () => {
  const m = mock(200, { triggers: [] });
  const rh = new RegistryHound({ apiKey: 'k', fetch: m.fetch, baseUrl: 'http://x/' });
  await rh.resolve({ q: 'acme', markets: ['sec', 'sam'] });
  assert.equal(m.calls[0].url, 'http://x/api/v1/resolve?q=acme&markets=sec%2Csam');
  assert.equal(m.calls[0].init.headers['x-api-key'], 'k');
  const bad = new RegistryHound({ fetch: mock(402, { error: 'payment_required' }).fetch });
  await assert.rejects(bad.triggers('fmcsa'), e => e instanceof RegistryHoundError && e.status === 402 && e.body.error === 'payment_required');
});
