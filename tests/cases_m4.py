"""M4: NDIS and ACCC wording."""
import re
from harness import ROOT, test

PLAYBOOK = ROOT / "playbooks" / "industries" / "ndis-providers.md"
REF = ROOT / "references" / "23-au-compliance.md"


def _section(path, heading):
    text = path.read_text(encoding="utf-8")
    return text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]


@test
def m4_do_not_say_has_each_claim_with_safe_wording():
    lines = _section(PLAYBOOK, "Do not say").splitlines()
    for phrase in ("NDIS approved", "NDIS endorsed", "covered by the NDIS", "use up your funding", "all inclusive",
                   "Guaranteed funding", "Registered provider", "NDIS funded"):
        hits = [ln for ln in lines if ln.startswith("- ") and phrase in ln]
        assert hits and all("Never" in ln and "Instead:" in ln for ln in hits), phrase


@test
def m4_funding_depends_on_plan_and_not_legal_advice():
    s = _section(PLAYBOOK, "Do not say")
    assert "depends on the person's plan and circumstances" in s and "not legal advice" in s


@test
def m4_reference_records_releases():
    s = _section(REF, "NDIS")
    for want in ("13 Nov 2024", "21 May 2025", "19 June 2026", "4 Dec 2026", "$39,600", "$19,800", "$800,000",
                 "not an admission", "several breaches", "allegedly misleading", "not a full list"):
        assert want in s, want
    assert "not legal advice" in REF.read_text(encoding="utf-8").split("\n## ", 1)[0]


@test
def m4_no_company_names():
    for path in (PLAYBOOK, REF):
        hit = re.search(r"ausnew|weflex|bedshed|thermomix|mable|aidacare", path.read_text(encoding="utf-8"), re.I)
        assert not hit, f"{path.name}: {hit.group(0)}"
