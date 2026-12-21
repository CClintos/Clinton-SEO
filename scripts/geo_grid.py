#!/usr/bin/env python3
"""Geo-grid sampling of local map results. A sample, not a full rank tracker. Nothing is scraped: you check each point yourself.
Usage: geo_grid.py generate --lat -33.8150 --lng 151.1668 --radius 5 --size 5 --keyword "plumber" [--out grid.csv] [--date YYYY-MM-DD]
       geo_grid.py score grid.csv
       geo_grid.py score --import localfalcon.csv
Grid: --size 3 to 13 points a side; --radius is km from the centre to the middle of each edge (urban 2-5, suburban 5-10, rural 10-25).
Points use the equirectangular approximation lat + dy/111.32 and lng + dx/(111.32 x cos(lat)), which is fine at 2-25 km.
Fill the position column: 1 to 20 as seen, "-" (or 20+) when the business is not in the first 20, blank when not checked.
Metrics: SoLV = top-3 points / checked points x 100; ARP = average position over found points; ATRP = average over checked points with
a miss counted as 21; visibility score = 3 per top-3 point and 1 per 4-10 point. Exit 2 on bad input.
Method adapted from claude-seo maps-geo-grid.md (MIT, AgriciDaniel)."""
import sys, os, argparse, csv, datetime, math, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import read_csv, pick

KM_PER_DEG = 111.32
MISS = 21
COLUMNS = ["date", "keyword", "row", "col", "lat", "lng", "url", "position", "notes"]
MISS_WORDS = {"-", "nf", "0", "20+", ">20", "none", "not found"}


def grid_points(lat, lng, radius_km, size):
    """[(row, col, lat, lng)], row 0 = north, col 0 = west."""
    step = 2 * radius_km / (size - 1)
    mid = (size - 1) / 2
    out = []
    for r in range(size):
        for c in range(size):
            dy, dx = (mid - r) * step, (c - mid) * step
            out.append((r, c, lat + dy / KM_PER_DEG, lng + dx / (KM_PER_DEG * math.cos(math.radians(lat)))))
    return out


def maps_url(keyword, lat, lng):
    return f"https://www.google.com/maps/search/{urllib.parse.quote(keyword, safe='')}/@{lat:.6f},{lng:.6f},15z"


def cell_safe(text):
    """Stop a spreadsheet reading typed text as a formula."""
    return "'" + text if text[:1] in ("=", "+", "-", "@") else text


def generate(a):
    if not 3 <= a.size <= 13:
        return fail("--size must be 3 to 13")
    if not (a.radius > 0 and -85 <= a.lat <= 85 and -180 <= a.lng <= 180):
        return fail("need --radius above 0, --lat within 85 degrees and --lng within 180 degrees")
    if not 2 <= a.radius <= 25:
        print(f"warning: radius {a.radius} km is outside 2-25 km, where the flat-earth approximation has been judged fine", file=sys.stderr)
    date = a.date or datetime.date.today().isoformat()
    rows = [dict(zip(COLUMNS, [date, cell_safe(a.keyword), r, c, f"{la:.6f}", f"{lo:.6f}", maps_url(a.keyword, la, lo), "", ""]))
            for r, c, la, lo in grid_points(a.lat, a.lng, a.radius, a.size)]
    f = open(a.out, "w", newline="", encoding="utf-8") if a.out else sys.stdout
    try:
        w = csv.DictWriter(f, COLUMNS, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    finally:
        if a.out: f.close()
    note = (f"{a.size}x{a.size} grid, {len(rows)} points, radius {a.radius:g} km. A sample, not a full rank tracker.\n"
            "Open each url in a private window, signed out, and record the position. Check the map is centred on the point:\n"
            "this URL form is not in Google's Maps URL documentation, and your device location can still affect results.")
    print(note, file=sys.stderr if not a.out else sys.stdout)
    if a.out: print(f"Wrote {a.out}")
    return 0


def fail(msg):
    print(f"error: {msg}", file=sys.stderr); return 2


def parse_position(text):
    """None = not checked, 21 = not in the first 20, else 1-20."""
    t = text.strip().lower()
    if not t: return None
    if t in MISS_WORDS: return MISS
    n = float(t)
    if n != int(n) or n < 1: raise ValueError(t)
    return min(int(n), MISS)


def load(path):
    """Read a filled grid CSV or another tool's export with latitude, longitude and rank columns."""
    points = []
    for i, r in enumerate(read_csv(path), 2):
        lat, lng = pick(r, "lat", "latitude"), pick(r, "lng", "lon", "long", "longitude")
        low = {k.lower().strip() for k in r if k}
        if not lat or not lng or not low & {"position", "rank"}:
            raise ValueError(f"line {i}: need lat, lng and position (or rank) columns; found {', '.join(sorted(low))}")
        try:
            points.append({"date": pick(r, "date"), "keyword": pick(r, "keyword", "search term"), "lat": float(lat), "lng": float(lng),
                           "pos": parse_position(pick(r, "position", "rank") or "")})
        except ValueError:
            raise ValueError(f"line {i}: bad lat, lng or position (position is 1-20, '-' for not found, blank for not checked)")
    if not points: raise ValueError("no rows")
    return points


def metrics(positions):
    """positions: list of 1-21 (21 = miss)."""
    n = len(positions); found = [p for p in positions if p < MISS]
    top3 = sum(p <= 3 for p in positions); mid = sum(4 <= p <= 10 for p in positions)
    return {"points": n, "found": len(found), "top3": top3, "solv": 100 * top3 / n,
            "arp": sum(found) / len(found) if found else None, "atrp": sum(positions) / n,
            "visibility": 3 * top3 + mid, "visibility_max": 3 * n}


def quadrants(points):
    """ATRP per compass quadrant; points on the centre row or column belong to none."""
    lats, lngs = [p["lat"] for p in points], [p["lng"] for p in points]
    clat, clng = (min(lats) + max(lats)) / 2, (min(lngs) + max(lngs)) / 2
    q = {}
    for p in points:
        if p["pos"] is None or abs(p["lat"] - clat) < 1e-5 or abs(p["lng"] - clng) < 1e-5: continue
        q.setdefault(("N" if p["lat"] > clat else "S") + ("E" if p["lng"] > clng else "W"), []).append(p["pos"])
    return {k: sum(v) / len(v) for k, v in q.items()}


def heatmap(points):
    lats = sorted({round(p["lat"], 5) for p in points}, reverse=True); lngs = sorted({round(p["lng"], 5) for p in points})
    cells = {(round(p["lat"], 5), round(p["lng"], 5)): p["pos"] for p in points}
    if len(lats) > 13 or len(lngs) > 13:
        return "  (heatmap skipped: the points do not form a grid of 13x13 or less)"
    show = lambda k: " " if k not in cells else "?" if cells[k] is None else "-" if cells[k] >= MISS else str(cells[k])
    return "\n".join("  " + " ".join(f"{show((la, lo)):>3}" for lo in lngs) for la in lats)


def score(a):
    path = a.csv or a.imported
    if not path or (a.csv and a.imported): return fail("give one of: a grid CSV, or --import FILE")
    try:
        points = load(path)
    except (OSError, ValueError) as e:
        return fail(str(e))
    groups = {}
    for p in points: groups.setdefault((p["date"], p["keyword"]), []).append(p)
    scored = 0
    for (date, kw), pts in sorted(groups.items()):
        checked = [p["pos"] for p in pts if p["pos"] is not None]
        print(f"\nKeyword: {kw or '(not recorded)'}   Date: {date or '(not recorded)'}")
        if not checked:
            print("  no positions filled in"); continue
        scored += 1
        m = metrics(checked)
        print("  North at the top. 1-20 = position, - = not in the first 20, ? = not checked")
        print(heatmap(pts))
        if len(checked) < len(pts):
            print(f"  INCOMPLETE: {len(pts) - len(checked)} of {len(pts)} points not checked; figures cover the {len(checked)} checked points only")
        print(f"  SoLV: {m['solv']:.1f}% ({m['top3']} of {m['points']} points in the top 3)")
        print(f"  ARP: {m['arp']:.2f} over {m['found']} found points" if m["found"] else "  ARP: none (not found at any point)")
        print(f"  ATRP: {m['atrp']:.2f} (a miss counts as {MISS})")
        print(f"  Visibility score: {m['visibility']} of {m['visibility_max']} (top 3 = 3, 4-10 = 1)")
        q = quadrants(pts)
        if q:
            worst = max(q.values()); names = [k for k, v in sorted(q.items()) if v == worst]
            if worst == min(q.values()) and len(q) > 1: print("  Worst quadrant: none stands out")
            else: print(f"  Worst quadrant: {', '.join(names)} (average {worst:.2f}, misses as {MISS})")
    print("\nA sample, not a full rank tracker.")
    return 0 if scored else fail("no positions filled in")


def main():
    ap = argparse.ArgumentParser(description="Geo-grid sampler (a sample, not a full rank tracker).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--lat", type=float, required=True); g.add_argument("--lng", type=float, required=True)
    g.add_argument("--radius", type=float, default=5.0, help="km"); g.add_argument("--size", type=int, default=5)
    g.add_argument("--keyword", required=True); g.add_argument("--date"); g.add_argument("--out")
    s = sub.add_parser("score")
    s.add_argument("csv", nargs="?"); s.add_argument("--import", dest="imported", metavar="FILE")
    a = ap.parse_args()
    return generate(a) if a.cmd == "generate" else score(a)


if __name__ == "__main__":
    sys.exit(main())
