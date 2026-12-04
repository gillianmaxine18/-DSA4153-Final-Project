"""Download the two PSA tables through the PX-Web API when the web page fails.

Run from the project folder:  python download_psa.py
Creates data/production_all.csv and data/prices_all.csv (existing files are never replaced).
"""
import csv
import itertools
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE = "https://openstat.psa.gov.ph/PXWeb/api/v1/en/DB"
YEARS = {str(y) for y in range(2014, 2026)}
MONTHS = {"january", "february", "march", "april", "may", "june", "july", "august",
          "september", "october", "november", "december"}
QUARTERS = {f"quarter {q}" for q in range(1, 5)}

TABLES = [
    {"out": "data/production_all.csv", "path": "2E/CS/0012E4EVCP0.px",
     "rows": ["ecosystem/croptype", "geolocation"],
     "keep": {"ecosystem/croptype": lambda t: t == "palay",
              "geolocation": lambda t: True,
              "year": lambda t: t in YEARS,
              "period": lambda t: t in QUARTERS}},
    {"out": "data/prices_all.csv", "path": "2M/NFG/0032M4AFN01.px",
     "rows": ["geolocation", "commodity"],
     "keep": {"geolocation": lambda t: True,
              "commodity": lambda t: "other variety, dry" in t or "fancy, dry" in t,
              "year": lambda t: t in YEARS,
              "period": lambda t: t in MONTHS}},
]


def fetch(url, body=None):
    request = urllib.request.Request(
        url, data=None if body is None else json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json", "User-Agent": "DSA4153-student-project"})
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.loads(response.read().decode("utf-8-sig"))


def download(table):
    out = Path(table["out"])
    if out.exists():
        print(f"Skipped: {out} already exists")
        return
    url = f"{BASE}/{table['path']}"
    meta = fetch(url)

    chosen = {}                       # variable name -> (code, [(value code, label)])
    for variable in meta["variables"]:
        name = variable["text"].strip().lower()
        if name not in table["keep"]:
            raise SystemExit(f"Unexpected variable '{variable['text']}' in {url}")
        pairs = [(v, t) for v, t in zip(variable["values"], variable["valueTexts"])
                 if table["keep"][name](t.strip().lower())]
        if not pairs:
            raise SystemExit(f"Nothing to select for '{variable['text']}'. Available: "
                             f"{variable['valueTexts']}")
        chosen[name] = (variable["code"], pairs)
    missing = set(table["keep"]) - set(chosen)
    if missing:
        raise SystemExit(f"Variables not found in {url}: {missing}")
    absent = YEARS - {t.strip() for _, t in chosen["year"][1]}
    if absent:
        print(f"WARNING: years not offered by this table: {sorted(absent)}")

    result = fetch(url, {
        "query": [{"code": code, "selection": {"filter": "item",
                                              "values": [v for v, _ in pairs]}}
                  for code, pairs in chosen.values()],
        "response": {"format": "json"}})
    key_codes = [c["code"] for c in result["columns"] if c.get("type") != "c"]
    values = {tuple(dict(zip(key_codes, d["key"]))[code] for code, _ in chosen.values()):
              d["values"][0] for d in result["data"]}
    names = list(chosen)

    row_vars = table["rows"]
    periods = list(itertools.product(chosen["year"][1], chosen["period"][1]))
    header = [next(v["text"] for v in meta["variables"] if v["text"].strip().lower() == n)
              for n in row_vars]
    header += [f"{year[1].strip()} {period[1].strip()}" for year, period in periods]
    lines = [header]
    # Table order is kept: each province must stay under its region row.
    ordered = sorted(row_vars, key=lambda n: n != "geolocation")
    for combo in itertools.product(*(chosen[n][1] for n in ordered)):
        picked = dict(zip(ordered, combo))
        cells = []
        for year, period in periods:
            full = {**picked, "year": year, "period": period}
            cells.append(values.get(tuple(full[n][0] for n in names), ".."))
        lines.append([picked[n][1] for n in row_vars] + cells)

    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as handle:
        csv.writer(handle, delimiter=";", quoting=csv.QUOTE_MINIMAL).writerows(lines)
    print(f"Saved {out}: {len(lines) - 1} rows x {len(periods)} periods")


if __name__ == "__main__":
    for table in TABLES:
        try:
            download(table)
        except urllib.error.HTTPError as error:
            sys.exit(f"PSA server returned {error.code} for {table['path']}: "
                     f"{error.read()[:300]!r}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
            sys.exit(f"Could not read {table['path']} from PSA: {error}")
