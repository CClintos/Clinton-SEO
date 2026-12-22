#!/usr/bin/env python3
"""Turn Search Console data into a prioritised opportunity list.
Usage: gsc_opportunities.py EXPORT [--brand "word1,word2"] [--brand-regex REGEX] [--top 15]
                            [--ctr-format percent|fraction] [--mode opportunities|page-query|ai-share|query-length]
                            [--regex-preset questions|commercial|long-tail] [--regex RE] [--exclude-regex RE] [--ai AI_EXPORT]
                            [--compare PREVIOUS] [--parts] [--min-words 7] [--places "a,b"] [--services "a,b"]
Exit codes: 0 report printed, 2 bad input or options.
EXPORT is a UI export (Queries.csv or Pages.csv, English or localised column names) or Search Analytics
API / MCP JSON. CTR scale comes from the format: "%" in a CSV means percent, JSON means fraction, and a
CSV with plain numbers needs --ctr-format. Brand terms match whole words only.
--regex-preset / --regex keep only queries that match; --exclude-regex drops matches (use it for brand terms, since RE2 has no
lookaheads). Patterns are written to work in both Python and Google's RE2, and Search Console limits a filter to 4,096 characters.
--mode ai-share --ai FILE compares an AI-scope export (Search Analytics scope=generativeAi, or the UI CSV) with the default-scope
EXPORT. AI rows are a subset of default rows, so AI share = AI / default and the two are never added together.
--mode page-query needs query and page per row (API or MCP JSON with dimensions query,page) and lists
queries where two or more URLs have impressions: cannibalisation candidates from real data.
--mode query-length buckets queries by word count (1-3, 4-6, 7-9, 10+): queries, clicks, impressions, CTR and position weighted
by impressions. --compare PREVIOUS shows each bucket's change. --brand terms are left out and reported, so the figures still add up.
Search Console leaves rare queries out of its tables, so long-query totals are always understated.
--parts splits queries of --min-words or more into likely parts (service, place, price, timing, condition, comparison) using
English word lists only, and lists the words it could not place. It scores nothing: a person checks each part against the page."""
import sys, os, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gsc import load, brand_matcher, GscError, fail
import re

PRESETS = {
    "questions": r"(?i)^(who|what|where|when|why|how|which|can|does|is|are|should|do)\b",
    "commercial": r"(?i)\b(how (much|long|to|do)|what is|cost|price|near me|vs|versus|best|cheap|emergency)\b",
    "long-tail": r"^(\S+\s){4,}\S+$",
}
FILTER_LIMIT = 4096

ap = argparse.ArgumentParser()
ap.add_argument("export"); ap.add_argument("--brand", default=""); ap.add_argument("--brand-regex", default="")
ap.add_argument("--top", type=int, default=15); ap.add_argument("--ctr-format", choices=["percent", "fraction"])
ap.add_argument("--mode", choices=["opportunities", "page-query", "ai-share", "query-length"], default="opportunities")
ap.add_argument("--regex-preset", choices=sorted(PRESETS)); ap.add_argument("--regex", default=""); ap.add_argument("--exclude-regex", default="")
ap.add_argument("--ai")
ap.add_argument("--compare"); ap.add_argument("--parts", action="store_true"); ap.add_argument("--min-words", type=int, default=7)
ap.add_argument("--places", default=""); ap.add_argument("--services", default="")
a = ap.parse_args()
if a.mode != "query-length" and (a.compare or a.parts or a.places or a.services):
    fail("--compare, --parts, --places and --services need --mode query-length")
if a.min_words < 1:
    fail("--min-words must be 1 or more")
try:
    rows, info = load(a.export, a.ctr_format, need_ctr=a.mode == "opportunities")
except (GscError, OSError) as e:
    fail(e)
for w in info["warnings"]:
    print("WARNING:", w)
isb = brand_matcher(a.brand, a.brand_regex)
inc = a.regex or (PRESETS[a.regex_preset] if a.regex_preset else "")
filters = []
for label, rx in (("include", inc), ("exclude", a.exclude_regex)):
    if not rx:
        continue
    if len(rx) > FILTER_LIMIT:
        fail(f"the {label} pattern is {len(rx)} characters; Search Console filters are limited to {FILTER_LIMIT:,}")
    try:
        re.compile(rx)
    except re.error as e:
        fail(f"bad {label} pattern: {e}")
    filters.append(f"{label} /{rx}/")


def keep(rs):
    if inc:
        rs = [r for r in rs if re.search(inc, r["query"] or r["key"])]
    if a.exclude_regex:
        rs = [r for r in rs if not re.search(a.exclude_regex, r["query"] or r["key"])]
    return rs


n_before = len(rows)
rows = keep(rows)
envelope = f"Coverage: {n_before} rows read ({info['source']}, dimensions {','.join(info['dims'])}); {len(rows)} after filters" + (f" [{'; '.join(filters)}]" if filters else " [no filters]") + (". POSSIBLY TRUNCATED, see warning above." if info["warnings"] else ".")
print(envelope + "\n")

if a.mode == "ai-share":
    if not a.ai:
        fail("--mode ai-share needs --ai FILE (the generativeAi-scope export)")
    try:
        ai_rows, ai_info = load(a.ai, a.ctr_format, need_ctr=False)
    except (GscError, OSError) as e:
        fail(e)
    for w in ai_info["warnings"]:
        print("WARNING (AI file):", w)
    ai_rows = keep(ai_rows)
    d_imp, d_clk = sum(r["imp"] for r in rows), sum(r["clicks"] for r in rows)
    a_imp, a_clk = sum(r["imp"] for r in ai_rows), sum(r["clicks"] for r in ai_rows)
    if not d_imp:
        fail("the default-scope export has no impressions")
    if a_imp > d_imp:
        print("WARNING: AI impressions exceed default impressions. Check that the two exports cover the same dates, dimensions and filters; AI rows should be a subset.")
    print(f"AI-scope rows: {len(ai_rows)} ({ai_info['source']}). AI rows are a subset of the default rows, so they are never added to the default totals.")
    print(f"AI share of impressions: {a_imp / d_imp * 100:.1f}%  ({a_imp:.0f} of {d_imp:.0f})")
    print(f"AI share of clicks: {(a_clk / d_clk * 100) if d_clk else 0:.1f}%  ({a_clk:.0f} of {d_clk:.0f})")
    d_ctr, a_ctr = d_clk / d_imp * 100, (a_clk / a_imp * 100 if a_imp else 0)
    print(f"CTR: AI {a_ctr:.2f}% vs overall {d_ctr:.2f}%")
    zero = sorted([r for r in ai_rows if r["imp"] > 0 and r["clicks"] == 0], key=lambda r: -r["imp"])
    print(f"\nAI-visible with zero AI clicks: {len(zero)}")
    for r in zero[:a.top]:
        print(f"   imp {r['imp']:6.0f}  {r['key'][:90]}")
    print("\nAI Overviews and AI Mode cannot be separated in this data, and position is not reported for AI rows. Appearing is not the same as being clicked: use this as a visibility signal, not a ranking.")
    sys.exit(0)

if a.mode == "page-query":
    if not all(d in info["dims"] for d in ("query", "page")) or not any(r["query"] and r["page"] for r in rows):
        fail("page-query mode needs rows with both query and page (API or MCP JSON with dimensions query,page)")
    by_q = {}
    for r in rows:
        if r["imp"] > 0 and r["query"] and r["page"]:
            by_q.setdefault(r["query"], {}).setdefault(r["page"], [0, 0, 0])
            agg = by_q[r["query"]][r["page"]]; agg[0] += r["imp"]; agg[1] += r["clicks"]; agg[2] = r["pos"]
    multi = {q: p for q, p in by_q.items() if len(p) >= 2 and not isb(q)}
    print(f"{len(multi)} non-brand quer{'y' if len(multi) == 1 else 'ies'} with 2 or more URLs getting impressions\n")
    for q, pages in sorted(multi.items(), key=lambda kv: -sum(v[0] for v in kv[1].values()))[:a.top]:
        print(f"== {q}")
        for p, (imp, clk, pos) in sorted(pages.items(), key=lambda kv: -kv[1][0]):
            print(f"   imp {imp:6.0f}  clicks {clk:4.0f}  pos {pos:5.1f}  {p[:90]}")
    print("\nCandidates only. Two URLs can rightly share a query (a service page and a guide). Merge or differentiate after a human read.")
    sys.exit(0)

BUCKETS = (("1 to 3 words", 1, 3), ("4 to 6 words", 4, 6), ("7 to 9 words", 7, 9), ("10 or more words", 10, 10 ** 6))


def by_query(rs):
    """One entry per query (page splits added together), brand queries set apart. Rows with no query text are kept under ""."""
    out, brand = {}, [0, 0, 0]
    for r in rs:
        q = " ".join(r["query"].split())
        if q and isb(q):
            brand[0] += 1; brand[1] += r["clicks"]; brand[2] += r["imp"]
            continue
        e = out.setdefault(q, dict(q=q, clicks=0, imp=0, pos_imp=0, weighted=0))
        e["clicks"] += r["clicks"]; e["imp"] += r["imp"]
        if r["pos"] > 0:  # 0 means the export had no position
            e["pos_imp"] += r["imp"]; e["weighted"] += r["pos"] * r["imp"]
    return out, brand


def totals(entries):
    t = {k: sum(e[k] for e in entries) for k in ("clicks", "imp", "pos_imp", "weighted")}
    return dict(n=sum(1 for e in entries if e["q"]), clicks=t["clicks"], imp=t["imp"],
                ctr=t["clicks"] / t["imp"] * 100 if t["imp"] else None, pos=t["weighted"] / t["pos_imp"] if t["pos_imp"] else None)


def buckets(qs):
    res = [(name, totals([e for e in qs.values() if e["q"] and lo <= len(e["q"].split()) <= hi])) for name, lo, hi in BUCKETS]
    if "" in qs:
        res.append(("no query text", totals([qs[""]])))
    return res + [("Total", totals(list(qs.values())))]


def fmt(v, spec, suffix=""):
    return "n/a" if v is None else format(v, spec) + suffix


# Word lists for --parts. A guess from words alone; anything not listed stays in the leftover words.
PHRASES = {
    "price": "cost|costs|price|prices|pricing|quote|quotes|fee|fees|rate|rates|cheap|affordable|per hour|budget",
    "timing": "how long|how soon|after hours|same day|next day|open now|right now|emergency|urgent|urgently|asap|today|tonight|tomorrow|now|weekend|weekends|saturday|sunday|public holiday|24 hour|24 hours|24/7|when",
    "comparison": "compared to|compared with|difference between|better than|instead of|vs|versus|or|compare|comparison|best|better|alternative|alternatives|review|reviews",
    "place": "near me|nearby|near by|in my area|local|sydney|melbourne|brisbane|perth|adelaide|canberra|hobart|darwin|nsw|vic|qld|tas",
    "service": "it support|it service|it services|repair|repairs|install|installation|installer|replace|replacement|service|services|servicing|support|cleaning|clean|inspection|maintenance|removal|setup|set up|audit",
}
CLAUSE_CUES = {"if", "without", "after", "before", "because", "not", "no", "won't", "wont", "can't", "cant", "doesn't", "doesnt"}
STATE_WORDS = {"leaking", "leak", "broken", "blocked", "cracked", "damaged", "stopped", "burst", "faulty", "old", "rental", "strata", "insurance"}
# "how much" is a price question only before these words or at the end ("how much water" is not).
HOW_MUCH_NEXT = {"to", "does", "do", "is", "are", "for", "would", "will", "should", "can", "did", "a", "an", "it"}
STATES = {"nsw", "vic", "qld", "tas", "sa", "wa", "nt", "act"}
CONDITION_STOPS = {"in", "near", "at", "for"}  # a condition ends here, so a suburb after it is not swallowed
FILLER = set("a an the i my me we our us you your it its is are am be been do does did can could should would will of to in on at for and with "
             "from this that these there what how which who why where have has had need needs get some any".split())


def split_parts(query, places="", services=""):
    """Return ({part: [phrases]}, leftover words)."""
    toks = [t for t in (w.strip(".,?!;:()[]\"'-\u2013\u2014\u201c\u201d\u2018") for w in query.lower().replace("\u2019", "'").split())
            if any(c.isalnum() for c in t)]
    used, found = [None] * len(toks), []

    def claim(part, i, j):
        used[i:j] = [part] * (j - i)
        found.append((i, part, " ".join(toks[i:j])))

    lists = dict(PHRASES)
    for part, extra in (("place", places), ("service", services)):
        lists[part] += "".join("|" + " ".join(x.lower().split()) for x in extra.split(",") if x.strip())
    for words, part in sorted(((ph.split(), part) for part, v in lists.items() for ph in v.split("|")), key=lambda x: -len(x[0])):
        n = len(words)
        for i in range(len(toks) - n + 1):
            if toks[i:i + n] == words and not any(used[i:i + n]):
                claim(part, i, i + n)
    for i, t in enumerate(toks):
        if toks[i:i + 2] == ["how", "much"] and not any(used[i:i + 2]) and (i + 2 == len(toks) or toks[i + 2] in HOW_MUCH_NEXT):
            claim("price", i, i + 2)
    for i, t in enumerate(toks):
        if used[i]:
            continue
        if t.startswith("$"):
            claim("price", i, i + 1)
        elif re.fullmatch(r"\d{4}", t):
            # A bare number may be a postcode, a year, a model or a size, so it needs a cue to count as a place.
            prev, nxt, n = toks[i - 1] if i else "", toks[i + 1] if i + 1 < len(toks) else "", int(t)
            if (prev == "postcode" or nxt in STATES or (i and used[i - 1] == "place" and not 2020 <= n <= 2035)
                    or (prev == "in" and not 1900 <= n <= 2035)):
                claim("place", i, i + 1)
    for i, t in enumerate(toks):
        if t in CLAUSE_CUES and not used[i]:
            j = i + 1
            while j < len(toks) and j < i + 5 and not used[j] and toks[j] not in CLAUSE_CUES | CONDITION_STOPS:
                j += 1
            claim("condition", i, j)
    for i, t in enumerate(toks):
        if t in STATE_WORDS and not used[i]:
            claim("condition", i, i + 1)
    parts = {}
    for _, part, text in sorted(found):
        parts.setdefault(part, []).append(text)
    return parts, [t for t, u in zip(toks, used) if not u and t not in FILLER]


QUESTIONS = (("service", "Does the page cover this work?"), ("place", "Does the page say you serve this place?"),
             ("price", "Does the page answer the price question (a range or what drives cost, owner approved)?"),
             ("timing", "Does the page answer the timing question?"), ("condition", "Does the page deal with this situation?"),
             ("comparison", "Does the page compare the options?"))

def check_export(rs, name):
    """Stop rather than print zeros or URL "queries" from an export of the wrong shape."""
    if rs and not any(r["imp"] > 0 for r in rs):
        fail(f"{name} has no impressions: check for a missing or renamed Impressions column")
    if rs and all(r["query"].startswith(("http://", "https://")) for r in rs):
        fail(f'{name} has URLs where queries should be. Add "dimensions" to the JSON, or export the queries table')


if a.mode == "query-length":
    if not any(r["query"] for r in rows):
        fail("query-length mode needs rows with a query (Queries.csv, or API or MCP JSON with a query dimension)")
    check_export(rows, "the export")
    qs, brand = by_query(rows)
    old = None
    if a.compare:
        try:
            old_rows, old_info = load(a.compare, a.ctr_format, need_ctr=False)
        except (GscError, OSError) as e:
            fail(e)
        for w in old_info["warnings"]:
            print("WARNING (previous file):", w)
        old_rows = keep(old_rows)
        if not any(r["query"] for r in old_rows):
            fail("the --compare export has no rows with a query (after filters)")
        check_export(old_rows, "the --compare export")
        old_qs, old_brand = by_query(old_rows)
        old = dict(buckets(old_qs))
    print(f"{'Words':18}{'Queries':>8}{'Clicks':>9}{'Impr':>10}{'CTR':>9}{'Avg pos':>9}")
    cur = buckets(qs)
    for name, t in cur:
        print(f"{name:18}{t['n']:8}{t['clicks']:9.0f}{t['imp']:10.0f}{fmt(t['ctr'], '.1f', '%'):>9}{fmt(t['pos'], '.1f'):>9}")
    if brand[0]:
        print(f"Brand rows left out: {brand[0]} (clicks {brand[1]:.0f}, impressions {brand[2]:.0f}). Total plus brand equals the file after filters.")
    if old is not None:
        print(f"\nChange against {os.path.basename(a.compare)} (this export minus the previous one; a lower position number is better)")
        print(f"{'Words':18}{'Queries':>8}{'Clicks':>9}{'Impr':>10}{'CTR pts':>9}{'Avg pos':>9}")
        names = [n for n, _ in cur]
        names[-1:-1] = [n for n in old if n not in names]
        cur_d, zero = dict(cur), totals([])
        for name in names:
            t, o = cur_d.get(name, zero), old.get(name, zero)
            d_ctr = None if None in (t["ctr"], o["ctr"]) else t["ctr"] - o["ctr"]
            d_pos = None if None in (t["pos"], o["pos"]) else t["pos"] - o["pos"]
            print(f"{name:18}{t['n'] - o['n']:+8}{t['clicks'] - o['clicks']:+9.0f}{t['imp'] - o['imp']:+10.0f}{fmt(d_ctr, '+.1f'):>9}{fmt(d_pos, '+.1f'):>9}")
        if old_brand[0]:
            print(f"Brand rows left out of the previous export: {old_brand[0]} (clicks {old_brand[1]:.0f}, impressions {old_brand[2]:.0f}).")
        split = lambda rs: any(r["page"] and r["query"] for r in rs)
        if split(rows) != split(old_rows):
            print("WARNING: only one export is split by page, so impressions are not like for like. Export both the same way.")
        print("Compare equal date ranges and the same export type and filters.")
    print("\nSearch Console leaves rare queries out of its tables, so long-query totals are always understated. These totals cover the rows in the export, not the whole property.")
    if "page" in info["dims"] and any(r["page"] for r in rows):
        print("Rows split by page were added together per query, so impressions can differ from a query-only export.")
    if a.parts:
        long_q = sorted((e for e in qs.values() if e["q"] and len(e["q"].split()) >= a.min_words), key=lambda e: (-e["imp"], e["q"]))
        print(f"\n== Likely parts of {len(long_q)} quer{'y' if len(long_q) == 1 else 'ies'} with {a.min_words} or more words (showing {min(len(long_q), max(a.top, 0))} by impressions)")
        print("   A word-list guess, not Google's reading of the query. Check each part against the page by hand. Pages are not scored.")
        for e in long_q[:max(a.top, 0)]:
            parts, left = split_parts(e["q"], a.places, a.services)
            print(f"\n{e['q'][:160]}  (imp {e['imp']:.0f}, clicks {e['clicks']:.0f})")
            for part, question in QUESTIONS:
                if part in parts:
                    print(f"   {part.title()}: {'; '.join(parts[part])[:100]}. {question}")
            if left:
                print(f"   Not classified: {', '.join(left)[:120]}. Often the service or the place: what are these asking, and does the page answer it?")
        print("\nImprove the page that already fits. Do not build a page per query: that risks Google's scaled content abuse policy (references/20).")
    sys.exit(0)

nb = [r for r in rows if not isb(r["key"])]
print(f"{len(rows)} rows ({info['source']}); brand rows: {len(rows)-len(nb)}; non brand clicks {sum(r['clicks'] for r in nb):.0f} of {sum(r['clicks'] for r in rows):.0f}\n")


def show(title, items, note):
    print(f"== {title}\n   {note}")
    for r in items[:a.top]:
        print(f"   pos {r['pos']:5.1f}  imp {r['imp']:6.0f}  clicks {r['clicks']:4.0f}  ctr {r['ctr']:5.1f}%  {r['key'][:80]}")
    print()


show("Striking distance (position 8 to 20)", sorted([r for r in nb if 8 <= r["pos"] <= 20 and r["imp"] >= 10], key=lambda r: -r["imp"]), "Improve the page, add internal links and proof. Biggest lift for least work.")
show("Seen but not clicked (position 1 to 10, low CTR)", sorted([r for r in nb if r["pos"] <= 10 and r["imp"] >= 30 and r["ctr"] < 2.0], key=lambda r: -r["imp"]), "Rewrite title and description around the real offer. Check the results page for an intent mismatch.")
show("Impressions, no clicks", sorted([r for r in nb if r["clicks"] == 0 and r["imp"] >= 20], key=lambda r: -r["imp"]), "Either the page does not match the intent or a new page is needed.")
show("Deep (position over 20) with real demand", sorted([r for r in nb if r["pos"] > 20 and r["imp"] >= 20], key=lambda r: -r["imp"]), "Needs a dedicated page or a major upgrade. Check commercial value before building.")
print("Impressions are measured. Any extra leads from fixing these are an estimate, so label them as such.")
