"""RegistryHound client: zero dependencies (standard library only).

Free endpoints need no key. Paid /api/v1 endpoints take an API key (x-api-key),
from the constructor or the REGISTRYHOUND_API_KEY environment variable.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Optional

__version__ = "0.1.0"
__all__ = ["RegistryHound", "RegistryHoundError"]


class RegistryHoundError(Exception):
    def __init__(self, status: int, body: Any, url: str):
        super().__init__(f"RegistryHound {status} for {url}")
        self.status, self.body, self.url = status, body, url


def _q(s: Any) -> str:
    return urllib.parse.quote(str(s), safe="")


class RegistryHound:
    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://registryhound.com", timeout: float = 30.0, opener=None):
        self.api_key = api_key or os.environ.get("REGISTRYHOUND_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self._open = opener or urllib.request.urlopen

    def request(self, path: str, query: Optional[dict] = None, paid: bool = False, method: str = "GET", body: Any = None, text: bool = False) -> Any:
        params = {k: (",".join(v) if isinstance(v, (list, tuple)) else v) for k, v in (query or {}).items() if v not in (None, "")}
        url = self.base_url + path + (("?" + urllib.parse.urlencode(params)) if params else "")
        headers = {"Accept": "text/markdown" if text else "application/json", "User-Agent": f"registryhound-python/{__version__}"}
        if paid and self.api_key:
            headers["x-api-key"] = self.api_key
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with self._open(req, timeout=self.timeout) as res:
                raw = res.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace")
            try:
                parsed: Any = json.loads(raw)
            except ValueError:
                parsed = raw
            raise RegistryHoundError(e.code, parsed, url) from None
        return raw if text else json.loads(raw)

    # ---- free, keyless
    def search(self, q: str, market: Optional[str] = None, limit: Optional[int] = None) -> Any:
        return self.request("/search.json", {"q": q, "market": market, "limit": limit})

    def entity(self, market: str, id: str) -> Any:
        return self.request(f"/{_q(market)}/entity/{_q(id)}.json")

    def markdown(self, market: str, id: str) -> str:
        return self.request(f"/{_q(market)}/entity/{_q(id)}.md", text=True)

    def url(self, market: str, id: str) -> str:
        return f"{self.base_url}/{_q(market)}/entity/{_q(id)}"

    # ---- paid (API key or x402)
    def triggers(self, market: str, **params: Any) -> Any:
        return self.request(f"/api/v1/{_q(market)}/triggers", params, paid=True)

    def api_entity(self, market: str, id: str) -> Any:
        return self.request(f"/api/v1/{_q(market)}/entity/{_q(id)}", paid=True)

    def resolve(self, **params: Any) -> Any:
        return self.request("/api/v1/resolve", params, paid=True)

    def list_webhooks(self, market: str) -> Any:
        return self.request(f"/api/v1/{_q(market)}/webhooks", paid=True)

    def create_webhook(self, market: str, body: dict) -> Any:
        return self.request(f"/api/v1/{_q(market)}/webhooks", paid=True, method="POST", body=body)
