"""Build the RegistryHound sample dataset (a few public records per registry) for Hugging Face / Kaggle.

Reads only public, indexable pages listed in the sitemaps (the same records search engines see) and
their free .json documents. Paced to stay polite. Usage: python build_sample.py OUT_DIR [PER_MARKET]
"""
import csv, json, os, re, sys, time, urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "python"))
from registryhound import RegistryHound  # noqa: E402

BASE = "https://registryhound.com"
UA = {"User-Agent": "registryhound-dataset-builder/0.1"}
PACE = 0.6  # seconds between requests
# Registries whose records can name private individuals (clinicians, aircraft and trademark owners, excluded or sanctioned persons) stay out.
EXCLUDE = {"cms", "faa", "trademarks", "oig", "ofac"}


def get(url, tries=4):
    for i in range(tries):
        time.sleep(PACE * (1 + 10 * i))  # back off on 5xx/429 (deploys, Cloudflare limits)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if i == tries - 1 or e.code < 429:
                raise


def main(out, per_market=20):
    os.makedirs(out, exist_ok=True)
    rh = RegistryHound(base_url=BASE)
    index = get(f"{BASE}/sitemap.xml")
    first_pages = {}
    for loc in re.findall(r"<loc>([^<]+)</loc>", index):
        m = re.search(r"/sitemap-([a-z0-9]+)-1\.xml$", loc)
        if m and m.group(1) not in EXCLUDE:
            first_pages[m.group(1)] = loc
    rows, records = [], []
    for market, sm in sorted(first_pages.items()):
        urls = [u for u in re.findall(r"<loc>([^<]+)</loc>", get(sm)) if "/entity/" in u][:per_market]
        for u in urls:
            time.sleep(PACE)
            try:
                e = rh.request(u[len(BASE):] + ".json")
            except Exception as ex:  # skip records that vanished between sitemap and fetch
                print("skip", u, ex, file=sys.stderr)
                continue
            for k in ("contact", "related", "contact_withheld"):
                e.pop(k, None)  # the sample carries registry facts only, no contact details
            records.append(e)
            rows.append({
                "market": market, "id": e.get("id"), "name": e.get("name"), "status": e.get("status"),
                "updated_at": e.get("updated_at"), "source": e.get("source"),
                "url": e.get("links", {}).get("html"), "verify_url": e.get("links", {}).get("verify"),
                "citation": e.get("citation"),
            })
        print(market, len(urls), file=sys.stderr)
    with open(os.path.join(out, "records.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(out, "records.jsonl"), "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(rows)} records -> {out}", file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 20)
