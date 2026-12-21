#!/usr/bin/env python3
"""DataForSEO pay-per-use client for Google organic and Maps SERPs, with a hard budget, a cost log and the usage ledger.
Usage: dfs_client.py serp --keywords kw.txt --budget 0.50 --aud-per-usd RATE --client ABC [--out serps.csv]
       dfs_client.py maps --keyword "plumber" --point="-33.87,151.21" [--point=...] --budget 0.10 --aud-per-usd RATE --client ABC
       dfs_client.py collect --log dataforseo-costs.json --out serps.csv      (fetch queued tasks already paid for)
Options: --live (default is the cheaper standard queue), --depth N, --location "Australia", --language en,
         --device desktop|mobile, --monthly-cap TASKS, --clients N, --estimate (print the cost and stop).
Credentials: DATAFORSEO_LOGIN and DATAFORSEO_PASSWORD. Ledger: CLINTON_SEO_LEDGER. Test host: DATAFORSEO_BASE
(for example https://sandbox.dataforseo.com, which DataForSEO says is not charged).
--aud-per-usd is your own exchange rate: the ledger records AUD. The log keeps the exact USD figures.

Prices below in USD were read on the vendor's pricing pages on 2026-12-22. Check them again before you rely on them:
  organic: standard 0.0012 for the first 10 results then 0.0006 per extra 10; live 0.004 then 0.002
  Maps: standard 0.0006, live 0.002, per 100 results
The script refuses to start when the estimate is over --budget, and stops if the charged cost passes it.
The installed seo-dataforseo skill (MCP) is an alternative to this script."""
import argparse, base64, csv, datetime, json, math, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import UA, LedgerError, ledger_check, ledger_append, read_text_any

PRICES = {("serp", False): (0.0012, 0.0006, 10), ("serp", True): (0.004, 0.002, 10),
          ("maps", False): (0.0006, 0.0006, 100), ("maps", True): (0.002, 0.002, 100)}
ENGINE = {"serp": "organic", "maps": "maps"}
PENDING = (40601, 40602)  # task handed / in queue (unverified codes); any other non-20000 code is an error


# ---- small helpers, also used by serp_fetch.py, ai_prompt_runner.py and entity_gap.py ----
def base_url(env, default):
    """API host, overridable for tests. Keys are only ever sent over https, or to this computer."""
    u = os.environ.get(env) or default
    p = urllib.parse.urlparse(u)
    if p.scheme != "https" and not (p.scheme == "http" and p.hostname in ("127.0.0.1", "localhost", "::1")):
        raise LedgerError(f"{env} must be https, or http on this computer")
    return u.rstrip("/")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def api_json(url, headers=None, payload=None, timeout=90):
    """Return (status, parsed JSON or None). Status 0 means no response. Never raises, never follows redirects."""
    h = {"User-Agent": UA, **(headers or {})}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        h["Content-Type"] = "application/json"
    try:
        with urllib.request.build_opener(_NoRedirect).open(urllib.request.Request(url, data=data, headers=h), timeout=timeout) as r:
            st, raw = r.status, r.read(20_000_000)
    except urllib.error.HTTPError as e:
        st, raw = e.code, b""
    except Exception:
        return 0, None
    try:
        return st, json.loads(raw.decode("utf-8", "replace"))
    except ValueError:
        return st, None


def safe_cell(v):
    """Stop text from a web page running as a spreadsheet formula."""
    v = str(v if v is not None else "")
    return "'" + v if v[:1] in ("=", "+", "-", "@") else v


def read_keywords(path, extra):
    words = list(extra or [])
    if path:
        for line in read_text_any(path).splitlines():
            k = line.strip().strip('"')
            if k and k.lower() not in ("keyword", "query") and not k.startswith("#"):
                words.append(k.split(",")[0].strip())
    return list(dict.fromkeys(w for w in words if w))


# ---- DataForSEO ----
def estimate(kind, live, depth, tasks):
    first, more, step = PRICES[(kind, live)]
    return tasks * (first + more * max(0, math.ceil(depth / step) - 1))


def load_log(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return []


def save_log(path, log):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=1)


def rows_from(task, entry):
    out = []
    for res in task.get("result") or []:
        for it in res.get("items") or []:
            if entry["kind"] == "serp" and it.get("type") == "organic":
                out.append([entry["keyword"], "", it.get("rank_group"), it.get("url"), it.get("title"), it.get("description")])
            elif entry["kind"] == "maps" and it.get("type") == "maps_search":
                out.append([entry["keyword"], entry.get("point", ""), it.get("rank_group"), it.get("url"), it.get("title"), it.get("domain")])
    return out


def write_rows(path, rows, kind):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["keyword", "point", "rank", "url", "title", "snippet" if kind == "serp" else "domain"])
        for r in rows:
            w.writerow([safe_cell(r[0]), r[1], r[2], safe_cell(r[3]), safe_cell(r[4]), safe_cell(r[5])])


def collect(base, auth, log, log_path, targets, wait, interval):
    """Poll the queued tasks in targets (entries of log). Returns (rows, number pending or failed). Fetching is not charged."""
    rows, pending = [], [e for e in targets if e.get("status") == "queued"]
    end = time.time() + wait
    while pending:
        for e in list(pending):
            st, js = api_json(f"{base}/v3/serp/google/{ENGINE[e['kind']]}/task_get/advanced/{urllib.parse.quote(e['id'])}", auth)
            task = ((js or {}).get("tasks") or [{}])[0]
            code = task.get("status_code")
            if code == 20000 and task.get("result"):
                rows += rows_from(task, e); e["status"] = "done"; pending.remove(e)
            elif st in (401, 403) or (code and code not in PENDING and code != 20000):
                e["status"] = f"error {code or st}"; pending.remove(e)
                print(f"error: {e['keyword']}: {task.get('status_message') or st}", file=sys.stderr)
        save_log(log_path, log)
        if not pending or time.time() >= end:
            break
        time.sleep(interval)
    return rows, sum(1 for e in targets if e.get("status") != "done")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["serp", "maps", "collect"])
    ap.add_argument("--keywords"); ap.add_argument("--keyword", action="append")
    ap.add_argument("--point", action="append", help="lat,lng for maps; repeat for a grid")
    ap.add_argument("--budget", type=float, help="most you will spend in USD on this run")
    ap.add_argument("--aud-per-usd", dest="rate", type=float)
    ap.add_argument("--client", help="client code, not the client name")
    ap.add_argument("--clients", type=int, default=0); ap.add_argument("--monthly-cap", dest="cap", type=int, default=2000)
    ap.add_argument("--live", action="store_true"); ap.add_argument("--depth", type=int)
    ap.add_argument("--location", default="Australia"); ap.add_argument("--language", default="en")
    ap.add_argument("--device", default="desktop", choices=["desktop", "mobile"])
    ap.add_argument("--out", default="serps.csv"); ap.add_argument("--log", default="dataforseo-costs.json")
    ap.add_argument("--estimate", action="store_true"); ap.add_argument("--delay", type=float, default=0.5)
    ap.add_argument("--max-wait", dest="wait", type=float, default=600); ap.add_argument("--poll", type=float, default=15)
    a = ap.parse_args()

    def fail(msg):
        print("error:", msg, file=sys.stderr); return 2

    try:
        if a.kind != "collect":
            words = read_keywords(a.keywords, a.keyword)
            if not words:
                return fail("give --keywords FILE or --keyword TEXT")
            if a.kind == "maps" and not a.point:
                return fail("maps needs at least one --point=lat,lng")
            depth = a.depth or (100 if a.kind == "maps" else 10)
            jobs = [(k, p) for k in words for p in (a.point if a.kind == "maps" else [""])]
            est = estimate(a.kind, a.live, depth, len(jobs))
            print(f"{len(jobs)} task(s), {'live' if a.live else 'standard queue'}: estimated USD {est:.4f}")
            if a.estimate:
                return 0
            if a.budget is None:
                return fail("give --budget USD")
            if est > a.budget + 1e-9:
                return fail(f"estimate USD {est:.4f} is over the budget of USD {a.budget:.4f}; nothing was sent")
            if not a.client or not a.rate or a.rate <= 0:
                return fail("give --client CODE and --aud-per-usd RATE (both go in the ledger)")
            ledger_check("dataforseo", len(jobs), client=a.client, clients=a.clients, caps={"dataforseo": a.cap})
        login = os.environ.get("DATAFORSEO_LOGIN") or os.environ.get("DATAFORSEO_USERNAME")
        password = os.environ.get("DATAFORSEO_PASSWORD")
        if not login or not password:
            return fail("set DATAFORSEO_LOGIN and DATAFORSEO_PASSWORD")
        base = base_url("DATAFORSEO_BASE", "https://api.dataforseo.com")
        auth = {"Authorization": "Basic " + base64.b64encode(f"{login}:{password}".encode()).decode()}
        log = load_log(a.log)

        if a.kind == "collect":
            queued = [e for e in log if e.get("status") == "queued"]
            if not queued:
                return fail("no queued tasks in the log")
            kind = queued[0]["kind"]
            rows, left = collect(base, auth, log, a.log, [e for e in queued if e["kind"] == kind], a.wait, a.poll)
            write_rows(a.out, rows, kind)
            print(f"saved {len(rows)} rows to {a.out}; {left} task(s) pending or failed")
            return 1 if left else 0

        rows, spent, failed, mine = [], 0.0, 0, []
        each = est / len(jobs)
        for kw, point in jobs:
            if spent + each > a.budget + 1e-9:
                print(f"stopped: USD {spent:.4f} charged, the next task could pass the budget", file=sys.stderr); failed += 1; break
            task = {"keyword": kw, "language_code": a.language, "depth": depth, "device": a.device}
            if point:
                task["location_coordinate"] = point + ",15z"
            else:
                task["location_name"] = a.location
            mode = "live/advanced" if a.live else "task_post"
            st, js = api_json(f"{base}/v3/serp/google/{ENGINE[a.kind]}/{mode}", auth, [task])
            got = ((js or {}).get("tasks") or [{}])[0]
            ok = st == 200 and got.get("status_code") in (20000, 20100)
            # no reply at all may still have been charged, so count the estimate
            cost = float(got.get("cost") if got.get("cost") is not None else (each if st == 0 else 0))
            spent += cost
            entry = {"time": datetime.datetime.now().isoformat(timespec="seconds"), "kind": a.kind, "keyword": kw, "point": point,
                     "client": a.client, "mode": "live" if a.live else "standard", "estimated_usd": round(each, 6),
                     "cost_usd": cost, "id": got.get("id", ""), "status": "queued" if ok and not a.live else ("done" if ok else f"error {got.get('status_code') or st}")}
            log.append(entry); mine.append(entry); save_log(a.log, log)
            if ok or st == 0:
                ledger_append("dataforseo", a.client, 1, cost * a.rate)
            if ok and a.live:
                rows += rows_from(got, entry)
            if not ok:
                failed += 1
                print(f"error: {kw}: {got.get('status_message') or (js or {}).get('status_message') or st or 'no response'}", file=sys.stderr)
                if st in (0, 401, 402, 403, 429):
                    break
            time.sleep(a.delay)
        if not a.live:
            rows += collect(base, auth, log, a.log, mine, a.wait, a.poll)[0]
        left = sum(1 for e in mine if e["status"] != "done")
        write_rows(a.out, rows, a.kind)
        print(f"saved {len(rows)} rows to {a.out}; charged USD {spent:.4f}; cost log {a.log}")
        if any(e["status"] == "queued" for e in mine):
            print(f"some tasks are still queued: run  dfs_client.py collect --log {a.log}  later (do not post them again)")
        return 1 if failed or left else 0
    except (LedgerError, OSError, ValueError) as e:
        return fail(e)


if __name__ == "__main__":
    sys.exit(main())
