"""Tests for work package R1: SECURITY.md, CONTRIBUTING.md and pyproject.toml.
Standard library only. tomllib needs Python 3.11, so the pyproject checks read plain text on every
version (the same path CI runs on 3.10) and also parse the file where tomllib exists."""
import re, sys, pathlib
from harness import ROOT, test

SEC = ROOT / "SECURITY.md"
CON = ROOT / "CONTRIBUTING.md"
PYP = ROOT / "pyproject.toml"
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def _text(p):
    return p.read_text(encoding="utf-8")


def _toml():
    """Parsed pyproject.toml, or None when tomllib is not available (Python 3.10)."""
    if sys.version_info < (3, 11):
        return None
    import tomllib
    return tomllib.loads(_text(PYP))


@test
def r1_files_exist():
    for p in (SEC, CON, PYP):
        assert p.is_file(), f"missing {p.name}"


@test
def r1_security_uses_private_reporting():
    t = _text(SEC)
    assert "Report a vulnerability" in t and "Security and quality" in t
    assert "do not open a public issue for a security problem" in t
    assert "private contact and say nothing about the problem" in t, "needs a fallback when reporting is switched off"


@test
def r1_no_email_address():
    for p in (SEC, CON, PYP):
        assert not EMAIL.search(_text(p)), f"email address found in {p.name}"


@test
def r1_security_bans_client_data():
    t = _text(SEC)
    assert "reports must never contain" in t
    banned = t.split("reports must never contain", 1)[1].split("\n## ", 1)[0].lower()
    for word in ("client names", "api keys", "tokens", "passwords"):
        assert word in banned, f"the never-send list should include {word!r}"


@test
def r1_contributing_licence_gate():
    t = _text(CON)
    licensed = [p.name for p in ROOT.iterdir() if p.is_file() and p.name.upper().startswith(("LICENSE", "LICENCE", "COPYING"))]
    assert not licensed, f"{licensed} exists: remove the licence gate from CONTRIBUTING.md and update these tests"
    assert "does not yet have a licence" in t
    assert "Contributions wait until a licence is chosen" in t


@test
def r1_contributing_under_60_lines():
    n = len(_text(CON).splitlines())
    assert n < 60, f"CONTRIBUTING.md has {n} lines; limit is under 60"


@test
def r1_contributing_test_commands():
    lines = [x.strip() for x in _text(CON).splitlines()]
    for name in ("test_scripts.py", "test_content_rules.py", "test_repo_lint.py"):
        assert f"python -I tests/{name}" in lines, f"CONTRIBUTING must list the command for {name}"
        assert (ROOT / "tests" / name).is_file(), f"listed test file is missing: {name}"


@test
def r1_contributing_rules():
    t = _text(CON).lower()
    assert "no client data" in t and "example.com.au" in t
    assert "trade press alone is never confirmed" in t
    for label in ("confirmed", "evidence informed", "experimental"):
        assert label in t, f"missing evidence label {label!r}"
    assert "**credit.**" in t and "third_party_notices.md" in t


@test
def r1_pyproject_metadata():
    text = _text(PYP)
    assert re.search(r'(?m)^requires-python\s*=\s*">=3\.10"\s*$', text), "requires-python must be >=3.10"
    assert re.search(r'(?m)^name\s*=\s*"clinton-seo"\s*$', text)
    released = re.search(r"(?m)^## v(\d+\.\d+\.\d+)", _text(ROOT / "CHANGELOG.md"))
    assert released, "no release heading in CHANGELOG.md"
    assert re.search(rf'(?m)^version\s*=\s*"{re.escape(released[1])}"\s*$', text), \
        f"pyproject version must match the newest CHANGELOG release, {released[1]}"
    data = _toml()
    if data is not None:
        assert data["project"]["requires-python"] == ">=3.10"
        assert data["project"]["version"] == released[1]


@test
def r1_pyproject_no_dependencies_or_licence():
    text = "\n".join(x for x in _text(PYP).splitlines() if not x.lstrip().startswith("#"))
    for banned in ("dependencies", "license", "licence", "build-system"):
        assert banned not in text.lower(), f"pyproject.toml must not have {banned!r} (metadata only, licence not chosen)"
    data = _toml()
    if data is not None:
        assert set(data) == {"project"}, "metadata only: no other tables"


@test
def r1_no_em_dashes_or_partner_claims():
    for p in (SEC, CON, PYP):
        t = _text(p)
        assert "\u2014" not in t and "\u2013" not in t, f"dash character in {p.name}"
        assert "partner" not in t.lower(), f"partner wording in {p.name}"
