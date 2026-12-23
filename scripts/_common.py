"""Shared helpers (standard library only)."""
import csv, gzip, pathlib, re, sys, urllib.request, urllib.parse, urllib.error, os, datetime
from html.parser import HTMLParser

# Printing non-ASCII text to a Windows console or pipe (cp1252) must not crash a check.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass

UA = "ClintonSEO-audit/2.0 (+owner-authorised site audit)"

def decode_bytes(data, charset=None):
    """Decode bytes without silently dropping characters: declared charset, then UTF-8 (BOM aware),
    then UTF-8 with replacement characters. Never drops bytes silently."""
    for enc in [c for c in (charset, "utf-8-sig") if c]:
        try:
            return data.decode(enc)
        except (LookupError, UnicodeDecodeError):
            continue
    return data.decode("utf-8", errors="replace")


def read_text_any(path):
    """Read a text file the same way on every platform: UTF-8 (with or without BOM), falling back to
    UTF-8 with replacement characters so bad bytes show up as \ufffd instead of vanishing.
    Never depends on the Windows code page (cp1252), which turns an em dash into mojibake."""
    return decode_bytes(pathlib.Path(path).read_bytes())


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def fetch_bytes(url, timeout=20, follow=True, headers=False, limit=10_000_000):
    """Return (status, body_bytes) or, with headers=True, (status, body_bytes, headers). Never raises:
    status 0 means no response. Gzip bodies (.xml.gz sitemaps) are unpacked. follow=False returns the
    3xx response itself so callers can walk redirect chains hop by hop."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(_NoRedirect)
    st, body, hdr = 0, b"", {}
    try:
        with opener.open(req, timeout=timeout) as r:
            st, body, hdr = r.status, r.read(limit), dict(r.headers)
    except urllib.error.HTTPError as e:
        st, hdr = e.code, dict(e.headers or {})
        try:
            body = e.read(limit)
        except Exception:
            body = b""
    except Exception:
        pass
    if body[:2] == b"\x1f\x8b":
        try:
            body = gzip.decompress(body)
        except Exception:
            pass
    return (st, body, hdr) if headers else (st, body)


def fetch(url, timeout=20):
    """Return (status, final_url, headers, body_text). Never raises."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = decode_bytes(r.read(3_000_000), r.headers.get_content_charset())
            return r.status, r.geturl(), dict(r.headers), body
    except urllib.error.HTTPError as e:
        return e.code, url, dict(e.headers or {}), ""
    except Exception:
        return 0, url, {}, ""

class Page(HTMLParser):
    """Light HTML extractor: title, meta, h1, h2, canonical, links, images, forms, jsonld, text."""
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.title = ""; s.meta = {}; s.h1 = []; s.h2 = []; s.canonical = ""
        s.links = []; s.imgs = []; s.forms = []; s.jsonld = []; s.text = []
        s._tag = None; s._buf = ""; s._skip = 0; s._a = None; s._form = None
    def handle_starttag(s, t, a):
        a = dict(a)
        if t in ("script", "style", "noscript"):
            s._skip += 1
            if t == "script" and "ld+json" in (a.get("type") or ""):
                s._tag = "ld"; s._buf = ""
            return
        if t == "meta":
            k = (a.get("name") or a.get("property") or "").lower()
            if k: s.meta[k] = a.get("content", "")
        elif t == "link" and "canonical" in (a.get("rel") or "").lower():
            s.canonical = a.get("href", "")
        elif t in ("title", "h1", "h2"):
            s._tag = t; s._buf = ""
        elif t == "a":
            s._a = {"href": a.get("href") or "", "text": ""}
        elif t == "img":
            s.imgs.append(a)
        elif t == "form":
            s._form = {"action": a.get("action") or "", "method": a.get("method") or "get", "fields": 0, "submit": False}
            s.forms.append(s._form)
        elif t in ("input", "select", "textarea") and s._form is not None:
            ty = a.get("type") or "text"
            if ty in ("submit", "button", "image"): s._form["submit"] = True
            elif ty != "hidden": s._form["fields"] += 1
        elif t == "button" and s._form is not None:
            s._form["submit"] = True
    def handle_endtag(s, t):
        if t in ("script", "style", "noscript"):
            s._skip = max(0, s._skip - 1)
            if t == "script" and s._tag == "ld":
                s.jsonld.append(s._buf); s._tag = None
            return
        if t == s._tag:
            if t == "title": s.title = s._buf.strip()
            elif t == "h1": s.h1.append(s._buf.strip())
            elif t == "h2": s.h2.append(s._buf.strip())
            s._tag = None
        if t == "a" and s._a is not None:
            s.links.append(s._a); s._a = None
        if t == "form": s._form = None
    def handle_data(s, d):
        if s._tag in ("title", "h1", "h2", "ld"): s._buf += d
        if s._skip: return
        s.text.append(d)
        if s._a is not None: s._a["text"] += d
    def words(s): return re.findall(r"[A-Za-z0-9']+", " ".join(s.text))

def parse(html):
    p = Page(); p.feed(html); return p

def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def num(v, default=0.0):
    try: return float(str(v).replace(",", "").replace("%", "").replace("$", "").strip())
    except Exception: return default

def pick(row, *names):
    """Case-insensitive column pick."""
    low = {k.lower().strip(): v for k, v in row.items() if k}
    for n in names:
        if n.lower() in low: return low[n.lower()]
    return ""

def month_key(value):
    """"YYYY-MM" from a date or month cell, or "" when it cannot be read. Takes ISO dates, the day-first dates and "Dec-26" that
    Excel in Australia writes when it saves a CSV, and the 202612 or 20261203 of a GA4 export. Month-first dates are not guessed."""
    v = re.sub(r"[T ]+\d{1,2}:\d\d.*$", "", str(value or "").strip())
    m = re.match(r"(\d{4})[-/.](\d{1,2})(?!\d)", v) or re.match(r"(20\d\d)(\d\d)(?:\d\d)?$", v)
    if m:
        return f"{m.group(1)}-{int(m.group(2)):02d}" if 1 <= int(m.group(2)) <= 12 else ""
    v = re.sub(r"[-/. ]+", "/", v)
    for fmt in ("%d/%m/%Y", "%d/%m/%y", "%b/%Y", "%B/%Y", "%b/%y", "%B/%y", "%d/%b/%Y", "%d/%B/%Y", "%d/%b/%y", "%d/%B/%y"):
        try:
            return datetime.datetime.strptime(v, fmt).strftime("%Y-%m")
        except ValueError:
            pass
    return ""

def norm_host(u):
    h = urllib.parse.urlparse(u).netloc.lower()
    return h[4:] if h.startswith("www.") else h

# ---- metered API usage ledger (D2) ----
# Caps are the free quota minus a reserve we never spend. Override with caps={"tool": n}. The ledger lives outside the repo.
LEDGER_CAPS = {"serpapi": 250 - 25, "serper": 2500}
LIFETIME_TOOLS = {"serper"}


def _ledger_path(path=None):
    p = path or os.environ.get("CLINTON_SEO_LEDGER")
    if not p:
        raise LedgerError("set CLINTON_SEO_LEDGER to the usage ledger file (outside the skill repo)")
    return p


class LedgerError(Exception):
    pass


def _ledger_rows(path):
    return read_csv(path) if os.path.exists(path) else []


def ledger_used(tool, month, path=None, client=None):
    rows = _ledger_rows(_ledger_path(path))
    return sum(num(r.get("calls")) for r in rows if r.get("tool") == tool and (tool in LIFETIME_TOOLS or r.get("month") == month) and (client is None or r.get("client_code") == client))


def ledger_check(tool, calls=1, month=None, client=None, clients=0, path=None, caps=None):
    """Raise LedgerError if `calls` more would exceed the shared cap, or this client's share of it."""
    month = month or datetime.date.today().strftime("%Y-%m")
    cap = (caps or LEDGER_CAPS).get(tool)
    if cap is None:
        raise LedgerError(f"no cap set for {tool}: add one before making metered calls")
    used = ledger_used(tool, month, path)
    if used + calls > cap:
        raise LedgerError(f"{tool}: {used:.0f} of {cap} used in {month}; {calls} more would exceed the shared cap")
    if client and clients > 0:
        share = cap // clients
        mine = ledger_used(tool, month, path, client)
        if mine + calls > share:
            raise LedgerError(f"{tool}: client {client} has used {mine:.0f} of its {share} share in {month}")
    return cap - used - calls


def ledger_append(tool, client, calls=1, cost=0.0, month=None, path=None):
    p = _ledger_path(path)
    new = not os.path.exists(p)
    with open(p, "a", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["month", "tool", "client_code", "calls", "cost_aud"])
        w.writerow([month or datetime.date.today().strftime("%Y-%m"), tool, client, calls, f"{cost:.2f}"])

# ---- Australian time (J1) ----
# Windows often has no tz database without the tzdata package, so there is a small built-in rule as well (valid from 2008):
# NSW and SA are on daylight saving from the first Sunday in October to the first Sunday in April; QLD and WA never are.
TZ_ZONES = {"sydney": "Australia/Sydney", "brisbane": "Australia/Brisbane", "perth": "Australia/Perth",
            "adelaide": "Australia/Adelaide", "utc": "UTC"}
# name: (standard offset in minutes, standard abbreviation, daylight abbreviation or None)
_TZ_RULES = {"sydney": (600, "AEST", "AEDT"), "brisbane": (600, "AEST", None), "perth": (480, "AWST", None),
             "adelaide": (570, "ACST", "ACDT"), "utc": (0, "UTC", None)}


def parse_when(s):
    """ISO 8601 date or time. A date only stays a datetime.date; a time becomes an aware UTC datetime
    (no offset means UTC). Raises ValueError or TypeError."""
    if len(s) == 10:
        return datetime.date.fromisoformat(s)
    d = datetime.datetime.fromisoformat(s[:-1] + "+00:00" if s.endswith("Z") else s)
    return d.replace(tzinfo=datetime.timezone.utc) if d.tzinfo is None else d.astimezone(datetime.timezone.utc)


def _first_sunday(year, month):
    d = datetime.date(year, month, 1)
    return d + datetime.timedelta(days=(6 - d.weekday()) % 7)


def au_fallback(when, tz):
    """Convert an aware datetime to local time using the built-in rule (no zoneinfo)."""
    offset, std_name, dst_name = _TZ_RULES[tz]
    if dst_name:
        # Both changes happen at 2 am standard time, so compare in standard time.
        std = when.astimezone(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(minutes=offset)
        two = datetime.time(2)
        if std >= datetime.datetime.combine(_first_sunday(std.year, 10), two) or std < datetime.datetime.combine(_first_sunday(std.year, 4), two):
            offset, std_name = offset + 60, dst_name
    return when.astimezone(datetime.timezone(datetime.timedelta(minutes=offset), std_name))


def to_local(when, tz="sydney"):
    """Convert an aware datetime to sydney, brisbane, perth, adelaide or utc."""
    if tz != "utc":
        try:
            from zoneinfo import ZoneInfo
            return when.astimezone(ZoneInfo(TZ_ZONES[tz]))
        except (ImportError, OSError, KeyError):   # ZoneInfoNotFoundError is a KeyError
            if tz not in _TZ_RULES:
                raise
    return au_fallback(when, tz)
