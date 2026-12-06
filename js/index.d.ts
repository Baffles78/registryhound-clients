export interface ClientOptions { apiKey?: string; baseUrl?: string; fetch?: typeof fetch; userAgent?: string }
export class RegistryHoundError extends Error { status: number; body: unknown; url: string }
export class RegistryHound {
  constructor(opts?: ClientOptions);
  search(q: string, opts?: { market?: string; limit?: number }): Promise<any>;
  entity(market: string, id: string): Promise<any>;
  markdown(market: string, id: string): Promise<string>;
  url(market: string, id: string): string;
  triggers(market: string, opts?: { since?: string; until?: string; type?: string; state?: string; limit?: number; cursor?: string }): Promise<any>;
  apiEntity(market: string, id: string): Promise<any>;
  resolve(params: { q?: string; ein?: string; uei?: string; cik?: string; usdot?: string; frn?: string; state?: string; city?: string; markets?: string | string[] }): Promise<any>;
  listWebhooks(market: string): Promise<any>;
  createWebhook(market: string, body: Record<string, unknown>): Promise<any>;
}
export default RegistryHound;
