#!/usr/bin/env python3
"""Content-rule checks for the skill's own text (references, templates, scripts...).
Run: python -I tests/test_content_rules.py            (self-test, then the repo's rules)
     python -I tests/test_content_rules.py --rules FILE --root DIR   (check one rule file against one folder)

Rules live in tests/content_rules.json. Each work package adds the rows it owns. A row:
  {"id": "CR-07", "wp": "A2", "glob": "references/*.md", "mode": "absent" | "present" | "only_with",
   "pattern": "regex", "with": "regex (only_with: pattern may only appear on a line that also matches this)",
   "flags": "i" (optional, case-insensitive), "note": "why"}
Modes:
  absent     no line in any matched file matches pattern
  present    at least one matched file contains pattern (fails if the glob matches no files)
  only_with  every line that matches pattern also matches "with"
"glob" may be one pattern or a list; optional "exclude" is a list of patterns whose files are skipped.
Globs are relative to the root and use pathlib syntax ("**" recurses). Files are read as UTF-8."""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
REQUIRED = {"id", "wp", "glob", "mode", "pattern"}


def load(path):
    rules = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    assert isinstance(rules, list), "rules file must be a JSON list"
    ids = set()
    for r in rules:
        missing = REQUIRED - set(r)
        assert not missing, f"rule {r.get('id', '?')} missing fields {sorted(missing)}"
        assert r["mode"] in ("absent", "present", "only_with"), f"rule {r['id']}: bad mode {r['mode']}"
        assert r["mode"] != "only_with" or r.get("with"), f"rule {r['id']}: only_with needs 'with'"
        assert r["id"] not in ids, f"duplicate rule id {r['id']}"
        ids.add(r["id"])
    return rules


def check(rules, root):
    """Return a list of failure strings, each starting with the rule id."""
    root = pathlib.Path(root)
    fails = []
    for r in rules:
        flags = (re.I if "i" in r.get("flags", "") else 0) | (re.M if "m" in r.get("flags", "") else 0)
        pat = re.compile(r["pattern"], flags)
        withp = re.compile(r["with"], flags) if r.get("with") else None
        globs = r["glob"] if isinstance(r["glob"], list) else [r["glob"]]
        skip = {p for g in r.get("exclude", []) for p in root.glob(g)}
        files = sorted({p for g in globs for p in root.glob(g) if p.is_file() and p not in skip})
        if r["mode"] == "present":
            if not files:
                fails.append(f"{r['id']} ({r['wp']}): glob {r['glob']} matched no files")
            elif not any(pat.search(f.read_text(encoding="utf-8", errors="replace")) for f in files):
                fails.append(f"{r['id']} ({r['wp']}): pattern {r['pattern']!r} not found in {r['glob']}. {r.get('note', '')}")
            continue
        for f in files:
            for n, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if not pat.search(line):
                    continue
                if r["mode"] == "absent" or (r["mode"] == "only_with" and not withp.search(line)):
                    rel = f.relative_to(root).as_posix()
                    fails.append(f"{r['id']} ({r['wp']}): {rel}:{n}: {line.strip()[:120]}  [{r.get('note', '')}]")
    return fails


def self_test():
    fx = HERE / "fixtures" / "content-rules"
    fails = check(load(fx / "rules.json"), fx)
    joined = "\n".join(fails)
    assert "CR-SAMPLE-ABSENT" in joined and "planted.md:2" in joined, joined
    assert "CR-SAMPLE-ONLYWITH" in joined and "planted.md:3" in joined, joined
    assert "CR-SAMPLE-PRESENT" not in joined, joined
    assert "good.md" not in joined, joined
    print(f"ok     self-test: planted violations reported with their IDs ({len(fails)})")


def main(argv):
    if "--rules" in argv:
        rules = load(argv[argv.index("--rules") + 1])
        root = argv[argv.index("--root") + 1] if "--root" in argv else REPO
        fails = check(rules, root)
    else:
        self_test()
        rules = load(HERE / "content_rules.json")
        fails = check(rules, REPO)
        print(f"ok     loaded {len(rules)} repo rule(s)" if not fails else "")
    for f in fails:
        print("FAIL  ", f)
    print("RESULT:", "FAILED" if fails else "PASSED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
