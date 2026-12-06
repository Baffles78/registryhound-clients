---
license: other
license_name: us-government-works-republished
license_link: https://www.usa.gov/government-works
pretty_name: RegistryHound US Federal Registry Sample
language: [en]
tags: [public-records, government, open-data, fmcsa, sec-edgar, ofac, fdic, osha, recalls]
size_categories: [n<1K]
configs:
  - config_name: default
    data_files: records.csv
---

# RegistryHound US Federal Registry Sample

A small sample of public records from [RegistryHound](https://registryhound.com), which republishes US federal public registries with one stable page and one JSON document per record, refreshed daily from the official sources: FMCSA motor carriers, SEC EDGAR companies, OSHA inspections, USAspending awards, EPA ECHO facilities, openFDA, NHTSA and CPSC recalls, SAM.gov, FCC ULS, FDIC banks, USDA organic operations, MSHA mines, OFAC sanctions, CFPB complaints and more.

## Files

- `records.csv`: one row per record: `market`, `id`, `name`, `status`, `updated_at`, `source`, `url` (canonical RegistryHound page), `verify_url` (official source lookup), `citation`.
- `records.jsonl`: the full public JSON document of each record (identifiers, metrics, registry details, recent change triggers), without contact details.

## How it was built

[`build_sample.py`](https://github.com/Baffles78/registryhound-clients/tree/master/datasets) takes the first records of each registry's public sitemap and fetches their free `.json` documents. Registries that can hold private individuals (CMS NPI, FAA aircraft, USPTO trademarks, HHS OIG) are left out. For the full, current data use the free per-record endpoints or the [API](https://registryhound.com/docs).

## Source and license

Records are works of the US federal government (FMCSA, SEC, DOL, EPA, FDA, NHTSA, CPSC, GSA, FCC, FDIC, USDA, MSHA, Treasury OFAC, CFPB and others), republished by RegistryHound (Opimus LLC). Cite each record with its `citation` field or canonical `url`, and verify against `verify_url` before relying on it.

RegistryHound is not a consumer reporting agency. This data is not a consumer report under the FCRA and must not be used to decide eligibility for credit, insurance, employment, housing or any other FCRA purpose.
