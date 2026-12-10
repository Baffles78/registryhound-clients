import io, json, unittest, urllib.error
from pathlib import Path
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


    def test_webhook_helpers_send_key_and_preserve_plan_rejection(self):
        fixture = Path(__file__).resolve().parents[2] / "tests" / "webhook-contract.json"
        f = json.loads(fixture.read_text(encoding="utf-8"))
        denied = f["createDenied"]
        listed = Fake(body=f["listResponse"])
        rejected = Fake(denied["status"], denied["body"])
        clients = [RegistryHound(api_key=f["apiKey"], base_url=f["baseUrl"], opener=transport)
                   for transport in (listed, rejected)]
        self.assertEqual(clients[0].list_webhooks(f["market"]), f["listResponse"])
        with self.assertRaises(RegistryHoundError) as cm:
            clients[1].create_webhook(f["market"], f["createBody"])
        self.assertEqual(cm.exception.status, denied["status"])
        self.assertEqual(cm.exception.body, denied["body"])
        for transport, method in ((listed, "GET"), (rejected, "POST")):
            self.assertEqual(len(transport.calls), 1)
            req = transport.calls[0]
            self.assertEqual(req.full_url, f["baseUrl"] + f["path"])
            self.assertEqual(req.get_method(), method)
            self.assertEqual(req.get_header("X-api-key"), f["apiKey"])
            self.assertIsNone(req.get_header("Payment-signature"))
        self.assertEqual(rejected.calls[0].get_header("Content-type"), "application/json")
        self.assertEqual(json.loads(rejected.calls[0].data), f["createBody"])


if __name__ == "__main__":
    unittest.main()
