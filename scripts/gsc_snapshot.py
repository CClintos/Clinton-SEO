#!/usr/bin/env python3
"""Archive one month of Search Console data so history survives the 16 month limit.
Usage: gsc_snapshot.py FILE --site NAME --month YYYY-MM --kind page|query|page-query|country|device|gbp [--out DIR] [--filters TEXT]
FILE is a UI CSV or API/MCP JSON. Writes DIR/NAME/YYYY-MM/KIND.csv (normalised: key columns, clicks, impressions, ctr as a fraction,
position) and records a coverage envelope (rows, source, filters, possible truncation, source SHA-256) in DIR/NAME/YYYY-MM/envelope.json.
Re-running the same month and kind replaces that one file, so there is never a duplicate. Duplicate keys inside a file are summed.
--kind gbp copies a Business Profile Performance CSV export unchanged. Free alternative to the bulk BigQuery export, which needs
Google Cloud billing. Never put client archives in the skill repo; use the client working folder. Exit 2 on unusable input."""
import sys, os, re, json, csv, hashlib, argparse, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gsc import _number
from _common import read_text_any


def load(path, kind, ctr_format):
    text = read_text_any(path).lstrip()
    dims_want = kind.split("-") if kind != "gbp" else []
    rows, trunc = {}, []
    if text[:1] in "{[":
        data = json.loads(text)
        items = data.get("rows", []) if isinstance(data, dict) else data
        dims = [d.lower() for d in (data.get("dimensions") or [])] if isinstance(data, dict) else []
        if dims and dims != dims_want and set(dims) != set(dims_want):
            raise ValueError(f"file has dimensions {dims} but --kind {kind} needs {dims_want}")
        dims = dims or dims_want
        if len(items) == 25000:
            trunc.append("exactly 25,000 rows: one API page, fetch the rest with startRow")
        for it in items:
            keys = tuple(it.get("keys") or [it.get(d, "") for d in dims])
            ctr = _number(it.get("ctr")) if it.get("ctr") is not None else None
            yield_row(rows, keys, _number(it.get("clicks")), _number(it.get("impressions")), ctr, _number(it.get("position")))
        return dims, rows, trunc, "json"
    raw = list(csv.DictReader(text.splitlines()))
    if not raw:
        raise ValueError("file is empty")
    h = list(raw[0])
    fc = lambda frag: next((c for c in h if any(f in c.lower() for f in frag)), None)
    cl, im, ct, po = fc(("click", "klick", "clic")), fc(("impr",)), fc(("ctr",)), fc(("posi",))
    if not (cl and im):
        raise ValueError("no clicks and impressions columns")
    keycols = [c for c in h if c not in (cl, im, ct, po)]
    if len(keycols) != len(dims_want):
        raise ValueError(f"--kind {kind} needs {len(dims_want)} key column(s) but the file has {len(keycols)}: {keycols}")
    pct = ct and any("%" in str(r[ct]) for r in raw)
    if ct and not pct and any(_number(r[ct]) for r in raw) and not ctr_format:
        raise ValueError("CTR has plain numbers and no % sign: pass --ctr-format fraction or percent")
    scale = 1 / 100 if (pct or ctr_format == "percent") else 1.0
    if len(raw) == 1000:
        trunc.append("exactly 1,000 rows: the UI export stops at 1,000, so this is probably cut off")
    for r in raw:
        yield_row(rows, tuple(r[c] for c in keycols), _number(r[cl]), _number(r[im]), _number(r[ct]) * scale if ct else None, _number(r[po]) if po else 0.0)
    return dims_want, rows, trunc, "csv"


def yield_row(rows, keys, clicks, imp, ctr, pos):
    c = rows.setdefault(keys, [0.0, 0.0, 0.0])
    tot = c[1] + imp
    c[2] = (c[2] * c[1] + pos * imp) / tot if tot else pos   # impression-weighted position
    c[0] += clicks; c[1] = tot


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("--site", required=True)
    ap.add_argument("--month", required=True); ap.add_argument("--kind", required=True, choices=["page", "query", "page-query", "country", "device", "gbp"])
    ap.add_argument("--out", default="gsc-archive"); ap.add_argument("--filters", default="none"); ap.add_argument("--ctr-format", choices=["percent", "fraction"])
    a = ap.parse_args()
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", a.month) or not re.fullmatch(r"[A-Za-z0-9._-]+", a.site):
        print("error: --month must be YYYY-MM and --site a simple name (letters, digits, . _ -)", file=sys.stderr); return 2
    d = os.path.join(a.out, a.site, a.month); os.makedirs(d, exist_ok=True)
    try:
        sha = hashlib.sha256(open(a.file, "rb").read()).hexdigest()
        if a.kind == "gbp":
            shutil.copyfile(a.file, os.path.join(d, "gbp.csv")); n, trunc, src = sum(1 for _ in open(a.file, encoding="utf-8-sig")) - 1, [], "csv"
        else:
            dims, rows, trunc, src = load(a.file, a.kind, a.ctr_format)
            n = len(rows)
            with open(os.path.join(d, a.kind + ".csv"), "w", encoding="utf-8", newline="") as f:
                w = csv.writer(f); w.writerow(list(dims) + ["clicks", "impressions", "ctr", "position"])
                for k, (c, i, p) in sorted(rows.items(), key=lambda kv: -kv[1][1]):
                    w.writerow(list(k) + [f"{c:g}", f"{i:g}", f"{c / i:.6f}" if i else "0", f"{p:.2f}"])
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr); return 2
    ep = os.path.join(d, "envelope.json")
    env = json.load(open(ep, encoding="utf-8")) if os.path.exists(ep) else {}
    env[a.kind] = dict(rows=n, source=src, filters=a.filters, possibly_truncated=bool(trunc), notes=trunc, source_sha256=sha)
    with open(ep, "w", encoding="utf-8") as f:
        json.dump(env, f, indent=1)
    print(f"Archived {n} {a.kind} row(s) to {os.path.join(d, a.kind + '.csv')}")
    print(f"Coverage envelope: source {src}, filters {a.filters}, " + ("POSSIBLY TRUNCATED: " + "; ".join(trunc) if trunc else "no truncation signal") + ". Never sum partial exports as if they were complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
