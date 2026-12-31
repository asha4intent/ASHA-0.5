# ASHA 0.5.i.coshop.0.2 · Real data on your laptop
# [2026-12-12 21:45 EST] · Not attested
# © 2026 Srinivasa M. Kasturi — CC BY 4.0 — linkedin.com/in/skasturi · Excavated with AI · Personal views from a private learning lab, not my employer's.

## What changed
- **Learn** (was Shop): practice with invented products, makers and stores. Works anywhere, including inside Claude.
- **Shop**: real checks for products you name (maker + model), on your laptop only. Inside Claude it explains how to start it.
- **Fetcher**: a new unit, the only one that can reach the internet, only to `www.saferproducts.gov` and `services.nvd.nist.gov`.

## Sources (data/sources/registry.json, pinned)
| Source | Answers | Sent | Limit |
|---|---|---|---|
| CPSC recalls (U.S. Consumer Product Safety Commission) | Has this product been recalled in the U.S.? | Manufacturer, ProductName | 1 lookup per 2 s (self-imposed; none stated) |
| NIST National Vulnerability Database | Are there published security flaws naming this maker and model? | "maker model" as an exact phrase | 5 per 30 s; 50 with your own free key |

## Your controls
1. **Off by default.** Real data needs `python3 coshop up --page --real`; without `--real` no unit can reach the internet.
2. **Products** you name, up to 8, in plain words (letters, digits, spaces, `. & ' + / -`).
3. **Where to look**: each source on or off, with what it is sent, its limit and its terms.
4. **Preview**: every lookup, host by host, exactly as it will be sent, shown by the guardian (not by the agent that wrote it).
5. **One typed confirmation** ("I confirm these lookups") for the whole plan; valid 15 minutes; Cancel sends nothing.
6. **Results** name the source and the time each fact was read; matches and possible matches are kept apart.
7. **Journal** keeps each real run's products, sources and results in your browser, with export and import.
8. **No keys.** Nothing here needs a key or an account; the fetcher waits to stay inside each source's public limit.
9. **Stop** at any time: the kill switch, Ctrl-C or closing the terminal ends the run and deletes its keys.

## What keeps it legitimate
- Public U.S. government data only, read within robots.txt and each API's stated limits, one request per lookup.
- A refusal, rate limit, robots rule, timeout, oversized or odd reply ends as **could not check** — no retry and no other route.
- Nothing is bought, nothing signs in, no cookie is kept, no store site is read.
- Personal use. Results about named real products stay on your computer and in this private Project, labelled "from public records as of <date>, Not attested"; they are not ratings and not proof a product is safe.

## What the results can and cannot say yet
- Each fact has **one official source**, read again by the verifier (check A). A second, independent source (check B) comes with makers' own pages.
- "None found" is one database's answer on the day it was read, not proof there are none.

## How it was tested
- 177 tests pass, including 27 for stage 7, all against invented stand-in replies (`tests/fixtures/real`: recall ids 99xxxx, CVE-2099-xxxx).
- Browser walkthrough against the live services in stand-in mode: preview of 6 lookups, typed confirm, 3 products checked (one partly: the recall site answered 429), journal entry, Cancel sends nothing, 76 evidence lines verify, no product words in the evidence.
- The real hosts are blocked in the build workspace: the live path was shown to fail closed (one robots.txt request per host, then could not check). **First live run belongs on your Mac**; compare a few results with cpsc.gov and nvd.nist.gov by hand.

## Run it on your Mac
```
pip install cryptography==50.0.1
python3 coshop up --page --real          # real lookups, after you confirm them on the page
python3 coshop up --page --real --standin tests/fixtures/real   # the same, with invented replies, offline
```
Open http://127.0.0.1:8800, type the launch code, and use the Shop tab.

## Next
1. Makers' own public pages as the second, independent source (check B), within robots.txt.
2. Retailer APIs with your own key, for finding products (personal use only).
3. The FCC Cyber Trust Mark registry, once it is public.
