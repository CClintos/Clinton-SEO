#!/usr/bin/env python3
"""List nearby businesses from OpenStreetMap with an Overpass "around:" query.
Usage: osm_competitors.py --endpoint URL --tag craft=plumber [--tag office=lawyer] --lat L --lng L [--radius 5] [--out list.csv]
       osm_competitors.py --endpoint URL --geocoder URL --place "Lane Cove NSW" --tag amenity=dentist
--endpoint is the Overpass interpreter URL and has no default: use a self-hosted or paid instance for commercial work (public
instances are a shared, fair-use service). --geocoder is a Nominatim base URL, for one interactive lookup at a time (at most 1 a
second, cached). Say --schedule for any scheduled or recurring run: it is refused against the public Nominatim host.
Results are cached under --cache-dir (default ~/.cache/clinton-seo/osm). Data: OpenStreetMap contributors, ODbL.
Exit 2 on refused or bad input, 1 when the service fails. Query shapes adapted from claude-seo maps-free-apis.md (MIT, AgriciDaniel)."""
import sys, os, argparse, csv, hashlib, json, math, pathlib, re, time, urllib.error, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import decode_bytes

UA = "ClintonSEO-osm/1.0 (+https://github.com/CClintos/Clinton-SEO)"
ATTRIBUTION = "Data (c) OpenStreetMap contributors, ODbL: https://www.openstreetmap.org/copyright"
PUBLIC_NOMINATIM = ("nominatim.openstreetmap.org",)
PUBLIC_OVERPASS = ("overpass-api.de", "overpass.private.coffee", "overpass.kumi.systems")
TAG = re.compile(r"^[A-Za-z0-9_:]+=[A-Za-z0-9_:\-]+$")
COLUMNS = ["name", "distance_km", "tag", "phone", "website", "address", "source"]


class ServiceError(Exception):
    pass


def host_in(url, hosts):
    h = (urllib.parse.urlparse(url).hostname or "").rstrip(".")
    return any(h == p or h.endswith("." + p) for p in hosts)


def request_json(url, data, cache_dir, min_gap=0.0):
    """GET (data None) or POST, cached on disk. min_gap spaces live requests to the same host across runs."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    cached = cache_dir / (hashlib.sha256((url + "\n" + (data or "")).encode()).hexdigest()[:32] + ".json")
    if cached.exists():
        print(f"(cached result: {cached.name})", file=sys.stderr)
        return json.loads(cached.read_text(encoding="utf-8"))
    stamp = cache_dir / ("last-" + re.sub(r"\W", "_", urllib.parse.urlparse(url).netloc))
    if min_gap and stamp.exists():
        time.sleep(max(0.0, min(min_gap, min_gap - (time.time() - stamp.stat().st_mtime))))
    req = urllib.request.Request(url, data=None if data is None else data.encode(), headers={"User-Agent": UA})
    try:
        stamp.write_text("", encoding="utf-8")
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read(10_000_000)
        result = json.loads(decode_bytes(body))
    except urllib.error.HTTPError as e:
        hint = " (rate limited or overloaded: wait, do not retry in a loop)" if e.code in (429, 504) else ""
        raise ServiceError(f"HTTP {e.code} from {url.split('?')[0]}{hint}")
    except (OSError, ValueError) as e:
        raise ServiceError(f"no usable reply from {url.split('?')[0]}: {e}")
    if not (isinstance(result, dict) and result.get("remark")):      # an Overpass remark means a partial or failed query
        cached.write_text(json.dumps(result), encoding="utf-8")
    return result


def km(lat1, lng1, lat2, lng2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lng2 - lng1) / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(h))


def build_query(tags, lat, lng, radius_km):
    around = f"(around:{radius_km * 1000:.0f},{lat:.6f},{lng:.6f})"
    parts = "".join(f'nwr["{k}"="{v}"]{around};' for k, v in (t.split("=", 1) for t in tags))
    return f"[out:json][timeout:25];({parts});out center tags;"


def to_rows(result, tags, lat, lng):
    rows = []
    for el in result.get("elements", []):
        t = el.get("tags") or {}
        centre = el.get("center") or el
        if not t.get("name") or "lat" not in centre: continue
        street = " ".join(x for x in (t.get("addr:housenumber"), t.get("addr:street")) if x)
        rows.append({"name": t["name"], "distance_km": f"{km(lat, lng, centre['lat'], centre['lon']):.2f}",
                     "tag": next((x for x in tags if t.get(x.split("=")[0]) == x.split("=")[1]), ""),
                     "phone": t.get("phone") or t.get("contact:phone", ""), "website": t.get("website") or t.get("contact:website", ""),
                     "address": ", ".join(x for x in (street, t.get("addr:suburb") or t.get("addr:city")) if x), "source": ATTRIBUTION})
    return sorted(rows, key=lambda r: float(r["distance_km"]))


def cell_safe(text):
    """OSM text is public input: stop a spreadsheet reading it as a formula."""
    return "'" + text if re.match(r"[=@\t\r]|[+\-](?![\d ])", text) else text


def refuse(msg):
    print(f"refused: {msg}", file=sys.stderr); return 2


def main():
    ap = argparse.ArgumentParser(description="Nearby businesses from OpenStreetMap (ODbL).")
    ap.add_argument("--endpoint", help="Overpass interpreter URL (required, no default)")
    ap.add_argument("--geocoder", help="Nominatim base URL, needed with --place")
    ap.add_argument("--place"); ap.add_argument("--lat", type=float); ap.add_argument("--lng", type=float)
    ap.add_argument("--tag", action="append", default=[], help="key=value, for example craft=electrician")
    ap.add_argument("--radius", type=float, default=5.0, help="km, up to 25"); ap.add_argument("--out")
    ap.add_argument("--schedule", action="store_true", help="this is a scheduled or recurring run")
    ap.add_argument("--cache-dir", default=os.environ.get("CLINTON_SEO_CACHE") or str(pathlib.Path.home() / ".cache" / "clinton-seo" / "osm"))
    a = ap.parse_args()
    if not a.endpoint:
        return refuse("--endpoint is required and has no default. Use a self-hosted or paid Overpass instance for commercial work.")
    for url in (a.endpoint, a.geocoder):
        if url and urllib.parse.urlparse(url).scheme not in ("http", "https"):
            return refuse(f"not an http(s) URL: {url}")
    if a.schedule and a.geocoder and host_in(a.geocoder, PUBLIC_NOMINATIM):
        return refuse("no scheduled or recurring use of the public Nominatim host. Use a self-hosted or paid geocoder.")
    if not a.tag or not all(TAG.match(t) for t in a.tag):
        return refuse("give one or more --tag key=value (letters, digits, _ : - only)")
    if not 0 < a.radius <= 25:
        return refuse("--radius must be above 0 and at most 25 km")
    if a.place:
        if not a.geocoder: return refuse("--place needs --geocoder (or give --lat and --lng)")
    elif a.lat is None or a.lng is None:
        return refuse("give --lat and --lng, or --place with --geocoder")
    if host_in(a.endpoint, PUBLIC_OVERPASS):
        print("warning: public Overpass instance. Keep to occasional manual runs; its terms may not suit commercial work.", file=sys.stderr)
    cache = pathlib.Path(a.cache_dir)
    try:
        lat, lng = a.lat, a.lng
        if a.place:
            q = urllib.parse.urlencode({"q": a.place, "format": "jsonv2", "limit": 1})
            hits = request_json(f"{a.geocoder.rstrip('/')}/search?{q}", None, cache, min_gap=1.0)
            if not hits: raise ServiceError(f"the geocoder found nothing for {a.place!r}")
            lat, lng = float(hits[0]["lat"]), float(hits[0]["lon"])
            print(f"Centre: {hits[0].get('display_name', a.place)} ({lat:.5f}, {lng:.5f})")
        result = request_json(a.endpoint, urllib.parse.urlencode({"data": build_query(a.tag, lat, lng, a.radius)}), cache)
        if result.get("remark"): raise ServiceError(f"Overpass: {result['remark']}")
        rows = to_rows(result, a.tag, lat, lng)
    except ServiceError as e:
        print(f"error: {e}", file=sys.stderr); return 1
    except (KeyError, TypeError, AttributeError, IndexError, ValueError):
        print("error: the service reply was not in the expected shape", file=sys.stderr); return 1
    print(f"{len(rows)} named business(es) within {a.radius:g} km")
    for r in rows:
        print(f"  {float(r['distance_km']):6.2f} km  {r['name']}  [{r['tag']}]  {r['phone']}  {r['website']}".rstrip())
    if a.out:
        with open(a.out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, COLUMNS, lineterminator="\n"); w.writeheader()
            w.writerows({k: cell_safe(v) for k, v in r.items()} for r in rows)
        print(f"Wrote {a.out}")
    print("Caveats: Australian trades coverage in OSM is patchy and there are no reviews or ratings. A starting point, not a competitor list.")
    print(ATTRIBUTION)
    return 0


if __name__ == "__main__":
    sys.exit(main())
