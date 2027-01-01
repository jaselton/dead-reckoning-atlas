"""Optional, read-only Library of Congress search. Never reads other project files."""
import argparse
import datetime
import html
import json
import os
from pathlib import Path
import re
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request

APP = "DeadReckoning"
AGENT_ENV = "DEAD_RECKONING_LOC_USER_AGENT"
ROOT = Path.home() / ".cache" / "loc-research"
ENDPOINTS = {"all": "search", "papers": "collections/chronicling-america",
             "maps": "maps", "manuscripts": "manuscripts", "veterans": "collections/veterans-history-project-collection"}


class StopRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        # Never send an assigned identifier to a redirect target.
        return None


def url_for(query, collection="all", dates=None, page=1, count=20):
    opts = {"q": query.strip(), "fo": "json", "c": count}
    if page != 1:
        opts["sp"] = page
    if not opts["q"] or not 1 <= count <= 50 or not 1 <= page <= 100:
        raise ValueError("Supply a query, 1-50 results and a page from 1 to 100.")
    if dates:
        if not re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?(?:/\d{4}(?:-\d{2}(?:-\d{2})?)?)?", dates):
            raise ValueError("Use YYYY, YYYY-MM-DD or a slash-separated range.")
        opts["dates"] = dates
    return "https://www.loc.gov/" + ENDPOINTS[collection] + "/?" + urllib.parse.urlencode(opts)


def fetch(url):
    agent = os.getenv(AGENT_ENV) or APP + "/1.0 (manual historical research)"
    if not re.fullmatch(r"[ -~]+", agent) or not agent.strip():
        raise ValueError("Invalid User-Agent setting. Use printable ASCII on one line.")
    req = urllib.request.Request(url, headers={"User-Agent": agent, "Accept": "application/json"})
    try:
        with urllib.request.build_opener(StopRedirect()).open(req, timeout=75) as r:
            if r.headers.get_content_type() != "application/json":
                raise RuntimeError("Non-JSON response. Stop and check Library access before continuing.")
            data = json.load(r)
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"LOC HTTP {exc.code}. Stopped without retry. Check access and Retry-After: "
                           + (exc.headers.get("Retry-After") or "unspecified")) from None
    if not isinstance(data, dict) or not isinstance(data.get("results"), list):
        raise ValueError("No LOC results array. Response was not cached.")
    return data


def simplify(data, url):
    rows = []
    for item in data["results"]:
        links = [item.get(k) for k in ("url", "id")]
        link = next((v for v in links if isinstance(v, str) and
                     v.startswith(("https://www.loc.gov/", "https://loc.gov/"))), None)
        if not link:
            continue
        detail = item.get("item") or {}
        rows.append(dict(materials=detail.get("materials"), unit=detail.get("unit"),
                         rank=detail.get("rank"), dates=item.get("dates"), title=item.get("title"), date=item.get("date"), url=link,
                         description=item.get("description"), rights=item.get("rights"),
                         collection=item.get("partof"), formats=item.get("original_format")))
    return dict(source=url, retrieved=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                total=(data.get("pagination") or {}).get("of"),
                pages=(data.get("pagination") or {}).get("total"), records=rows)


def search(url, root=ROOT, offline=False, refresh=False):
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Only a timestamp is shared. Searches and results stay in distinct databases.
    with sqlite3.connect(root / (APP + ".db"), timeout=15) as cache:
        cache.execute("CREATE TABLE IF NOT EXISTS hits(url TEXT PRIMARY KEY, data TEXT)")
        row = cache.execute("SELECT data FROM hits WHERE url=?", (url,)).fetchone()
        if row and not refresh and "pages" in json.loads(row[0]):
            return json.loads(row[0])
        if offline:
            raise RuntimeError("No cached result. Offline mode made no request.")
        with sqlite3.connect(root / "pace.db", timeout=15) as pace:
            pace.execute("CREATE TABLE IF NOT EXISTS clock(id INTEGER PRIMARY KEY, stamp REAL)")
            pace.execute("BEGIN IMMEDIATE")
            last = pace.execute("SELECT stamp FROM clock WHERE id=1").fetchone()
            if last:
                time.sleep(max(0, last[0] + 5.1 - time.time()))
            pace.execute("INSERT OR REPLACE INTO clock VALUES(1,?)", (time.time(),))
        result = simplify(fetch(url), url)
        cache.execute("INSERT OR REPLACE INTO hits VALUES(?,?)", (url, json.dumps(result)))
        return result


def page(result):
    def esc(value):
        if isinstance(value, list):
            value = " · ".join(map(str, value))
        return html.escape(str(value or ""))
    items = "".join(f'<article><small>{esc(x["date"])} · {esc(x["formats"])}</small>'
                    f'<h2><a rel="noreferrer" href="{esc(x["url"])}">{esc(x["title"])}</a></h2>'
                    f'<p>{esc(x["description"])}</p><small>{esc(x["collection"])}</small></article>'
                    for x in result["records"])
    return f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Library of Congress | {APP}</title><style>body{{max-width:46rem;margin:4rem auto;padding:0 5%;font:17px/1.5 Georgia;color:#142c39}}
article{{padding:1.3rem 0;border-top:1px solid #adc2cb;break-inside:avoid}}a{{color:#11605e}}h2{{margin:.25rem 0}}
small{{font:14px/1.5 system-ui;color:#4a6269}}@media print{{a:after{{content:' ' attr(href);font:10pt monospace;overflow-wrap:anywhere}}}}</style>
<small>{APP} / {esc(result['retrieved'])}</small><h1>Library of Congress</h1>
<p>{len(result['records'])} links on this page. <a rel="noreferrer" href="{esc(result['source'])}">Search response</a>.
Check the original item, date and rights before citing or reusing it.</p>{items}"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query", help="Public terms only. Explicit queries go to loc.gov and are cached locally.")
    p.add_argument("--collection", choices=ENDPOINTS, default="all")
    p.add_argument("--dates")
    p.add_argument("--page", type=int, default=1)
    p.add_argument("--count", type=int, default=20)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--offline", action="store_true")
    group.add_argument("--refresh", action="store_true")
    p.add_argument("--html", action="store_true", help="Print a standalone source list instead of JSON")
    args = p.parse_args()
    try:
        url = url_for(args.query, args.collection, args.dates, args.page, args.count)
        result = search(url, offline=args.offline, refresh=args.refresh)
    except (OSError, RuntimeError, ValueError, sqlite3.Error) as exc:
        p.exit(1, f"{exc}\n")
    print(page(result) if args.html else json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
