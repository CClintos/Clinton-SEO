"""M1: MSP and IT services playbook, its README row and the MSP case in EV-13."""
import re

from harness import ROOT, test

BOOKS = ROOT / "playbooks" / "industries"


def _sections(name):
    parts = re.split(r"(?m)^## (.+?)\s*$", (BOOKS / name).read_text(encoding="utf-8"))
    return dict(zip(parts[1::2], parts[2::2]))


@test
def m1_headings_match_engineering():
    msp, eng = _sections("msp-it-services.md"), _sections("engineering.md")
    assert list(msp) == list(eng), list(msp)
    assert all(v.strip() for v in msp.values())
    assert len(re.findall(r"(?m)^\d+\. ", msp["Buyer question patterns"])) == 10
    assert "references/23" in msp["Compliance"]


@test
def m1_required_coverage():
    sec = {k: v.lower() for k, v in _sections("msp-it-services.md").items()}
    for word in ("managed it support", "cyber security", "microsoft 365", "cloud", "backup", "phones",
                 "projects", "ad hoc support", "support now", "change provider"):
        assert word in sec["Page set"], word
    for word in ("staff count", "sites", "current provider", "contract end", "urgency", "main systems"):
        assert word in sec["Lead qualifier fields"], word
    for word in ("partner", "certified", "24/7", "guarantees", "fully secure", "written consent"):
        assert word in sec["Do not say"], word


@test
def m1_readme_and_eval():
    assert "(msp-it-services.md)" in (BOOKS / "README.md").read_text(encoding="utf-8")
    ev = (ROOT / "evals" / "scenarios" / "EV-13-routing.md").read_text(encoding="utf-8")
    for word in ("wattlecreek.example.com.au", "kurrajongit.example.com.au", "- must: `msp-it-services`", "### client-brief-kurrajong.md"):
        assert word in ev, word
