"""Search Console data loading shared by gsc_opportunities.py and content_decay.py (standard library only).

Accepts:
  - UI exports (Queries.csv, Pages.csv) in English or common localised column names.
  - Search Analytics API or MCP JSON: {"rows": [{"keys": [...], "clicks", "impressions", "ctr", "position"}]},
    optionally with "dimensions": ["query", "page"], or a plain list of row objects with query/page fields.

CTR scale is decided by the source format, never by the size of the numbers:
  - CSV whose CTR cells carry a % sign: percent ("0.8%" is 0.8%).
  - API or MCP JSON: fraction (searchanalytics "ctr" is 0 to 1, so 0.08 is 8.0%).
  - CSV with plain numbers: ambiguous, so the caller must pass --ctr-format.
Every row returned has ctr in percent.

Limits worth knowing (re-check before quoting): the UI export stops at 1,000 rows; the API returns up to
25,000 rows per request. Data lags by about 2 to 3 days."""
import json, re, sys
from _common import read_text_any, read_csv

UI_ROW_LIMIT = 1000
API_PAGE_LIMIT = 25000

# Lower-case fragments, so "Top queries", "Häufigste Suchanfragen", "Requêtes les plus fréquentes" all match.
FIELDS = {
    "query": ("quer", "requ", "suchanfrag", "anfrage", "consult", "ricerch", "zoekopdr"),
    "page": ("page", "seite", "pági", "pagin", "pagina"),
    "clicks": ("click", "klick", "clic"),
    "imp": ("impr",),
    "ctr": ("ctr",),
    "pos": ("posi",),
}


class GscError(Exception):
    """A problem the user must fix (exit code 2), reported as one line."""


def _col(headers, field):
    for h in headers:
        hl = (h or "").strip().lower()
        if any(f in hl for f in FIELDS[field]):
            return h
    return None


def _number(v, decimal_comma=False):
    s = str(v if v is not None else "").replace("%", "").replace("\u00a0", "").strip()
    if decimal_comma and "," in s and "." not in s:
        s = s.replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return 0.0


def load(path, ctr_format=None, need_ctr=True):
    """Return (rows, info). rows: dicts with query, page, key, clicks, imp, ctr (percent), pos.
    info: source ("csv" or "json"), dims, warnings (list of strings)."""
    text = read_text_any(path).lstrip()
    if text.startswith("{") or text.startswith("["):
        return _load_json(text, ctr_format)
    return _load_csv(path, ctr_format, need_ctr)


def _load_json(text, ctr_format):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        raise GscError(f"not valid JSON ({e.msg} at line {e.lineno})")
    items = data.get("rows", []) if isinstance(data, dict) else data
    dims = [d.lower() for d in (data.get("dimensions") or [])] if isinstance(data, dict) else []
    scale = {"percent": 1.0, "fraction": 100.0}[ctr_format or "fraction"]
    rows = []
    for it in items:
        q = it.get("query") or ""
        p = it.get("page") or ""
        keys = it.get("keys") or []
        if keys:
            names = dims or (["query", "page"][:len(keys)])
            for n, v in zip(names, keys):
                if n == "query": q = v
                elif n == "page": p = v
        rows.append(dict(query=q, page=p, key=q or p, clicks=_number(it.get("clicks")), imp=_number(it.get("impressions")),
                         ctr=_number(it.get("ctr")) * scale, pos=_number(it.get("position"))))
    warn = []
    if len(rows) == API_PAGE_LIMIT:
        warn.append(f"exactly {API_PAGE_LIMIT:,} rows: this is one API page; fetch the next page (startRow) before trusting totals")
    return rows, dict(source="json", dims=dims or ["query", "page"], warnings=warn)


def _load_csv(path, ctr_format, need_ctr):
    raw = read_csv(path)
    if not raw:
        return [], dict(source="csv", dims=[], warnings=["export is empty"])
    headers = list(raw[0].keys())
    cols = {f: _col(headers, f) for f in FIELDS}
    if not (cols["query"] or cols["page"]):
        raise GscError(f"no query or page column found in {headers}")
    ctr_cells = [str(r.get(cols["ctr"]) or "").strip() for r in raw] if cols["ctr"] else []
    has_pct = any("%" in c for c in ctr_cells)
    decimal_comma = any(re.fullmatch(r"\d+,\d+\s*%?", c) for c in ctr_cells)
    if ctr_format:
        scale = 1.0 if ctr_format == "percent" else 100.0
    elif has_pct:
        scale = 1.0
    elif need_ctr and any(_number(c, decimal_comma) for c in ctr_cells):
        raise GscError("the CTR column has plain numbers with no % sign, so it could be a fraction (0.08 = 8%) "
                       "or a percent (0.08%). Re-run with --ctr-format fraction or --ctr-format percent.")
    else:
        scale = 1.0
    rows = []
    for r in raw:
        q = (r.get(cols["query"]) or "").strip() if cols["query"] else ""
        p = (r.get(cols["page"]) or "").strip() if cols["page"] else ""
        if not (q or p):
            continue
        rows.append(dict(query=q, page=p, key=q or p, clicks=_number(r.get(cols["clicks"])), imp=_number(r.get(cols["imp"])),
                         ctr=_number(r.get(cols["ctr"]), decimal_comma) * scale if cols["ctr"] else 0.0,
                         pos=_number(r.get(cols["pos"]), decimal_comma) if cols["pos"] else 0.0))
    warn = []
    if len(raw) == UI_ROW_LIMIT:
        warn.append(f"exactly {UI_ROW_LIMIT:,} rows: the Search Console UI export stops at 1,000, so this is probably cut off. "
                    "Use the API, the Search Console MCP or Looker Studio for the full list.")
    dims = [d for d in ("query", "page") if cols[d]]
    return rows, dict(source="csv", dims=dims, warnings=warn)


def brand_matcher(words="", regex=""):
    """Word-boundary brand test: 'ace' matches 'ace plumbing' but not 'replace tap'."""
    parts = [re.escape(w.strip()) for w in words.split(",") if w.strip()]
    pats = []
    if parts:
        pats.append(r"\b(?:" + "|".join(parts) + r")\b")
    if regex:
        pats.append(regex)
    if not pats:
        return lambda k: False
    rx = re.compile("|".join(f"(?:{p})" for p in pats), re.I)
    return lambda k: bool(rx.search(k or ""))


def fail(msg):
    print("error:", msg, file=sys.stderr)
    sys.exit(2)
