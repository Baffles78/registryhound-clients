import io, json, unittest, urllib.error
from registryhound import RegistryHound, RegistryHoundError


class Fake:
    def __init__(self, status=200, body=None):
        self.status, self.body, self.calls = status, body if body is not None else {"ok": 1}, []

    def __call__(self, req, timeout=None):
        self.calls.append(req)
        raw = json.dumps(self.body).encode()
        if self.status >= 400:
            raise urllib.error.HTTPError(req.full_url, self.status, "x", {}, io.BytesIO(raw))
        return io.BytesIO(raw)


class ClientTest(unittest.TestCase):
    def test_free_urls_no_key(self):
        f = Fake()
        rh = RegistryHound(api_key="k", opener=f)
        rh.search("acme trucking", market="fmcsa", limit=5)
        rh.entity("faa", "N 123")
        self.assertEqual(f.calls[0].full_url, "https://registryhound.com/search.json?q=acme+trucking&market=fmcsa&limit=5")
        self.assertEqual(f.calls[1].full_url, "https://registryhound.com/faa/entity/N%20123.json")
        self.assertIsNone(f.calls[0].get_header("X-api-key"))

    def test_paid_key_and_errors(self):
        f = Fake()
        RegistryHound(api_key="k", opener=f, base_url="http://x/").resolve(q="acme", markets=["sec", "sam"])
        self.assertEqual(f.calls[0].full_url, "http://x/api/v1/resolve?q=acme&markets=sec%2Csam")
        self.assertEqual(f.calls[0].get_header("X-api-key"), "k")
        with self.assertRaises(RegistryHoundError) as cm:
            RegistryHound(opener=Fake(402, {"error": "payment_required"})).triggers("fmcsa")
        self.assertEqual(cm.exception.status, 402)
        self.assertEqual(cm.exception.body["error"], "payment_required")


if __name__ == "__main__":
    unittest.main()
