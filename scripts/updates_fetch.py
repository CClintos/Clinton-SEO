#!/usr/bin/env python3
"""Compare Google's Search Status Dashboard feed with the update log and propose changes.
Usage: updates_fetch.py [--feed URL_OR_FILE] [--data data/google-updates.json] [--write] [--summary FILE]
Prints a report and writes nothing unless --write is given. --summary writes a Markdown pull request body.
Entries are matched by the incident id in their source URL. Ranking incidents missing from the log are
proposed as new entries. Empty fields are filled and a preannounced entry is moved forward when it
starts or finishes; any other difference is reported as a conflict and left for a person. Names and
notes are never changed. The rollout start comes from Google's update text, never from the feed's
"begin" time (that can be the preannouncement); if the text is unclear the start is left blank.
Feed text is untrusted: only a cleaned incident title is ever copied.
When GITHUB_OUTPUT is set, changed=true or changed=false is added to it.
Exit 0: worked, with or without changes. Exit 1: the data file cannot be read, parsed or written.
Exit 2: the feed is bad or unreachable, or the arguments are wrong."""
import sys, os, json, re, argparse, datetime, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import fetch_bytes, parse_when

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, "..", "data", "google-updates.json")
FEED = "https://status.search.google.com/incidents.json"
INCIDENT = "https://status.search.google.com/incidents/"
ID_RE = re.compile(r"(?:https://status\.search\.google\.com/)?incidents/([A-Za-z0-9]{8,40})")
MONTHS = ("January February March April May June July August September October November December").split()
ON_DATE = r"(%s) (\d{1,2}), (\d{4})" % "|".join(MONTHS)
STAGES = {"preannounced": 0, "rolling_out": 1, "complete": 2}


class Bad(Exception):
    pass


def clean(s, limit=80):
    """A feed title reduced to plain characters: no markup, mentions, links or control characters."""
    s = re.sub(r"<[^<>]*>", " ", str(s)[:1000])
    s = "".join(" " if unicodedata.category(c)[0] in "CZ" else c for c in s)
    s = re.sub(r"(?i)\bwww\.", "", re.sub(r"[^\w .,()+&'/-]|_", "", s))
    return " ".join(s.split())[:limit].strip()


def stamp(s):
    """A feed time as an aware UTC datetime, or None."""
    try:
        d = parse_when(s)
    except (TypeError, ValueError, OverflowError):
        return None
    return d if isinstance(d, datetime.datetime) else None


def iso(d):
    return d.isoformat(timespec="seconds") if d else None


def said_date(text, lead):
    """The single date written after `lead` in text, or None when absent, invalid or contradictory."""
    found = set()
    for m, d, y in re.findall(lead + ON_DATE, text):
        try:
            found.add(datetime.date(int(y), MONTHS.index(m) + 1, int(d)))
        except ValueError:
            return None
    return found.pop() if len(found) == 1 else None


def title_key(name):
    """A name for comparing: cleaned, any case, without a trailing "preannounced"."""
    return re.sub(r" preannounced$", "", clean(name).casefold())


def kind_of(name):
    words = set(re.findall(r"[a-z]+", name.lower()))
    if {"core", "spam"} <= words:
        return "core+spam"
    return next((k for k in ("discover", "spam", "core") if k in words), None)


def read_incident(raw):
    """Facts from one feed incident, or None when it is unusable."""
    if not isinstance(raw, dict):
        return None
    m = ID_RE.fullmatch(str(raw.get("uri", "")))
    name, begin = clean(raw.get("external_desc") or ""), stamp(raw.get("begin"))
    if not m or not name or not begin:
        return None
    ups = raw.get("updates") if isinstance(raw.get("updates"), list) else []
    posts = sorted(((stamp(u.get("when") or u.get("created")), " ".join(re.sub(r"<[^<>]*>", " ", str(u.get("text", ""))[:4000]).split()))
                    for u in ups if isinstance(u, dict)), key=lambda p: (p[0] is None, p[0] or begin))
    pre = next((t for t, x in posts if x.startswith("Preannounced ")), None)
    release = [(t, x) for t, x in posts if x.startswith("Released the ")]
    end = stamp(raw.get("end"))
    done_text = next((d for d in (said_date(x, r"rollout was complete as of ") for _, x in posts) if d), None)
    start, how = None, ""
    if release:
        posted, text = release[0]
        start = said_date(text, r"^Released the [^.]{0,100}? on ")
        if start:
            how = "date stated in Google's update text"
            if posted and not (pre or posted - datetime.timedelta(days=60)).date() <= start <= posted.date() + datetime.timedelta(days=1):
                start, how = None, ""
        elif posted and not pre and not re.search(ON_DATE, text):
            start, how = posted.date(), "date of Google's release post, which states no other date"
    done = end or done_text
    status = "complete" if done else "rolling_out" if release else "preannounced" if pre else None
    facts = {"status": status, "preannounced_at": iso(pre), "started_at": start.isoformat() if start else None,
             "disclosed_at": iso(release[0][0]) if release else None, "completed_at": iso(end) if end else
             (done_text.isoformat() if done_text else None),
             "end_date": (done_text or end.date()).isoformat() if done else None}
    ranking = raw.get("service_name") == "Ranking"
    return {"id": m[1], "name": name, "service": clean(raw.get("service_name") or "unknown", 40) or "unknown",
            "ranking": ranking, "begin": begin, "pre": pre, "start": start, "how": how,
            "facts": {k: v for k, v in facts.items() if v}}


def read_feed(src):
    if re.match(r"(?i)https?://", src):
        status, body = fetch_bytes(src, timeout=30)
        if status != 200:
            raise Bad(f"cannot fetch the feed (HTTP status {status}; 0 means no response)")
    else:
        try:
            with open(src, "rb") as f:
                body = f.read(10_000_000)
        except OSError as e:
            raise Bad(f"cannot read the feed file: {e}")
    try:
        raw = json.loads(body.decode("utf-8-sig"))
    except (ValueError, RecursionError):
        raise Bad("the feed is not valid JSON")
    if not isinstance(raw, list):
        raise Bad("the feed is not a list of incidents")
    found = [i for i in map(read_incident, raw) if i]
    if not found:
        raise Bad("the feed has no usable incidents (has its format changed?)")
    unique = {}
    for i in found:
        unique.setdefault(i["id"], i)
    return sorted(unique.values(), key=lambda i: i["begin"]), len(raw) - len(found)


def same(field, old, new):
    """Do a logged value and a proposed one agree? A date only agrees with a time on that day."""
    if old == new:
        return True
    if not (field.endswith("_at") or field in ("date", "end_date")):
        return False
    try:
        a, b = parse_when(old), parse_when(new)
    except (TypeError, ValueError):
        return False
    times = [isinstance(v, datetime.datetime) for v in (a, b)]
    if all(times):
        return abs((a - b).total_seconds()) < 60
    if any(times):   # accept the day in UTC or in Google's Pacific time
        t, d = (a, b) if times[0] else (b, a)
        return d in (t.date(), (t - datetime.timedelta(hours=8)).date())
    return a == b


def compare(entry, inc):
    """(fields to set, conflicts) for a logged entry against its feed incident."""
    new, conflicts, facts = {}, [], dict(inc["facts"])
    old_status, status = entry.get("status"), facts.get("status")
    advancing = old_status in STAGES and STAGES.get(status, -1) > STAGES[old_status]
    for k, v in facts.items():
        if not entry.get(k) or (k == "status" and advancing):
            new[k] = v
        elif not same(k, entry[k], v):
            conflicts.append((k, entry[k], v))
    start = facts.get("started_at") or entry.get("started_at")
    if start and not same("date", entry.get("date"), start[:10]):
        # A preannounced entry is dated by its announcement; once it starts, the log dates it by the start.
        was_announcement = old_status == "preannounced" and inc["pre"] and same("date", entry.get("date"), inc["pre"].date().isoformat())
        if was_announcement and "started_at" in new:
            new["date"] = start[:10]
        else:
            conflicts.append(("date", entry.get("date"), start[:10]))
    if "end_date" in new and new["end_date"] < str(new.get("date", entry.get("date"))):
        conflicts.append(("end_date", entry.get("date"), new.pop("end_date")))
    if title_key(entry.get("name", "")) != title_key(inc["name"]):
        conflicts.append(("name", entry.get("name"), inc["name"]))
    return new, conflicts


def new_entry(inc, kind):
    f = inc["facts"]
    day = inc["start"] or (inc["pre"] or inc["begin"]).date()
    notes = "Proposed from the Search Status Dashboard feed; check the wording."
    if f.get("status") == "preannounced":
        notes += " Preannounced, not yet rolled out."
    elif not inc["start"]:
        notes += f" Rollout start not clear from Google's text; date is the {'preannouncement' if inc['pre'] else 'dashboard'} date."
    end = f.get("end_date")
    entry = {"date": day.isoformat(), "name": inc["name"], "kind": kind, "source": INCIDENT + inc["id"], "notes": notes}
    entry.update({k: v for k, v in f.items() if k != "end_date" or end >= day.isoformat()})
    return entry


def plan(data, incidents):
    """Work out the changes. Returns (changes {index: fields}, additions, conflicts, notes)."""
    ups = data["updates"]
    by_id, names = {}, {}
    for n, u in enumerate(ups):
        m = ID_RE.match(str(u.get("source", "")))
        if m:
            by_id.setdefault(m[1], n)
        names.setdefault(title_key(u.get("name", "")), n)
    oldest = min((str(u.get("date")) for u in ups), default="")
    changes, additions, conflicts, notes = {}, [], [], []
    for inc in incidents:
        label = f"{inc['name']} ({inc['id']})"
        if inc["id"] in by_id:
            n = by_id[inc["id"]]
            new, bad = compare(ups[n], inc)
            if new:
                changes[n] = new
            conflicts += [(ups[n].get("name"), *c) for c in bad]
            if "status" in new and re.search(r"(?i)not yet|scheduled|preannounced$", f"{ups[n].get('notes', '')}\n{ups[n].get('name')}") \
                    and new["status"] != "preannounced":
                notes.append(f"{ups[n].get('name')}: the name or notes may be out of date now; edit them by hand.")
        elif inc["begin"].date().isoformat() < oldest:
            continue
        elif title_key(inc["name"]) in names:
            notes.append(f"{label}: an entry with this name is logged without this incident id; not changed.")
            continue
        elif not inc["ranking"]:
            notes.append(f"{label}: not logged, service is {inc['service']}, not Ranking.")
            continue
        elif not kind_of(inc["name"]):
            notes.append(f"{label}: Ranking incident of an unknown kind; add it by hand if it belongs in the log.")
            continue
        else:
            additions.append(new_entry(inc, kind_of(inc["name"])))
        touched = inc["id"] not in by_id or by_id[inc["id"]] in changes
        if touched and inc["ranking"]:
            if inc["facts"].get("status") != "preannounced" and not inc["start"]:
                notes.append(f"{label}: rollout start is unclear in Google's text, so started_at is left blank.")
            elif inc["start"]:
                notes.append(f"{label}: start {inc['start']} is the {inc['how']}.")
    return changes, additions, conflicts, notes


def entry_spans(text):
    """(start, end) character offsets of each object in the top-level "updates" array."""
    m = re.search(r'(?m)^\s*"updates"\s*:\s*\[', text)
    if not m:
        raise ValueError('cannot find the "updates" array')
    pos, spans, dec, skip = m.end(), [], json.JSONDecoder(), re.compile(r"[\s,]*")
    while True:
        pos = skip.match(text, pos).end()
        if text[pos] == "]":
            return spans
        _, end = dec.raw_decode(text, pos)
        spans.append((pos, end))
        pos = end


def dumps(v):
    return json.dumps(v, ensure_ascii=False)


def edit_entry(chunk, fields):
    """Set fields in one object's text, keeping its layout."""
    for k, v in fields.items():
        m = re.search(r'(?<!\\)"%s"\s*:\s*' % re.escape(k), chunk)
        if m:
            _, end = json.JSONDecoder().raw_decode(chunk, m.end())
            chunk = chunk[:m.end()] + dumps(v) + chunk[end:]
            continue
        body = chunk[:-1].rstrip()
        multi = re.match(r"\{\s*?\n([ \t]+)", chunk)
        sep = ",\n" + multi[1] if multi else ", "
        chunk = body + sep + f"{dumps(k)}: {dumps(v)}" + chunk[len(body):]
    return chunk


def rewrite(text, changes, additions, today):
    """New file text (LF newlines in, LF out) with only the affected lines touched."""
    spans = entry_spans(text)
    if additions:
        last = spans[-1][1]
        block = "".join(",\n    {\n" + ",\n".join(f"      {dumps(k)}: {dumps(v)}" for k, v in e.items()) + "\n    }"
                        for e in additions)
        text = text[:last] + block + text[last:]
    for n in sorted(changes, reverse=True):
        a, b = spans[n]
        text = text[:a] + edit_entry(text[a:b], changes[n]) + text[b:]
    return re.sub(r'(?m)^(\s*"last_verified"\s*:\s*)"[^"]*"', lambda m: m[1] + dumps(today), text, count=1)


def code(v, limit=120):
    """A value as inline code, so nothing in it renders as Markdown or notifies anyone."""
    return "`" + " ".join(str(v).split()).replace("`", "'")[:limit] + "`"


def report(ups, changes, additions, conflicts, notes, skipped):
    lines = []
    if additions:
        lines += ["", "### Proposed new entries"]
        for e in additions:
            lines.append(f"- {code(e['name'])} ({e['kind']}), {e['source']}")
            lines += [f"  - {k}: {code(v)}" for k, v in e.items() if k not in ("name", "kind", "source", "notes")]
    if changes:
        lines += ["", "### Proposed changes to logged entries"]
        for n, fields in sorted(changes.items()):
            lines.append(f"- {code(ups[n].get('name'))}")
            lines += [f"  - {k}: {code(ups[n][k]) + ' to ' if ups[n].get(k) else 'add '}{code(v)}" for k, v in fields.items()]
    if not changes and not additions:
        lines += ["", "No changes proposed."]
    if conflicts:
        lines += ["", "### Conflicts (not applied, please check)"]
        lines += [f"- {code(name)} {field}: log has {code(old)}, feed suggests {code(new)}" for name, field, old, new in conflicts]
    if notes or skipped:
        lines += ["", "### Notes"] + [f"- {code(x, 300)}" for x in notes]
        if skipped:
            lines.append(f"- {skipped} feed item(s) skipped as malformed or without a safe incident address.")
    return "\n".join(lines).strip() + "\n"


REVIEW = """## Google update log: proposed changes

A bot built this from the Search Status Dashboard feed. A person checks dates and wording against the
incident pages before merging. Nothing here merges itself.

- [ ] Dates match Google's incident pages
- [ ] Notes reworded in our own words
- [ ] Tests run: GitHub does not start them for a pull request opened by this workflow. Close and reopen
      this pull request (or push a commit to its branch) and the tests workflow will run.

"""


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--feed", default=FEED); ap.add_argument("--data", default=DEFAULT)
    ap.add_argument("--write", action="store_true"); ap.add_argument("--summary")
    a = ap.parse_args()
    try:
        incidents, skipped = read_feed(a.feed)
    except Bad as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    try:
        with open(a.data, "rb") as f:
            raw = f.read()
        bom = raw.startswith(b"\xef\xbb\xbf")
        source = raw.decode("utf-8-sig")
        crlf = "\r\n" in source
        text = source.replace("\r\n", "\n")
        data = json.loads(text)
        ups = data["updates"]
        if not ups or not all(isinstance(u, dict) and u.get("name") and u.get("date") for u in ups):
            raise ValueError('every entry in "updates" needs a name and a date')
        changes, additions, conflicts, notes = plan(data, incidents)
        body = report(ups, changes, additions, conflicts, notes, skipped)
        changed = bool(changes or additions)
        if changed and a.write:
            today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
            out = rewrite(text, changes, additions, max(today, str(data.get("last_verified", ""))))
            check = json.loads(out)["updates"]
            if check != [{**u, **changes.get(n, {})} for n, u in enumerate(ups)] + additions:
                raise ValueError("the edited file does not match the plan; nothing written")
            out = out.replace("\n", "\r\n") if crlf else out
            with open(a.data, "wb") as f:
                f.write((b"\xef\xbb\xbf" if bom else b"") + out.encode("utf-8"))
        if a.summary:
            with open(a.summary, "w", encoding="utf-8", newline="\n") as f:
                f.write(REVIEW + body)
    except (OSError, ValueError, KeyError, TypeError, IndexError, RecursionError) as e:
        print(f"error: {a.data}: {e}", file=sys.stderr)
        return 1
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    print(body, end="")
    print(f"changed: {str(changed).lower()}" + ("" if a.write or not changed else " (not written; use --write)"))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"changed={str(changed).lower()}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
