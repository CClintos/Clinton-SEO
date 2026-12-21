#!/usr/bin/env python3
"""Validate JSON-LD in files or URLs: parses, required properties, placeholders, visible-content match, risky markup.
Usage: schema_validate.py FILE_OR_URL_OR_DIR... [--check-sameas] [--strict]
Levels: CRITICAL (broken, placeholder or missing a property Google requires), WARNING (check it), INFO.
Across all inputs it also checks that each @id describes the same thing on every page.
--check-sameas fetches each sameAs URL and reports any that does not return 200. --strict exits 2 on any CRITICAL.
Not a replacement for Google's tools, which have no public API: test in the Rich Results Test, then
validator.schema.org, then watch the Search Console enhancement reports.
A file holding only script blocks is treated as a snippet template: its placeholders are INFO, not CRITICAL."""
import sys, os, re, json, pathlib, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch, parse, read_text_any

# Properties Google lists as required for the rich result (developers.google.com/search, checked 2026-12-22).
REQUIRED = {"LocalBusiness": ["name", "address"], "Product": ["name"], "Review": ["author", "reviewRating", "itemReviewed"],
            "AggregateRating": ["ratingValue", "itemReviewed"], "JobPosting": ["title", "description", "datePosted", "hiringOrganization", "jobLocation"],
            "Event": ["name", "startDate", "location"], "BreadcrumbList": ["itemListElement"], "AggregateOffer": ["lowPrice", "priceCurrency"]}
# Useful but not required by Google: reported as warnings.
RECOMMENDED = {"LocalBusiness": ["telephone"], "Organization": ["name", "url"], "Service": ["name", "provider"],
               "Article": ["headline", "author", "datePublished"], "BlogPosting": ["headline", "author", "datePublished"],
               "NewsArticle": ["headline", "author", "datePublished"], "FAQPage": ["mainEntity"], "Person": ["name"]}
SUB = set("""AccountingService Accountant AnimalShelter ArchiveOrganization Attorney AutoBodyShop AutoDealer AutoPartsStore AutoRental
AutoRepair AutoWash AutomotiveBusiness Bakery BankOrCreditUnion BarOrPub BeautySalon BedAndBreakfast BikeStore BookStore Brewery
CafeOrCoffeeShop Campground ChildCare ClothingStore ComputerStore ConvenienceStore DaySpa Dentist DepartmentStore DryCleaningOrLaundry
Electrician ElectronicsStore EmergencyService EmploymentAgency EntertainmentBusiness ExerciseGym FastFoodRestaurant FinancialService
Florist FoodEstablishment FurnitureStore GardenStore GasStation GeneralContractor GolfCourse GovernmentOffice GroceryStore HVACBusiness
HairSalon HardwareStore HealthAndBeautyBusiness HealthClub HobbyShop HomeAndConstructionBusiness HomeGoodsStore Hostel Hotel
HousePainter IceCreamShop InsuranceAgency InternetCafe JewelryStore LegalService Library LiquorStore Locksmith LodgingBusiness
MedicalBusiness MedicalClinic MensClothingStore MobilePhoneStore Motel MotorcycleDealer MotorcycleRepair MovingCompany MusicStore
NailSalon Notary OfficeEquipmentStore Optician OutletStore PetStore Pharmacy Physician Plumber ProfessionalService RadioStation
RealEstateAgent RecyclingCenter Resort Restaurant RoofingContractor SelfStorage ShoeStore ShoppingCenter SportingGoodsStore
SportsActivityLocation Store TattooParlor TireShop TouristInformationCenter ToyStore TravelAgency VeterinaryCare Winery Optometric
Dermatology Physiotherapy""".split())
RETIRED = {"HowTo": "HowTo has no Google rich result (info only; the markup is still valid Schema.org)",
           "FAQPage": "FAQPage has no Google rich result since May 2026 (info only); keep it only if the FAQ is visible and useful",
           "SpecialAnnouncement": "SpecialAnnouncement has no Google rich result (info only)",
           "ClaimReview": "ClaimReview has no Google rich result (info only)"}
# A node under one of these keys only points at someone, so Google's requirements for its own page do not apply.
REFERENCE_KEYS = {"provider", "publisher", "author", "seller", "brand", "organizer", "performer", "hiringOrganization",
                  "itemReviewed", "parentOrganization", "worksFor", "manufacturer", "memberOf", "creator", "sponsor", "about", "mentions"}
DATE_KEYS = ("datePublished", "dateModified", "datePosted", "startDate", "endDate", "validThrough", "uploadDate", "priceValidUntil")
PLACEHOLDER_EXACT = {"NAME", "PHONE", "TITLE", "AUTHOR", "SERVICE", "AREA", "PROFILE URLS", "Q?", "A.", "YYYY-MM-DD", "TODO", "TBC"}
PLACEHOLDER = re.compile(r"EXAMPLE\.com|\bREPLACE(?:_[A-Z]+)*\b|\[(?:Business Name|City|State|Phone|Address|URL|Email)\]"
                         r"|\[(?:Your|INSERT)[^\]]*\]|(?i:lorem ipsum)|XXXX|YYYY-MM-DD|\b0000[ -]?000\b")


def walk(o, key="", parent=None):
    """Yield (node, key it sits under, parent type list) for every dict with @type, at any depth."""
    if isinstance(o, list):
        for x in o:
            yield from walk(x, key, parent)
    elif isinstance(o, dict):
        mine = types(o)
        if mine:
            yield o, key, parent or []
        for k, v in o.items():
            yield from walk(v, k, mine or parent)


def types(n):
    t = n.get("@type", [])
    return [x for x in (t if isinstance(t, list) else [t]) if isinstance(x, str)]


def kind(t):
    return "LocalBusiness" if t in SUB else t


def empty(v):
    return v is None or v == "" or v == [] or v == {}


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)


def digits(s):
    d = re.sub(r"\D", "", s)
    return "0" + d[2:] if d.startswith("61") and len(d) > 9 else d


def check_node(n, key, parent, ids, vis, add):
    ts = types(n)
    full = dict(ids.get(n.get("@id"), {}), **n)      # a reference by @id borrows the full definition's properties
    reference = key in REFERENCE_KEYS or (n.get("@id") and not set(n) - {"@type", "@id", "name"})
    local = any(kind(t) == "LocalBusiness" for t in ts)
    for t in ts:
        k = kind(t)
        need = list(REQUIRED.get(k, []))
        if k in ("Review", "AggregateRating") and key in ("review", "reviews", "aggregateRating") and "itemReviewed" in need:
            need.remove("itemReviewed")              # nested inside the thing reviewed
        if k == "JobPosting" and full.get("jobLocationType") == "TELECOMMUTE" and not empty(full.get("applicantLocationRequirements")):
            need.remove("jobLocation")
        for r in need:
            if empty(full.get(r)):
                if reference:
                    continue
                add("CRITICAL", f"{t} missing '{r}'")
        for r in RECOMMENDED.get(k, []):
            if empty(full.get(r)) and not reference:
                add("WARNING", f"{t} missing '{r}' (recommended)")
        if k == "Product" and not reference and all(empty(full.get(x)) for x in ("offers", "review", "aggregateRating")):
            add("CRITICAL", f"{t} needs one of offers, review or aggregateRating")
        if k == "Offer" and key == "offers" and any(x == "Product" for x in parent):
            spec = full.get("priceSpecification")
            if empty(full.get("price")) and not (isinstance(spec, dict) and not empty(spec.get("price"))):
                add("CRITICAL", "Product Offer missing 'price'")
        if k == "AggregateRating" and empty(full.get("ratingCount")) and empty(full.get("reviewCount")):
            add("CRITICAL", "AggregateRating needs ratingCount or reviewCount")
        if k == "Event" and isinstance(full.get("location"), dict) and empty(full["location"].get("address")) and "VirtualLocation" not in types(full["location"]):
            add("CRITICAL", f"{t} location missing 'address'")
        if t in RETIRED:
            add("INFO", RETIRED[t])
        if t in ("Article", "BlogPosting") and "dateModified" not in full:
            add("INFO", f"{t} has no dateModified (add only if true)")
        if t == "FAQPage":
            me = full.get("mainEntity") or []
            for q in (me if isinstance(me, list) else [me]):
                qt = str(q.get("name", "") if isinstance(q, dict) else "").lower().strip()
                if qt and vis is not None and " ".join(qt.split())[:40] not in vis:
                    add("WARNING", f"FAQ question not visible on page: {qt[:60]}")
    if local and not reference and "@id" not in n:
        add("WARNING", f"{ts[0]} has no stable @id")
    rated = any(not empty(n.get(x)) for x in ("aggregateRating", "review"))
    if rated and (local or "Organization" in ts) and key not in ("itemReviewed",):
        add("WARNING", f"{ts[0]} has its own review/rating markup: self-serving reviews are not eligible for stars. Remove unless this site reviews other businesses.")
    elif any(t in ("Review", "AggregateRating") for t in ts) and key not in ("review", "reviews", "aggregateRating"):
        add("WARNING", "review/rating markup present: only for real reviews that are visible on the page")
    for k in DATE_KEYS:
        v = n.get(k)
        if isinstance(v, str) and v and "YYYY" not in v:
            if not re.match(r"\d{4}-\d{2}-\d{2}($|T)", v):
                add("WARNING", f"{k} is not an ISO 8601 date: {v[:30]}")
            elif "T" in v and not re.search(r"(Z|[+-]\d{2}(:?\d{2})?)$", v):
                add("WARNING", f"{k} has a time but no timezone: {v}")
    if local and not reference and vis is not None:
        nap(n, vis, add)


def nap(n, vis, add):
    """Name, address and phone in the markup should also be visible on the page."""
    norm = lambda s: " ".join(str(s).lower().split())
    name, tel, addr = n.get("name"), n.get("telephone"), n.get("address")
    if isinstance(name, str) and name not in PLACEHOLDER_EXACT and norm(name) not in vis:
        add("WARNING", f"NAP: name '{name}' is not visible on the page")
    if isinstance(tel, str) and len(digits(tel)) >= 6:
        seen = [digits(m) for m in re.findall(r"\+?\d[\d ()\-.]{4,}\d", vis)]
        if not any(digits(tel) in s for s in seen):
            add("WARNING", f"NAP: telephone '{tel}' is not visible on the page")
    if isinstance(addr, dict):
        for k in ("streetAddress", "addressLocality"):
            v = addr.get(k)
            if isinstance(v, str) and v and norm(v) not in vis:
                add("WARNING", f"NAP: {k} '{v}' is not visible on the page")


def load_blocks(label, text):
    """(visible text or None, [parsed JSON], [parse errors]). .jsonld and .json files are one raw block."""
    if str(label).lower().endswith((".jsonld", ".json")):
        raws, vis = [text], None
    else:
        p = parse(text)
        raws, vis = p.jsonld, " ".join(" ".join(p.text).split()).lower()
    data, errors = [], []
    for raw in raws:
        try:
            data.append(json.loads(raw))
        except ValueError as e:
            errors.append(f"JSON does not parse ({str(e)[:50]})")
    return vis, data, errors


def validate(docs):
    """docs: [(label, text)]. Returns [(label, level, message)], cross-page findings included."""
    loaded = [(label, *load_blocks(label, text)) for label, text in docs]
    ids, seen, names = {}, {}, {}
    for label, _, data, _ in loaded:
        for n, _, _ in walk(data):
            i = n.get("@id")
            if not i:
                continue
            ids.setdefault(i, {}).update({k: v for k, v in n.items() if not empty(v)})
            for k in ("@type", "name", "url", "telephone", "address"):
                if not empty(n.get(k)):
                    seen.setdefault((i, k), {}).setdefault(json.dumps(n[k], sort_keys=True), str(label))
            if any(kind(t) == "LocalBusiness" for t in types(n)) and isinstance(n.get("name"), str):
                names.setdefault(n["name"].lower(), {}).setdefault(i, str(label))
    out = []
    # A file holding only script blocks (no <html> or <body>, no text) is a snippet template, not a page.
    snippets = {label for label, text in docs if str(label).lower().endswith((".html", ".htm"))
                and not re.search(r"<(html|body)[\s>]", text, re.I) and not load_blocks(label, text)[0]}
    for label, vis, data, errors in loaded:
        found = []
        add = lambda level, msg: found.append((str(label), level, msg))
        if not data and not errors:
            add("INFO", "no JSON-LD found")
        for e in errors:
            add("CRITICAL", e)
        for block in data:
            for n, key, parent in walk(block):
                check_node(n, key, parent, ids, vis, add)
            for s in strings(block):
                if s in PLACEHOLDER_EXACT or PLACEHOLDER.search(s):
                    if label in snippets:
                        add("INFO", f"placeholder to replace before publishing: {s[:60]}")
                    else:
                        add("CRITICAL", f"placeholder text left in markup: {s[:60]}")
        out += list(dict.fromkeys(found))
    for (i, k), values in seen.items():
        if len(values) > 1:
            out.append((", ".join(values.values()), "WARNING", f"@id {i} has different {k} values on different pages"))
    for name, found_ids in names.items():
        if len(found_ids) > 1:
            out.append((", ".join(found_ids.values()), "WARNING", f"'{name}' uses more than one @id: {', '.join(found_ids)}"))
    return out


def check_sameas(docs):
    urls = {}
    for label, text in docs:
        for n, _, _ in walk(load_blocks(label, text)[1]):
            v = n.get("sameAs") or []
            for u in (v if isinstance(v, list) else [v]):
                if isinstance(u, str) and u.startswith("http"):
                    urls.setdefault(u, str(label))
    out = []
    for u, label in urls.items():
        st = fetch(u)[0]
        if st != 200:
            out.append((label, "WARNING", f"sameAs did not return 200 (got {st or 'no response'}; some social sites block scripts, so open it): {u}"))
    return out


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("inputs", nargs="*"); ap.add_argument("--check-sameas", action="store_true"); ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    if not a.inputs:
        print(__doc__)
        return 1
    docs, failed = [], []
    for x in a.inputs:
        if x.startswith("http"):
            st, _, _, body = fetch(x)
            if st != 200:
                failed.append((x, "CRITICAL", f"could not fetch the page (status {st})"))
            else:
                docs.append((x, body))
            continue
        paths = [p for e in ("*.html", "*.htm", "*.jsonld") for p in sorted(pathlib.Path(x).rglob(e))] if os.path.isdir(x) else [x]
        for p in paths:
            try:
                docs.append((str(p), read_text_any(p)))
            except OSError as e:
                failed.append((str(p), "CRITICAL", f"cannot read file ({e.strerror})"))
    findings = failed + validate(docs) + (check_sameas(docs) if a.check_sameas else [])
    for label, level, msg in findings:
        print(f"{label}: [{level}] {msg}")
    for label, _ in docs:
        if not any(f[0] == label and f[1] != "INFO" for f in findings):
            print(f"{label}: OK")
    return 2 if a.strict and any(f[1] == "CRITICAL" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
