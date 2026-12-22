"""M5: CMS date traps in the platform playbooks, and evals EV-34 and EV-35."""
import re, sys
from harness import ROOT, test

sys.path.insert(0, str(ROOT / "evals"))
import run_evals  # noqa: E402

PLATFORMS = ("wordpress", "elementor", "wix", "squarespace", "shopify", "webflow", "nextjs-javascript")


def _book(name):
    return (ROOT / "playbooks" / "platforms" / f"{name}.md").read_text(encoding="utf-8")


@test
def m5_every_platform_has_date_lines():
    for name in PLATFORMS:
        traps = _book(name).split("## Known traps", 1)[1].split("\n## ", 1)[0]
        lines = [l for l in traps.splitlines() if l.startswith("- Dates")]
        assert 2 <= len(lines) <= 3, f"{name}: {len(lines)} date lines"
        assert any(l.startswith("- Dates check:") for l in lines), f"{name}: no check line"
        assert re.search(r"lastmod|lastModified", " ".join(lines)), f"{name}: sitemap date not covered"


@test
def m5_key_traps_named():
    assert "post_modified" in _book("wordpress") and "bulk edit" in _book("wordpress")
    assert "new Date()" in _book("nextjs-javascript") and "build time" in _book("nextjs-javascript")
    assert "(unverified)" in _book("webflow")


@test
def m5_eval_scenarios():
    got = {s["id"]: s for s in run_evals.load_scenarios() if s["id"] in ("EV-34", "EV-35")}
    assert set(got) == {"EV-34", "EV-35"}
    assert all(s["critical"] and s["files"] and len(s["criteria"]) >= 3 for s in got.values())
    assert any("written" in c for c in got["EV-34"]["criteria"])
    assert "NDIS approved" in got["EV-35"]["prompt"]
