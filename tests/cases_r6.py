"""R6: source tiers in the evidence register."""
import re
from harness import ROOT, test

TIERS = {"official", "trade_press", "vendor_study", "anecdotal"}


def r6_problems(text):
    out, rows = [], 0
    for i, line in enumerate(text.splitlines(), 1):
        if not line.startswith("|"):
            continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if c[0] == "Topic" or set(c[0]) <= set("-: "):
            continue
        rows += 1
        if len(c) != 6 or c[4] not in TIERS:
            out.append(f"line {i}: needs six columns and a known source tier")
        elif c[3].lower().startswith("confirmed") and c[4] != "official" and re.search(r"google|search console|business profile|gbp|rater guidelines", c[0], re.I):
            out.append(f"line {i}: a Google claim is Confirmed without an official source")
    return out, rows


@test
def r6_register_rows_have_a_valid_tier():
    out, rows = r6_problems((ROOT / "sources" / "evidence-register.md").read_text(encoding="utf-8"))
    assert rows > 250 and not out, out[:5]


@test
def r6_checker_catches_bad_rows():
    row = "| {} | https://example.com/ | use | {} | {} | 2026-12-22 |"
    bad = [row.format("Google changed X", "Confirmed", "trade_press"), row.format("X", "Confirmed", "blog"), "| X | https://example.com/ | use | Confirmed | 2026-12-22 |"]
    good = [row.format("Google changed X", "Evidence informed", "trade_press"), row.format("Google changed X", "Confirmed", "official")]
    assert all(r6_problems(b)[0] for b in bad) and not any(r6_problems(g)[0] for g in good)
