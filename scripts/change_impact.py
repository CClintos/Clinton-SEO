#!/usr/bin/env python3
"""Did a change help? Difference-in-differences on Search Console data against unchanged control pages.
Usage: change_impact.py DATA.csv|json --change-date YYYY-MM-DD --treated URL [URL...]
       [--controls URL...] [--exclude URL...] [--match 5] [--pre 28] [--gap 7] [--post 28] [--seed 42] [--iterations 2000] [--json]
DATA holds one row per date and page: a CSV with date, page, clicks, impressions, position columns, or
Search Analytics API / MCP JSON with dimensions ["date", "page"].
Windows: pre = the days before the change date, then a gap that starts on the change date, then post.
Controls: your --controls, or for each changed page the --match unchanged pages closest in pre-period clicks and impressions.
Put every other page you edited in --exclude. A page with no row on a day counts as 0 clicks and 0 impressions.
Result per metric: effect = change on the changed pages minus change on the controls (daily average per page), with a
95% bootstrap interval. An interval that crosses 0 is "inconclusive". For position, lower is better.
Exit 2 on unusable input."""
import sys, os, json, random, argparse, datetime, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_text_any

FEW_CONTROLS = 10
METRICS = ("clicks", "impressions", "position")


def num(v):
    try:
        return float(str(v).replace(",", "").strip())
    except ValueError:
        return 0.0


def load(path):
    """{page: {date: (clicks, impressions, position)}}"""
    text = read_text_any(path).lstrip()
    if text[:1] in "{[":
        data = json.loads(text)
        items = data.get("rows", []) if isinstance(data, dict) else data
        dims = [d.lower() for d in (data.get("dimensions") or [])] if isinstance(data, dict) else []
        rows = []
        for it in items:
            r = dict(zip(dims or ["date", "page"], it.get("keys") or []))
            r.update({k: v for k, v in it.items() if k != "keys"})
            rows.append(r)
    else:
        rows = list(csv.DictReader(text.splitlines()))
    out = {}
    for raw in rows:
        r = {str(k).strip().lower(): v for k, v in raw.items()}
        day, page = r.get("date"), r.get("page") or r.get("url")
        if not (day and page):
            raise ValueError("every row needs date and page (export by date and page, not one total per page)")
        d = datetime.date.fromisoformat(str(day)[:10])
        c, i, p = num(r.get("clicks", 0)), num(r.get("impressions", 0)), num(r.get("position", 0))
        oc, oi, op = out.setdefault(page, {}).get(d, (0.0, 0.0, 0.0))
        out[page][d] = (oc + c, oi + i, (op * oi + p * i) / (oi + i) if oi + i else p)
    return out


def series(data, pages, days, metric):
    """One list per page of (value, weight) per day."""
    out = []
    for p in pages:
        row = []
        for d in days:
            c, i, pos = data[p].get(d, (0.0, 0.0, 0.0))
            row.append((c, 1.0) if metric == "clicks" else (i, 1.0) if metric == "impressions" else (pos * i, i))
        out.append(row)
    return out


def mean(rows, pages, days):
    top = bottom = 0.0
    for p in pages:
        r = rows[p]
        for d in days:
            top += r[d][0]
            bottom += r[d][1]
    return top / bottom if bottom else None


def did(t, c, tp, cp, pre, post):
    v = (mean(t, tp, post), mean(t, tp, pre), mean(c, cp, post), mean(c, cp, pre))
    return None if None in v else (v[0] - v[1]) - (v[2] - v[3])


def analyse(t, c, npre, npost, seed, iterations):
    """Point effect and percentile bootstrap interval. Resamples pages (both groups) and days (both windows)."""
    tp, cp = range(len(t)), range(len(c))
    pre, post = range(npre), range(npre, npre + npost)
    point = did(t, c, tp, cp, pre, post)
    rng = random.Random(seed)
    pick = lambda seq: [seq[int(rng.random() * len(seq))] for _ in seq]   # random() is stable across Python versions
    boots = []
    for _ in range(iterations):
        v = did(t, c, pick(tp), pick(cp), pick(pre), pick(post))
        if v is not None:
            boots.append(v)
    if point is None or not boots:
        return None
    boots.sort()
    return point, boots[int(0.025 * (len(boots) - 1))], boots[int(round(0.975 * (len(boots) - 1)))]


def verdict(metric, lo, hi):
    if lo <= 0 <= hi:
        return "inconclusive"
    up = lo > 0
    if metric == "position":
        return "worse (position number went up)" if up else "better (position number went down)"
    return "up" if up else "down"


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("data"); ap.add_argument("--change-date", required=True); ap.add_argument("--treated", nargs="+", required=True)
    ap.add_argument("--controls", nargs="+"); ap.add_argument("--exclude", nargs="+", default=[]); ap.add_argument("--match", type=int, default=5)
    ap.add_argument("--pre", type=int, default=28); ap.add_argument("--gap", type=int, default=7); ap.add_argument("--post", type=int, default=28)
    ap.add_argument("--seed", type=int, default=42); ap.add_argument("--iterations", type=int, default=2000); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        data = load(a.data)
        change = datetime.date.fromisoformat(a.change_date)
        days = [change - datetime.timedelta(a.pre - n) for n in range(a.pre)]
        days += [change + datetime.timedelta(a.gap + n) for n in range(a.post)]
        all_days = [d for p in data.values() for d in p]
        if not all_days or min(all_days) > days[0] or max(all_days) < days[-1]:
            raise ValueError(f"the data must cover {days[0]} to {days[-1]}; it covers "
                             + (f"{min(all_days)} to {max(all_days)}" if all_days else "nothing"))
        missing = [p for p in a.treated + (a.controls or []) if p not in data]
        if missing:
            raise ValueError("page(s) not in the data: " + ", ".join(missing))
        pre = days[:a.pre]
        size = lambda p: (sum(data[p].get(d, (0, 0))[0] for d in pre), sum(data[p].get(d, (0, 0))[1] for d in pre))
        banned = set(a.treated) | set(a.exclude)
        if a.controls:
            controls = [p for p in a.controls if p not in banned]
        else:
            pool = [p for p in sorted(data) if p not in banned and size(p)[1] > 0]
            chosen = set()
            for t in a.treated:
                tc, ti = size(t)
                chosen.update(sorted(pool, key=lambda p: (abs(size(p)[0] - tc) / (tc + 1) + abs(size(p)[1] - ti) / (ti + 1), p))[:a.match])
            controls = sorted(chosen)
        if not controls:
            raise ValueError("no control pages: an unchanged page with pre-period impressions is needed")
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    result = {}
    for m in METRICS:
        r = analyse(series(data, a.treated, days, m), series(data, controls, days, m), a.pre, a.post, a.seed, a.iterations)
        result[m] = None if r is None else dict(effect=round(r[0], 4), ci_low=round(r[1], 4), ci_high=round(r[2], 4), verdict=verdict(m, r[1], r[2]))
    if a.json:
        print(json.dumps(dict(controls=controls, seed=a.seed, iterations=a.iterations, metrics=result), indent=1))
        return 0
    print(f"Change date {change}: pre {days[0]} to {days[a.pre - 1]}, post {days[a.pre]} to {days[-1]}. "
          f"{len(a.treated)} changed page(s), {len(controls)} control(s). Seed {a.seed}, {a.iterations} iterations.")
    for p in controls:
        print("  control:", p)
    for m, r in result.items():
        if r is None:
            print(f"{m}: not enough data")
        else:
            print(f"{m}: effect {r['effect']:+.3f} per page per day, 95% interval {r['ci_low']:.3f} to {r['ci_high']:.3f}: {r['verdict']}")
    if len(controls) < FEW_CONTROLS:
        print(f"WARNING: only {len(controls)} control page(s). Small sites give few controls, so intervals are wide and one odd page can move the result.")
    print("Days are resampled as if independent, so a trend or weekly pattern can make the interval too narrow. "
          "This is evidence, not proof: check for season, tracking changes and Google updates (updates_check.py).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
