#!/usr/bin/env python3
"""Check whether AI search and assistant crawlers can reach a site: robots.txt rules per bot, then a live fetch with each bot's user agent.
Usage: ai_crawler_check.py https://example.com.au [--urls urls.txt] [--max-urls 15] [--bots OAI-SearchBot,PerplexityBot]
                           [--robots-file robots.txt] [--no-fetch] [--data data/ai-bots.json]
Why: a firewall or security plugin (Cloudflare, Wordfence, Sucuri and similar) can silently block OAI-SearchBot or PerplexityBot,
which removes a business from those answers while the site still looks fine to the owner.
What it does:
 1. Reads robots.txt and evaluates each bot with RFC 9309 rules: the most specific named group replaces the * group, the longest matching
    rule wins, a tie goes to allow, a 4xx robots.txt means no restrictions, a 5xx or unreachable robots.txt may be treated as block-all.
 2. Reports by purpose: search (appear in answers), user-fetch (a person asked about your page), training (model training).
    FAIL if a search bot (OAI-SearchBot, Claude-SearchBot, PerplexityBot, Bingbot, Googlebot) is blocked from the key URLs.
    Blocking a training bot is a business choice, not a lead problem. Google-Extended does not affect Google Search or AI Overviews.
 3. Fetches up to --max-urls key URLs (the home page plus the sitemap or your list) as a normal browser, then with each search bot's user agent,
    and compares status, final URL, size and text. It flags firewall challenge pages, redirects, a different status, more than 30% less text,
    and a different noindex or title.
 4. Notes a Cloudflare managed robots.txt block and Content-Signal lines, and nosnippet or max-snippet:0.
Limit: this changes only the User-Agent header from your own IP. A firewall that verifies real bots by IP address (published IP lists)
cannot be tested this way; check its logs too. Never block crawlers by IP without checking the vendors' current IP lists, and never IP-block
a search crawler you want to appear in.
Exit: 0 no FAIL, 1 at least one FAIL, 2 unusable input (site not reachable, no robots file)."""
import sys, os, re, json, argparse, urllib.request, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import decode_bytes, read_text_any, parse

HERE = os.path.dirname(os.path.abspath(__file__))
BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
SEARCH_BOTS = ["OAI-SearchBot", "Claude-SearchBot", "PerplexityBot", "Bingbot", "Googlebot"]
DEFAULT_BOTS = ["OAI-SearchBot", "Claude-SearchBot", "PerplexityBot", "Bingbot", "Googlebot", "ChatGPT-User", "Claude-User", "Perplexity-User",
                "Google-Agent", "GPTBot", "ClaudeBot", "Google-Extended"]
UA_STRINGS = {  # the product token inside a realistic user agent; the vendors publish fuller strings
    "OAI-SearchBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; OAI-SearchBot/1.0; +https://openai.com/searchbot",
    "Claude-SearchBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Claude-SearchBot/1.0; +Claude-SearchBot@anthropic.com)",
    "PerplexityBot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; PerplexityBot/1.0; +https://perplexity.ai/perplexitybot)",
    "Bingbot": "Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; bingbot/2.0; +http://www.bing.com/bingbot.htm) Chrome/116.0.1938.76 Safari/537.36",
    "Googlebot": "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
}
CHALLENGE = [  # (marker, who)
    (r"just a moment\.\.\.", "Cloudflare challenge"), (r"attention required! \| cloudflare", "Cloudflare block page"), (r"cf-chl|cf_chl_", "Cloudflare challenge"),
    (r"checking your browser", "browser check"), (r"your access to this site has been limited", "Wordfence"), (r"access denied - sucuri|sucuri website firewall", "Sucuri"),
    (r"_incapsula_|request unsuccessful\. incapsula", "Imperva Incapsula"), (r"pardon our interruption", "Imperva"), (r"datadome", "DataDome"),
    (r"perimeterx|px-captcha", "PerimeterX"), (r"enable javascript and cookies to continue", "JavaScript challenge"), (r"akamai.*reference #", "Akamai block"),
    (r"you have been blocked", "firewall block page"), (r"verify you are human", "human verification"),
]


# ---------- robots.txt (RFC 9309) ----------
def parse_robots(text):
    """Return list of groups: {'agents': [lowercase tokens], 'rules': [(allow, pattern)]}. Consecutive User-agent lines share a group."""
    groups, cur, last_was_agent = [], None, False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = (x.strip() for x in line.split(":", 1)); k = k.lower()
        if k == "user-agent":
            if not last_was_agent or cur is None:
                cur = {"agents": [], "rules": []}; groups.append(cur)
            cur["agents"].append(v.lower()); last_was_agent = True
        elif k in ("allow", "disallow"):
            last_was_agent = False
            if cur is not None:
                cur["rules"].append((k == "allow", v))
        else:
            last_was_agent = False
    return groups


def rule_matches(pattern, path):
    if pattern == "":
        return False
    regex = re.escape(pattern).replace(r"\*", ".*")
    if regex.endswith(r"\$"):
        regex = regex[:-2] + "$"
    return re.match(regex, path) is not None


def group_for(groups, token):
    token = token.lower()
    named = [g for g in groups if token in g["agents"]]
    chosen, used = (named, token) if named else ([g for g in groups if "*" in g["agents"]], "*")
    rules = [r for g in chosen for r in g["rules"]]
    return rules, used


def allowed(groups, token, path):
    """Return (allowed, group_used, matching_rule). Longest matching pattern wins; a tie goes to allow."""
    rules, used = group_for(groups, token)
    best = None
    for is_allow, pat in rules:
        if rule_matches(pat, path):
            key = (len(pat.replace("*", "").replace("$", "")), is_allow)
            if best is None or key > best[0]:
                best = (key, is_allow, pat)
    if best is None:
        return True, used, None
    return best[1], used, f"{'Allow' if best[1] else 'Disallow'}: {best[2]}"


# ---------- fetching ----------
def get(url, ua, timeout=20):
    """Return (status, final_url, headers_lowercase, body_text). Never raises; status 0 = no response."""
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8", "Accept-Language": "en-AU,en;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = decode_bytes(r.read(2_000_000), r.headers.get_content_charset())
            return r.status, r.geturl(), {k.lower(): v for k, v in r.headers.items()}, body
    except urllib.error.HTTPError as e:
        try:
            body = decode_bytes(e.read(500_000), None)
        except Exception:
            body = ""
        return e.code, url, {k.lower(): v for k, v in (e.headers or {}).items()}, body
    except Exception:
        return 0, url, {}, ""


def challenge_of(status, headers, body):
    if headers.get("cf-mitigated", "").lower() == "challenge":
        return "Cloudflare challenge (cf-mitigated header)"
    low = body[:60000].lower()
    for pat, who in CHALLENGE:
        if re.search(pat, low):
            return who
    return ""


def page_facts(body, headers):
    p = parse(body) if body else None
    words = len(p.words()) if p else 0
    meta = (p.meta.get("robots", "") if p else "").lower()
    xr = headers.get("x-robots-tag", "").lower()
    return {"words": words, "title": (p.title.strip() if p else ""), "noindex": "noindex" in meta or "noindex" in xr,
            "nosnippet": any(t in meta + " " + xr for t in ("nosnippet", "max-snippet:0")), "bytes": len(body)}


def key_urls(base, urls_file, limit):
    urls = [base.rstrip("/") + "/"]
    if urls_file:
        urls += [u for u in read_text_any(urls_file).split() if u.startswith("http")]
    else:
        st, _, _, body = get(base.rstrip("/") + "/sitemap.xml", BROWSER_UA)
        if st == 200:
            locs = re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", body)
            urls += [u for u in locs if not u.endswith(".xml")]
    seen, out = set(), []
    for u in urls:
        if u not in seen:
            seen.add(u); out.append(u)
    return out[:limit]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("site"); ap.add_argument("--urls"); ap.add_argument("--max-urls", type=int, default=15)
    ap.add_argument("--bots"); ap.add_argument("--robots-file"); ap.add_argument("--no-fetch", action="store_true")
    ap.add_argument("--data", default=os.path.join(HERE, "..", "data", "ai-bots.json"))
    a = ap.parse_args()
    base = a.site if a.site.startswith("http") else "https://" + a.site
    try:
        data = json.load(open(a.data, encoding="utf-8"))["bots"]
    except (OSError, ValueError, KeyError) as e:
        print(f"error: cannot read bot data {a.data}: {e}", file=sys.stderr); return 2
    bots = [b.strip() for b in a.bots.split(",")] if a.bots else DEFAULT_BOTS
    fails, warns = 0, 0
    # robots.txt
    robots_note = ""
    if a.robots_file:
        robots_text, rstatus = read_text_any(a.robots_file), 200
    else:
        rstatus, _, _, robots_text = get(urllib.parse.urljoin(base, "/robots.txt"), BROWSER_UA)
        if rstatus == 0:
            print(f"error: could not reach {base}", file=sys.stderr); return 2
    if rstatus >= 500:
        robots_note = f"robots.txt returned {rstatus}: crawlers may treat the whole site as blocked until it recovers"
        robots_text = "User-agent: *\nDisallow: /\n"
    elif rstatus >= 400:
        robots_note = f"robots.txt returned {rstatus}: no restrictions (a missing file allows everything)"; robots_text = ""
    groups = parse_robots(robots_text)
    print(f"AI crawler check for {base}  (robots.txt status {rstatus})")
    if robots_note: print("  " + robots_note)
    urls = [base.rstrip("/") + "/"] if a.no_fetch else key_urls(base, a.urls, a.max_urls)
    paths = ["/"] + sorted({urllib.parse.urlparse(u).path or "/" for u in urls[1:]})
    print("\nRobots.txt rules by purpose (checked on the home page and %d other path(s)):" % (len(paths) - 1))
    by_purpose = {"search": [], "user-fetch": [], "training": [], "other": []}
    for b in bots:
        info = data.get(b, {}); purpose = info.get("purpose", "other"); by_purpose.setdefault(purpose, []).append(b)
    for purpose in ("search", "user-fetch", "training", "other"):
        for b in by_purpose.get(purpose, []):
            info = data.get(b, {}); blocked = []
            for path in paths:
                ok, used, rule = allowed(groups, b, path)
                if not ok: blocked.append((path, rule))
            group = "its own group" if used != "*" else "the * group"
            honours = info.get("robots", "unknown")
            if honours == "may-ignore": honours += " (user-triggered fetch; the vendor says robots.txt may not apply)"
            elif honours == "unclear": honours += " (sources disagree)"
            if not blocked:
                print(f"  OK    {purpose:10} {b:18} allowed ({group}); robots: {honours}")
                continue
            where = "the whole site" if any(p == "/" for p, _ in blocked) else f"{len(blocked)} key path(s)"
            if b in SEARCH_BOTS or purpose == "search":
                fails += 1
                print(f"  FAIL  {purpose:10} {b:18} BLOCKED from {where} ({blocked[0][1]}, {group}). This removes the site from that engine's answers.")
            elif purpose == "user-fetch":
                warns += 1
                extra = " This bot may ignore robots.txt, so the block may not work." if honours.startswith(("may-ignore", "unclear")) else " Blocking stops it fetching pages when a person asks about the site."
                print(f"  WARN  {purpose:10} {b:18} blocked from {where} ({group}).{extra}")
            else:
                print(f"  note  {purpose:10} {b:18} blocked from {where}: a training opt-out is a business choice, not a lead problem")
    low = robots_text.lower()
    if "cloudflare managed" in low or "content-signal" in low:
        sig = re.findall(r"(?im)^\s*content-signal\s*:\s*(.+)$", robots_text)
        print("\nCloudflare managed robots.txt / Content-Signal found: " + (f"{'; '.join(s.strip() for s in sig)}. " if sig else "") +
              "Check the AI bots above: a managed block can disallow AI crawlers you want (it is a Cloudflare setting, not a file you edit by hand).")
    if not a.no_fetch:
        print(f"\nLive fetch of {len(urls)} URL(s) as a browser and as each search bot (user agent only, from this computer's IP):")
        for u in urls:
            bs, bf, bh, bb = get(u, BROWSER_UA); bfacts = page_facts(bb, bh)
            line = f"  {u}  browser: {bs}, {bfacts['words']} words" + (", noindex" if bfacts["noindex"] else "") + (", nosnippet or max-snippet:0" if bfacts["nosnippet"] else "")
            print(line)
            if bfacts["nosnippet"]:
                print("      note: nosnippet or max-snippet:0 stops Google using the text in results and AI features (references/20); fine only if intended.")
            for b in [x for x in bots if x in SEARCH_BOTS]:
                s, f, h, body = get(u, UA_STRINGS.get(b, f"Mozilla/5.0 (compatible; {b}/1.0)")); facts = page_facts(body, h)
                issues = []
                ch = challenge_of(s, h, body)
                if ch: issues.append(f"firewall challenge ({ch})")
                if s != bs: issues.append(f"status {s} (browser got {bs})")
                if f.rstrip("/") != bf.rstrip("/"): issues.append(f"redirected to {f}")
                if bfacts["words"] and facts["words"] < bfacts["words"] * 0.7 and not ch: issues.append(f"{facts['words']} words vs {bfacts['words']} (over 30% less text)")
                if facts["noindex"] != bfacts["noindex"]: issues.append("noindex differs from the browser view")
                if bfacts["title"] and facts["title"] and facts["title"] != bfacts["title"] and not ch: issues.append(f"title differs ({facts['title'][:40]})")
                if issues:
                    fails += 1 if (ch or s in (401, 403, 429, 503) or s == 0) else 0
                    warns += 0 if (ch or s in (401, 403, 429, 503) or s == 0) else 1
                    tag = "FAIL" if (ch or s in (401, 403, 429, 503) or s == 0) else "WARN"
                    print(f"      {tag}  {b}: " + "; ".join(issues))
    print("\nSummary: %d FAIL, %d WARN." % (fails, warns))
    print("Do not fix a block by IP-blocking or allow-listing guesses: use the vendor's published IP lists (OpenAI https://openai.com/searchbot.json and "
          "https://openai.com/gptbot.json, Perplexity https://www.perplexity.ai/perplexitybot.json, Google and Bing via their crawler documentation) and the firewall's "
          "own verified-bot setting. Never IP-block a crawler you want to appear in.")
    print("A pass here shows user agent rules only. Check the firewall's event log for real bot traffic. Training opt-outs and AI search visibility are separate decisions (references/12).")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
