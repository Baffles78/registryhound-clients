# RegistryHound clients

Zero-dependency JavaScript and Python clients for [RegistryHound](https://registryhound.com), which republishes US federal public registries with daily change detection: FMCSA motor carriers, FAA aircraft, SEC EDGAR companies, CMS NPI, OSHA inspections, USAspending awards, EPA ECHO, openFDA and NHTSA recalls, SAM.gov, FCC ULS, USPTO trademarks, FDIC banks, USDA organic operations, MSHA mines, OFAC sanctions, CFPB complaints and more.

| Package | Path | Install |
|---|---|---|
| JavaScript / TypeScript (Node 18+, browsers, Deno, Bun) | [`js/`](js) | `npm install registryhound` |
| Python 3.9+ | [`python/`](python) | `pip install registryhound` |

Free endpoints (search, per-record JSON and Markdown) need no key. The change-detection API (`/api/v1`: trigger feeds, entity API, cross-registry resolver, webhooks) takes an API key, or pays per request with [x402](https://registryhound.com/.well-known/x402.json). Docs: <https://registryhound.com/docs> · OpenAPI: <https://registryhound.com/openapi.json> · MCP server: [registryhound-mcp](https://github.com/Baffles78/registryhound-mcp) · Sample dataset: [Hugging Face](https://huggingface.co/datasets/baffles/registryhound-sample).

## JavaScript

```js
import { RegistryHound } from 'registryhound';

const rh = new RegistryHound(); // apiKey from REGISTRYHOUND_API_KEY for paid calls
const { results } = await rh.search('walmart', { limit: 5 });
const apple = await rh.entity('sec', '320193');      // JSON, includes a ready-made `citation`
const dossier = await rh.markdown('fmcsa', '3405079'); // token-efficient Markdown for LLM context
const feed = await rh.triggers('fmcsa', { type: 'new_filing', limit: 100 }); // paid
```

## Python

```python
from registryhound import RegistryHound

rh = RegistryHound()  # api_key from REGISTRYHOUND_API_KEY for paid calls
results = rh.search("walmart", limit=5)["results"]
apple = rh.entity("sec", "320193")
feed = rh.triggers("fmcsa", type="new_filing", limit=100)  # paid
```

## Citing records

Every record has one stable canonical URL (`rh.url(market, id)`), and its JSON carries a `citation` string. Data is republished from the official federal sources named on each page; verify there before relying on it. RegistryHound is not a consumer reporting agency and its data must not be used for FCRA purposes.

## License

MIT © Opimus LLC
