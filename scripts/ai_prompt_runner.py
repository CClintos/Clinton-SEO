#!/usr/bin/env python3
"""Run the AI prompt panel through the Gemini API with Google Search grounding, save the answers and score them.
API answers are a proxy, not what users see in apps.
Usage: ai_prompt_runner.py --config client.json --client ABC --out-dir FOLDER [--panel templates/ai-prompt-panel.md]
                           [--region "Sydney NSW"] [--multi-part]
       ai_prompt_runner.py --diff OLD_bundle.json NEW_bundle.json [--force]
client.json: {"business": "Name", "aliases": [], "domains": ["example.com.au"],
              "competitors": [{"name": "Other", "aliases": [], "domains": []}], "directories": []}
The panel is the numbered lines of the Markdown file. Fill in [service], [suburb] and so on in a client copy first:
lines still holding a [placeholder] are skipped. FOLDER is the client working folder, never the skill repo.
Lines numbered M1., M2. and so on are optional multi-part prompts, run only with --multi-part (they cost extra).
They are counted on their own line, never in the baseline totals.
--region is a label saved in the bundle. It is not sent to the API, so put the place in the prompts themselves.
--diff refuses bundles with different regions or models unless you add --force. A bundle with no region only warns.
Exit codes: 0 done, 1 some prompts failed, 2 refused or bad input.
Key: GEMINI_API_KEY. Ledger: CLINTON_SEO_LEDGER. Test host: GEMINI_BASE.

PUBLIC PROMPTS ONLY. On the free tier Google says content is used to improve its products. Never put client data,
customer names or anything confidential in a prompt. Get the client's written OK before using their name in an API
(references on MSP data handling).

Limits read on Google's pricing and grounding pages on 2026-12-22, check again: Gemini 3 and newer bill each search query
the model runs, 5,000 free a month on the paid tier then USD 14 per 1,000, 1,500 a day by default, and no grounding on
the free tier. So one prompt can use several "requests". The budget check estimates --queries-per-prompt (an assumption)
and the ledger then records the queries the API reports. Mention counts are name or domain matches: confirm by eye."""
import argparse, csv, datetime, json, os, pathlib, re, sys, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import LedgerError, ledger_check, ledger_append, read_text_any
from dfs_client import base_url, api_json, safe_cell

ROOT = pathlib.Path(__file__).resolve().parent.parent
LABEL = "API answers are a proxy, not what users see in apps."
MODEL = "gemini-3.5-flash-lite"
SOCIAL = ["facebook.com", "instagram.com", "linkedin.com", "youtube.com", "reddit.com", "tiktok.com", "x.com"]
DIRECTORIES = ["yellowpages.com.au", "truelocal.com.au", "productreview.com.au", "hipages.com.au", "oneflare.com.au", "yelp.com"]
COLS = ["date", "platform", "prompt", "mentioned", "position", "sentiment_quote", "competitors_named", "cited_urls",
        "cited_domain_class", "fan_out_queries", "source"]


def read_panel(path, multi_part=False):
    prompts, skipped = [], 0
    number = r"(?:\d+\.|(?:[-*]\s+)?M\d+\.)" if multi_part else r"\d+\."
    for line in read_text_any(path).splitlines():
        m = re.match(r"^\s*" + number + r"\s+(.+?)\s*$", line)
        if not m:
            continue
        if re.search(r"\[[^\]]+\]", m.group(1)):
            skipped += 1
        else:
            prompts.append(m.group(1))
    return prompts, skipped


def ask(base, key, model, prompt):
    st, js = api_json(f"{base}/v1beta/models/{urllib.parse.quote(model)}:generateContent", {"x-goog-api-key": key},
                      {"contents": [{"parts": [{"text": prompt}]}], "tools": [{"google_search": {}}]})
    if st != 200 or not (js or {}).get("candidates"):
        return st, None
    c = js["candidates"][0]
    g = c.get("groundingMetadata") or {}
    return st, {"answer": "".join(p.get("text", "") for p in (c.get("content") or {}).get("parts") or []),
                "model": js.get("modelVersion") or model,
                "sources": [ch["web"] for ch in g.get("groundingChunks") or [] if ch.get("web")],
                "queries": [q for q in g.get("webSearchQueries") or [] if q]}


def source_domain(s):
    """Grounding links are often Google redirect links whose title is the site's domain."""
    host = urllib.parse.urlparse(s.get("uri", "")).netloc.lower()
    title = (s.get("title") or "").strip().lower()
    if re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)+", title) and (not host or "vertexaisearch" in host):
        host = title
    return host[4:] if host.startswith("www.") else host


def on(domain, names):
    return any(domain == d or domain.endswith("." + d) for d in (n.lower().removeprefix("www.") for n in names))


def classify(domain, cfg):
    if on(domain, cfg.get("domains", [])):
        return "own"
    if any(on(domain, c.get("domains", [])) for c in cfg.get("competitors", [])):
        return "competitor"
    if on(domain, SOCIAL):
        return "social"
    if on(domain, DIRECTORIES + cfg.get("directories", [])):
        return "directory"
    if re.search(r"\.(gov|edu|asn)(\.[a-z]{2})?$", domain):
        return "institutional"
    return "other"


def first_mention(text, names):
    """Character position of the first whole-word match of any name, or None."""
    hits = [m.start() for n in names if n for m in re.finditer(r"(?<!\w)" + re.escape(n) + r"(?!\w)", text, re.I)]
    return min(hits) if hits else None


def score(item, cfg, date):
    text = item["answer"]
    names = lambda e: [e.get("business") or e.get("name")] + e.get("aliases", []) + e.get("domains", [])
    mine = first_mention(text, names(cfg))
    found = {c["name"]: first_mention(text, names(c)) for c in cfg.get("competitors", [])}
    found = {k: v for k, v in found.items() if v is not None}
    position = "" if mine is None else 1 + sum(1 for v in found.values() if v < mine)
    quote = ""
    if mine is not None:
        for s in re.split(r"(?<=[.!?])\s+|\n+", text):
            if first_mention(s, names(cfg)) is not None:
                quote = s.strip()[:300]
                break
    domains = [source_domain(s) for s in item["sources"]]
    return {"date": date, "platform": "Gemini API (" + item["model"] + ")", "prompt": item["prompt"],
            "mentioned": "yes" if mine is not None else "no", "position": position, "sentiment_quote": quote,
            "competitors_named": "; ".join(sorted(found, key=found.get)),
            "cited_urls": "; ".join(s.get("uri", "") for s in item["sources"]),
            "cited_domain_class": "; ".join(f"{d}={classify(d, cfg)}" for d in dict.fromkeys(domains) if d),
            "fan_out_queries": "; ".join(item["queries"]), "source": "C16 runner"}


def summary(rows):
    split = lambda f: {x for r in rows for x in r[f].split("; ") if x}
    return {"prompts": len(rows), "mentioned": sum(r["mentioned"] == "yes" for r in rows),
            "competitors": split("competitors_named"), "cited": split("cited_domain_class")}


def split_rows(bundle):
    """(baseline rows, optional multi-part rows), so the baseline totals stay like for like."""
    extra = set(bundle.get("multi_part") or [])
    return ([r for r in bundle["rows"] if r["prompt"] not in extra], [r for r in bundle["rows"] if r["prompt"] in extra])


def tally(rows):
    return f"{sum(r['mentioned'] == 'yes' for r in rows)} of {len(rows)}"


def label_of(bundle, key):
    return " ".join(str(bundle.get(key) or "").split())


def mismatches(old, new):
    """(differences that need --force, warnings) between two saved bundles."""
    bad, warn = [], []
    for key in ("region", "model"):
        a, b = label_of(old, key), label_of(new, key)
        if a and b and a.casefold() != b.casefold():
            bad.append(f"different {key}s: {a} -> {b}")
        elif bool(a) != bool(b):
            warn.append(f"only the {'old' if a else 'new'} bundle records a {key} ({a or b}), so they may not be like for like")
    versions = [{i.get("model") for i in x.get("items") or [] if i.get("model")} for x in (old, new)]
    if not any(x.startswith("different models") for x in bad) and all(versions) and versions[0] != versions[1]:
        warn.append("the API reported different model versions: " + " -> ".join(", ".join(sorted(v)) for v in versions))
    return bad, warn


def diff(old_path, new_path, force=False):
    bundles = []
    for p in (old_path, new_path):
        b = json.loads(read_text_any(p))
        if not (isinstance(b, dict) and isinstance(b.get("rows"), list) and "date" in b):
            raise ValueError(f"{p} is not a saved bundle from this script")
        bundles.append(b)
    (base_old, extra_old), (base_new, extra_new) = (split_rows(b) for b in bundles)
    old, new = summary(base_old), summary(base_new)
    bad, warn = mismatches(*bundles)
    if bad and not force:
        print(f"error: {'; '.join(bad)}. Not like for like: add --force to compare anyway.", file=sys.stderr)
        return 2
    print(LABEL)
    for w in bad + warn:
        print(f"warning: {w}")
    regions = [label_of(b, "region") for b in bundles]
    if any(regions):
        print(f"region: {regions[0] or 'not recorded'} -> {regions[1] or 'not recorded'}")
    print(f"mentioned: {old['mentioned']} of {old['prompts']} ({bundles[0]['date']}) -> {new['mentioned']} of {new['prompts']} ({bundles[1]['date']})")
    if extra_old or extra_new:
        print(f"multi-part, not in the totals: {tally(extra_old)} -> {tally(extra_new)}")
    for label, a, b in (("competitor", old["competitors"], new["competitors"]), ("cited domain", old["cited"], new["cited"])):
        for x in sorted(b - a):
            print(f"new {label}: {x}")
        for x in sorted(a - b):
            print(f"gone {label}: {x}")
    before = {r["prompt"]: r["mentioned"] for r in bundles[0]["rows"]}
    for r in bundles[1]["rows"]:
        was = before.get(r["prompt"])
        if was and was != r["mentioned"]:
            print(f"{'gained' if r['mentioned'] == 'yes' else 'lost'} mention: {r['prompt']}")
    changed = {r["prompt"] for r in base_new} ^ {r["prompt"] for r in base_old}
    if changed:
        print(f"note: {len(changed)} prompt(s) are in only one bundle, so the totals are not like for like")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--diff", nargs=2, metavar=("OLD", "NEW"))
    ap.add_argument("--force", action="store_true", help="with --diff, compare different regions or models")
    ap.add_argument("--region", default="", help="label saved in the bundle, not sent to the API")
    ap.add_argument("--multi-part", action="store_true", help="also run the optional M-numbered prompts")
    ap.add_argument("--config"); ap.add_argument("--client", help="client code, not the client name")
    ap.add_argument("--panel", default=str(ROOT / "templates" / "ai-prompt-panel.md")); ap.add_argument("--out-dir", dest="out")
    ap.add_argument("--model", default=MODEL); ap.add_argument("--clients", type=int, default=0)
    ap.add_argument("--monthly-cap", dest="cap", type=int, default=4500, help="grounded searches a month (default 4500, under the 5,000 free)")
    ap.add_argument("--queries-per-prompt", dest="qpp", type=int, default=3); ap.add_argument("--delay", type=float, default=2.0)
    a = ap.parse_args()

    def fail(msg):
        print("error:", msg, file=sys.stderr); return 2

    try:
        if a.diff:
            return diff(*a.diff, force=a.force)
        if not (a.config and a.client and a.out):
            return fail("give --config, --client and --out-dir (or --diff OLD NEW)")
        out = pathlib.Path(a.out).resolve()
        if out == ROOT or ROOT in out.parents:
            return fail("--out-dir is inside the skill repo: use the client working folder")
        cfg = json.loads(read_text_any(a.config))
        if not cfg.get("business"):
            return fail("the config needs a \"business\" name")
        prompts, skipped = read_panel(a.panel, a.multi_part)
        if skipped:
            print(f"skipped {skipped} prompt(s) that still hold a [placeholder]")
        extra = [p for p in prompts if p not in read_panel(a.panel)[0]]
        if not prompts:
            return fail("no filled-in numbered prompts in the panel")
        caps = {"gemini": a.cap}
        ledger_check("gemini", len(prompts) * max(1, a.qpp), client=a.client, clients=a.clients, caps=caps)
        key = os.environ.get("GEMINI_API_KEY")
        if not key:
            return fail("set GEMINI_API_KEY")
        base = base_url("GEMINI_BASE", "https://generativelanguage.googleapis.com")
        date = datetime.date.today().isoformat()
        print(LABEL)
        items, failed = [], 0
        for prompt in prompts:
            ledger_check("gemini", max(1, a.qpp), client=a.client, clients=a.clients, caps=caps)
            st, res = ask(base, key, a.model, prompt)
            if res is None:
                if st in (0, 200):
                    ledger_append("gemini", a.client, max(1, a.qpp), 0.0)
                failed += 1
                print(f"error: HTTP {st or 'no response'}: {prompt[:60]}", file=sys.stderr)
                if st in (0, 401, 403, 404, 429):
                    break
                continue
            ledger_append("gemini", a.client, max(1, len(res["queries"])), 0.0)
            items.append({"prompt": prompt, "date": date, **res})
            time.sleep(a.delay)
        if not items:
            return fail("no answers, nothing saved")
        rows = [score(i, cfg, date) for i in items]
        for r in rows:
            if r["prompt"] in extra:
                r["source"] += " (multi-part)"
        out.mkdir(parents=True, exist_ok=True)
        stem = f"ai-answers-{datetime.datetime.now():%Y%m%d-%H%M%S}"
        with open(out / (stem + ".json"), "w", encoding="utf-8") as f:
            region = " ".join(a.region.split())
            json.dump({"label": LABEL, "date": date, "model": a.model, **({"region": region} if region else {}),
                       **({"multi_part": extra} if extra else {}), "items": items, "rows": rows}, f, indent=1)
        with open(out / (stem + ".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, COLS)
            w.writeheader()
            w.writerows([{k: safe_cell(v) for k, v in r.items()} for r in rows])
        base_rows, extra_rows = split_rows({"rows": rows, "multi_part": extra})
        s = summary(base_rows)
        print(f"mentioned in {s['mentioned']} of {s['prompts']} answers; saved {out / (stem + '.json')} and .csv")
        if extra_rows:
            print(f"multi-part, not in that count: {tally(extra_rows)}")
        print("Confirm each mention by eye. Sources and answers are a sample from one day.")
        return 1 if failed else 0
    except (LedgerError, OSError, ValueError, KeyError) as e:
        return fail(e)


if __name__ == "__main__":
    sys.exit(main())
