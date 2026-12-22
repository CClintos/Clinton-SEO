#!/usr/bin/env python3
"""Find where a Search Console traffic drop concentrates.
Usage: drop_triage.py BEFORE AFTER [--by page|query|device|country] [--top 10] [--year-ago FILE]
                      [--before-start DATE --before-end DATE] [--after-start DATE --after-end DATE] [--data FILE]
BEFORE and AFTER are exports covering the same length of time (UI CSV or API/MCP JSON with the --by dimension). Shows the total
change, the biggest losers and gainers, and how concentrated the loss is. --year-ago is an export of the same weeks as AFTER,
one year earlier: the change on the period before and on last year are printed side by side. With the dates (YYYY-MM-DD) it warns
about the Christmas season, Black Friday to Cyber Monday, unequal windows or weekday mixes, the 5 December 2026 branded filter change,
unfinished or recent rollouts and (with --year-ago) rollouts running in last year's weeks, and lists Google updates around the after period (data/google-updates.json, or --data): a lead, not proof.
Exit 0 when a result is printed; exit 2 on unusable input."""
import sys, os, json, argparse, subprocess, csv, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _gsc import _number
from _common import read_text_any
import updates_check

HERE = os.path.dirname(os.path.abspath(__file__))
SIMILAR = 10   # per cent; a rule of thumb for "similar to last year", not a statistical test
BRAND_DAY = datetime.date(2026, 12, 5)
BRAND_URL = "https://support.google.com/webmasters/answer/6211453"
DAY = datetime.timedelta(days=1)


def window(a, name):
    """(start, end) for --NAME-start and --NAME-end, or None when neither was given."""
    lo, hi = getattr(a, name + "_start"), getattr(a, name + "_end")
    if lo is None and hi is None:
        return None
    try:
        w = datetime.date.fromisoformat(lo), datetime.date.fromisoformat(hi)
    except (TypeError, ValueError):
        raise ValueError(f"--{name}-start and --{name}-end must both be YYYY-MM-DD dates")
    if w[1] < w[0]:
        raise ValueError(f"--{name}-end is before --{name}-start")
    return w


def festive(w):
    """True when the window touches 20 December to 31 January."""
    return any(w[0] <= datetime.date(y + 1, 1, 31) and w[1] >= datetime.date(y, 12, 20)
               for y in range(max(w[0].year - 1, 1), min(w[1].year, 9998) + 1))


def black_friday(w):
    """True when the window touches Black Friday to Cyber Monday (the day after the fourth Thursday of November, to the Monday)."""
    for y in range(w[0].year, w[1].year + 1):
        first = datetime.date(y, 11, 1)
        friday = first + ((3 - first.weekday()) % 7 + 22) * DAY
        if w[0] <= friday + 3 * DAY and w[1] >= friday:
            return True
    return False


def weekdays(w):
    n = (w[1] - w[0]).days + 1
    return [n // 7 + ((i - w[0].weekday()) % 7 < n % 7) for i in range(7)]


def date_checks(before, after, year_ago):
    """One line per trap the dates show."""
    out = []
    given = [w for w in (before, after) if w]
    if any(festive(w) for w in given):
        out.append("WARNING: a window touches 20 December to 31 January, when Australian business demand is usually lower. "
                   + ("Read the last-year column above." if year_ago else "Compare with the same weeks last year (--year-ago FILE)."))
    if before and after and black_friday(before) != black_friday(after):
        out.append(f"WARNING: only the {'before' if black_friday(before) else 'after'} window holds Black Friday to Cyber Monday. Shops usually "
                   "sell more then and offices may be quieter, so the two windows are not like for like.")
    if before and after:
        nb, na = ((w[1] - w[0]).days + 1 for w in (before, after))
        if nb != na:
            out.append(f"WARNING: the windows differ in length ({nb} days before, {na} after), so totals are not like for like.")
        elif weekdays(before) != weekdays(after):
            out.append("WARNING: the windows have different weekday mixes. Use whole weeks so both hold the same days.")
    else:
        out.append("Window length and weekday mix not checked: add --before-start, --before-end, --after-start and --after-end.")
    starts = [w[0] for w in given]
    if year_ago and after and after[0].year > 1:
        starts.append(after[0] - 365 * DAY)   # last year's export is from before the change too
    if given and min(starts) < BRAND_DAY <= max(w[1] for w in given):
        out.append("NOTE: from 5 December 2026 Search Console may show fewer clicks and impressions under the brand filter only, "
                   f"not in total clicks ({BRAND_URL}).")
    return out


def wait_note(after, data):
    """A line when the after window overlaps a rollout or ends within 7 days of one finishing, else None."""
    names = []
    for u in data["updates"]:
        if u.get("kind") not in updates_check.ROLLOUT_KINDS or updates_check.not_started(u) or not updates_check.google_owned(u.get("source")):
            continue
        s, e = updates_check.span(u, "sydney")
        if (s <= after[1] and e >= after[0]) or 0 < (after[1] - e).days <= 7:
            names.append(u["name"])
    if names:
        more = f" and {len(names) - 2} more" if len(names) > 2 else ""
        return (f"WAIT: the after period overlaps, or ends within 7 days after, {', '.join(names[:2])}{more}. "
                "Judge a week taken at least 7 days after the rollout finishes against the week before it began.")


def year_ago_note(after, data):
    """A line when a rollout was running in the same weeks last year (52 weeks back, so weekdays match), else None."""
    if after[0].year < 2:
        return None
    lo, hi = (d - 364 * DAY for d in after)
    names = []
    for u in data["updates"]:
        if u.get("kind") in updates_check.ROLLOUT_KINDS and not updates_check.not_started(u) and updates_check.google_owned(u.get("source")):
            s, e = updates_check.span(u, "sydney")
            if s <= hi and e >= lo:
                names.append(u["name"])
    if names:
        return f"NOTE: last year's weeks ({lo} to {hi}) overlap {', '.join(names[:3])}, so last year is not a clean baseline either."


def load(path, by):
    text = read_text_any(path).lstrip()
    out = {}
    if text[:1] in ("{", "["):   # not `in "{["`: that is also true for an empty file
        data = json.loads(text)
        items = data.get("rows", []) if isinstance(data, dict) else data
        dims = [d.lower() for d in (data.get("dimensions") or [])] if isinstance(data, dict) else []
        if dims and by not in dims:
            raise ValueError(f"{path} has dimensions {dims}, no {by}")
        if not isinstance(items, list) or not all(isinstance(it, dict) for it in items):
            raise ValueError(f"{path} is not a list of Search Console rows")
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
    ap.add_argument("--before-start"); ap.add_argument("--before-end")
    ap.add_argument("--year-ago"); ap.add_argument("--data", default=updates_check.DEFAULT)
    a = ap.parse_args()
    try:
        b, c = load(a.before, a.by), load(a.after, a.by)
        ya = load(a.year_ago, a.by) if a.year_ago else None
        before, after = window(a, "before"), window(a, "after")
        log = updates_check.load(a.data) if after else None   # fail before printing half a result
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr); return 2
    tb, tc = sum(v[0] for v in b.values()), sum(v[0] for v in c.values())
    ib, ic = sum(v[1] for v in b.values()), sum(v[1] for v in c.values())
    print(f"Coverage: {len(b)} {a.by} row(s) before, {len(c)} after (exports stop at 1,000 rows in the UI; compare like with like).")
    pct = lambda x, y: f"{(y - x) / x * 100:+.1f}%" if x else "n/a"
    print(f"Clicks {tb:.0f} -> {tc:.0f} ({pct(tb, tc)}); impressions {ib:.0f} -> {ic:.0f} ({pct(ib, ic)})")
    if tb and ib and tc and ic:
        print(f"CTR {tb / ib * 100:.2f}% -> {tc / ic * 100:.2f}%. Impressions falling points to ranking or demand; CTR falling with steady impressions points to the results page (AI answers, new features, a worse snippet).")
    if ya is not None:
        ty, iy = sum(v[0] for v in ya.values()), sum(v[1] for v in ya.values())
        print(f"\n{'':13}{'on period before':>18}{'on last year':>15}")
        print(f"{'Clicks':13}{pct(tb, tc):>18}{pct(ty, tc):>15}   (last year {ty:.0f})")
        print(f"{'Impressions':13}{pct(ib, ic):>18}{pct(iy, ic):>15}   (last year {iy:.0f})")
        if not ty:
            print("Last year's export has no clicks, so the season cannot be judged from it.")
        elif abs(tc - ty) * 100 <= SIMILAR * ty:
            print(f"Clicks are similar to last year (within {SIMILAR}%)" + (": the season may explain the fall. Check this before blaming an update." if tc < tb else "."))
        elif tc < ty:
            print("Clicks are down on last year" + (" too, so the season alone does not explain the fall." if tc < tb else ".") + " Keep working through the triage.")
        else:
            print("Clicks are up on last year." + (" The fall on the period before may still be seasonal." if tc < tb else ""))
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
    print("\nCheck before blaming Google:")
    notes = [wait_note(after, log), year_ago_note(after, log) if ya is not None else None] if after else []
    for line in date_checks(before, after, ya is not None) + [n for n in notes if n]:
        print("   " + line)
    print("   Not in these exports: look at Manual actions and Security issues in Search Console, and compare web, image, video, news and "
          "Discover separately.")
    if after:
        print("\nGoogle updates around the after period:")
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "updates_check.py"), a.after_start, a.after_end, "--data", a.data],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        if r.returncode:
            print(r.stderr.strip(), file=sys.stderr); return 2
        print(r.stdout.strip())
    else:
        print("\nAdd --after-start and --after-end to overlay Google updates (data/google-updates.json).")
    print("Next: confirm in the URL Inspection and a manual search for the top losers (references/21). A match with an update date is a lead, not proof.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
