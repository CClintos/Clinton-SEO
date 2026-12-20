#!/usr/bin/env python3
"""Find where a Search Console traffic drop concentrates.
Usage: drop_triage.py BEFORE AFTER [--by page|query|device|country] [--top 10] [--after-start DATE --after-end DATE]
BEFORE and AFTER are exports covering the same length of time (UI CSV or API/MCP JSON with the --by dimension). Shows the total
change, the biggest losers and gainers, and how concentrated the loss is. With --after-start and --after-end it lists Google
updates around that window (data/google-updates.json): a lead, not proof. Exit 2 on unusable input."""
import sys, os, json, argparse, subprocess, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gsc import _number
from _common import read_text_any

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path, by):
    text = read_text_any(path).lstrip()
    out = {}
    if text[:1] in "{[":
        data = json.loads(text)
        items = data.get("rows", []) if isinstance(data, dict) else data
        dims = [d.lower() for d in (data.get("dimensions") or [])] if isinstance(data, dict) else []
        if dims and by not in dims:
            raise ValueError(f"{path} has dimensions {dims}, no {by}")
        for it in items:
            keys = it.get("keys")
            k = keys[dims.index(by) if dims else 0] if keys else it.get(by, "")
            agg = out.setdefault(k, [0.0, 0.0, 0.0])
            agg[0] += _number(it.get("clicks")); agg[1] += _number(it.get("impressions")); agg[2] = _number(it.get("position"))
    else:
        rows = list(csv.DictReader(text.splitlines()))
        if not rows:
            raise ValueError(f"{path} is empty")
        h = list(rows[0])
        cl = next((c for c in h if "click" in c.lower() or "klick" in c.lower() or "clic" in c.lower()), None)
        im = next((c for c in h if "impr" in c.lower()), None)
        po = next((c for c in h if "posi" in c.lower()), None)
        if not (cl and im):
            raise ValueError(f"{path} has no clicks and impressions columns")
        for r in rows:
            agg = out.setdefault(r[h[0]], [0.0, 0.0, 0.0])
            agg[0] += _number(r[cl]); agg[1] += _number(r[im]); agg[2] = _number(r[po]) if po else 0.0
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("before"); ap.add_argument("after")
    ap.add_argument("--by", choices=["page", "query", "device", "country"], default="page"); ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--after-start"); ap.add_argument("--after-end")
    a = ap.parse_args()
    try:
        b, c = load(a.before, a.by), load(a.after, a.by)
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr); return 2
    tb, tc = sum(v[0] for v in b.values()), sum(v[0] for v in c.values())
    ib, ic = sum(v[1] for v in b.values()), sum(v[1] for v in c.values())
    print(f"Coverage: {len(b)} {a.by} row(s) before, {len(c)} after (exports stop at 1,000 rows in the UI; compare like with like).")
    pct = lambda x, y: f"{(y - x) / x * 100:+.1f}%" if x else "n/a"
    print(f"Clicks {tb:.0f} -> {tc:.0f} ({pct(tb, tc)}); impressions {ib:.0f} -> {ic:.0f} ({pct(ib, ic)})")
    if tb and ib and tc and ic:
        print(f"CTR {tb / ib * 100:.2f}% -> {tc / ic * 100:.2f}%. Impressions falling points to ranking or demand; CTR falling with steady impressions points to the results page (AI answers, new features, a worse snippet).")
    deltas = sorted(((k, c.get(k, [0, 0, 0])[0] - b.get(k, [0, 0, 0])[0], b.get(k, [0, 0, 0]), c.get(k, [0, 0, 0])) for k in set(b) | set(c)), key=lambda t: t[1])
    lost = sum(-d for _, d, _, _ in deltas if d < 0)
    print(f"\nBiggest losers (by clicks), total lost across all losers {lost:.0f}:")
    run = 0
    for k, d, x, y in deltas[:a.top]:
        if d >= 0:
            break
        run += -d
        print(f"   {d:+6.0f} clicks  pos {x[2]:.1f} -> {y[2]:.1f}  {k[:80]}")
    if lost:
        print(f"The top {min(a.top, sum(1 for _, d, _, _ in deltas if d < 0))} account for {run / lost * 100:.0f}% of the loss. A high share means a few pages or queries to fix; a low share means a sitewide cause.")
    print("\nBiggest gainers:")
    for k, d, x, y in reversed(deltas[-min(5, len(deltas)):]):
        if d > 0:
            print(f"   {d:+6.0f} clicks  {k[:80]}")
    if a.after_start and a.after_end:
        print("\nGoogle updates around the after period:")
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "updates_check.py"), a.after_start, a.after_end], capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr.strip())
    else:
        print("\nAdd --after-start and --after-end to overlay Google updates (data/google-updates.json).")
    print("Next: confirm in the URL Inspection and a manual search for the top losers (references/21). A match with an update date is a lead, not proof.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
