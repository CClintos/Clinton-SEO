#!/usr/bin/env python3
"""Which search and AI bots actually fetch the site, from Apache or Nginx "combined" access logs
(cPanel: Raw Access). Usage:
bot_log_check.py LOG [LOG ...] [--money money.txt] [--no-dns] [--csv hits.csv]

LOG may be gzipped. --money is a file of money pages, one path or URL per line; the report shows which of
them bots fetched and which they never did (in these logs only: check the date range printed).
Googlebot and Bingbot claims are checked by reverse DNS plus a forward lookup of the returned name
(googlebot.com or google.com; search.msn.com). "unverified" means the check failed: it may be a spoofed
user agent or a DNS fault. --no-dns skips the check ("not checked"). Other bots are identified by user agent
only, which anyone can fake.
403, 429 and 5xx answers to bots are flagged. Logs hold visitor IP addresses: keep them out of any repo and
delete them when the job is done.

For a graphical view, GoAccess (MIT; on Windows through WSL or Cygwin) or Screaming Frog Log File Analyser
(free mode is limited, reported as 1,000 log events (unverified)) can read the same files."""
import sys, re, csv, gzip, argparse, socket, collections, urllib.parse
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _common  # noqa: E402,F401  (safe console output)

BOTS = ["Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot",
        "PerplexityBot", "Applebot", "Google-Agent"]
DNS_SUFFIX = {"Googlebot": (".googlebot.com", ".google.com"), "Bingbot": (".search.msn.com",)}
Q = r'"((?:[^"\\]|\\.)*)"'
LINE = re.compile(r'^(\S+) \S+ .*?\[([^\]]+)\] ' + Q + r' (\d{3}) \S+ ' + Q + " " + Q)


def bot_of(ua):
    low = ua.lower()
    for b in BOTS:
        if b.lower() in low:
            return b
    return None


def verify(ip, bot):
    """'verified' or 'unverified' for Googlebot and Bingbot: reverse DNS, then forward-confirm."""
    try:
        host = socket.gethostbyaddr(ip)[0].rstrip(".").lower()
        if not host.endswith(DNS_SUFFIX[bot]):
            return "unverified"
        return "verified" if ip in {i[4][0] for i in socket.getaddrinfo(host, None)} else "unverified"
    except OSError:
        return "unverified"


def path_of(url):
    """Path without query or fragment, with no trailing slash, for matching."""
    p = urllib.parse.urlsplit(url).path if "://" in url else url.split("?")[0].split("#")[0]
    return "/" + p.strip("/")


def read_lines(path):
    with open(path, "rb") as f:
        magic = f.read(2)
    opener = gzip.open if magic == b"\x1f\x8b" else open
    with opener(path, "rt", encoding="utf-8", errors="replace") as f:
        yield from f


def parse_logs(paths, dns=True):
    """Return (hits, total_lines, unparsed, first_date, last_date). Each hit: bot, ip, path, status, state."""
    hits, total, bad, cache, dates = [], 0, 0, {}, []
    for p in paths:
        for line in read_lines(p):
            total += 1
            m = LINE.match(line)
            if not m:
                bad += 1; continue
            ip, when, request, status, _, ua = m.groups()
            dates = [dates[0] if dates else when, when]
            bot = bot_of(ua)
            if not bot:
                continue
            state = ""
            if bot in DNS_SUFFIX:
                if not dns:
                    state = "not checked"
                else:
                    if (ip, bot) not in cache:
                        cache[(ip, bot)] = verify(ip, bot)
                    state = cache[(ip, bot)]
            parts = request.split()
            hits.append({"bot": bot, "ip": ip, "path": parts[1] if len(parts) > 1 else request, "status": int(status), "state": state})
    return hits, total, bad, (dates[0] if dates else ""), (dates[1] if dates else "")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Bot hits from combined access logs.")
    ap.add_argument("logs", nargs="+"); ap.add_argument("--money"); ap.add_argument("--no-dns", action="store_true"); ap.add_argument("--csv")
    a = ap.parse_args(argv)
    try:
        hits, total, bad, first, last = parse_logs(a.logs, not a.no_dns)
        money = [path_of(l.strip()) for l in _common.read_text_any(a.money).splitlines() if l.strip() and not l.startswith("#")] if a.money else []
    except (OSError, EOFError) as e:
        print("error:", e, file=sys.stderr); return 2
    print(f"{total} lines, {bad} not in combined format, {len(hits)} bot hits. First line {first or '-'}, last line read {last or '-'}.")
    if total and bad == total:
        print("error: no line matched the combined log format (the user agent field is needed)", file=sys.stderr); return 2
    good = [h for h in hits if h["state"] != "unverified"]
    spoof = [h for h in hits if h["state"] == "unverified"]
    print("\nHits per bot:")
    for bot in BOTS:
        mine = [h for h in hits if h["bot"] == bot]
        states = collections.Counter(h["state"] for h in mine if h["state"])
        codes = collections.Counter(h["status"] for h in mine if h["state"] != "unverified")
        print(f"  {bot}: {len(mine)}" + (" (" + ", ".join(f"{n} {s}" for s, n in sorted(states.items())) + ")" if states else "")
              + ("  status " + ", ".join(f"{c}: {n}" for c, n in sorted(codes.items())) if codes else ""))
    if spoof:
        print("\nClaimed Googlebot or Bingbot but not verified (left out of the figures below):")
        for (ip, bot), n in collections.Counter((h["ip"], h["bot"]) for h in spoof).most_common(10):
            print(f"  unverified {bot} from {ip}: {n} hit(s)")
    top = collections.Counter((h["bot"], h["path"], h["status"]) for h in good)
    print("\nTop URLs by bot and status:")
    for bot in BOTS:
        for (b, path, st), n in [x for x in top.most_common() if x[0][0] == bot][:5]:
            print(f"  {b}  {st}  {n}  {path[:100]}")
    errs = [(k, n) for k, n in top.most_common() if k[2] in (403, 429) or k[2] >= 500]
    print(f"\nFLAG bots served 403, 429 or 5xx: {len(errs)} URL(s)")
    for (bot, path, st), n in errs[:20]:
        print(f"  {st}  {bot}  {n}x  {path[:100]}")
    if money:
        by = collections.defaultdict(collections.Counter)
        for h in good:
            if h["status"] < 400:
                by[path_of(h["path"])][h["bot"]] += 1
        print("\nMoney pages (successful or redirected fetches only):")
        for m in money:
            c = by.get(m)
            if not c:
                print(f"  FLAG never crawled by any listed bot: {m}")
            else:
                print(f"  {m}: " + ", ".join(f"{b} {n}" for b, n in c.most_common())
                      + ("" if c["Googlebot"] else "  FLAG no Googlebot fetch"))
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f); w.writerow(["bot", "url", "status", "verification", "hits"])
            for (bot, path, st, state), n in collections.Counter((h["bot"], h["path"], h["status"], h["state"]) for h in hits).most_common():
                w.writerow([bot, "'" + path if path and path[0] in "=+-@" else path, st, state, n])
        print("\nwrote", a.csv)
    return 0


if __name__ == "__main__":
    sys.exit(main())
