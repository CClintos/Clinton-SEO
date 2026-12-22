"""Tests for WP M3: four owner one-pagers in templates/owner-one-pagers/. Standard library only."""
import json, re
import test_repo_lint as lint
from harness import FIXTURES, ROOT, test

OP = ROOT / "templates" / "owner-one-pagers"
M3_FILES = ["holiday-hours-and-contact-sync.md", "annual-service-and-pricing-check.md",
            "why-we-dont-fake-dates.md", "spot-seo-scams.md"]


def _text(name):
    return (OP / name).read_text(encoding="utf-8")


@test
def m3_files_exist_and_are_one_page():
    for name in M3_FILES:
        text = _text(name)
        assert text.startswith("# "), name
        assert len(text.split()) <= 420, (name, len(text.split()))
        assert len(text.splitlines()) <= 45, name
        steps = re.findall(r"(?m)^\d+\. ", text)
        assert 3 <= len(steps) <= 8, (name, len(steps))


@test
def m3_placeholders_match_fixture_and_render_clean():
    vals = json.loads((FIXTURES / "m3" / "fictional.json").read_text(encoding="utf-8"))
    for name in M3_FILES:
        text = _text(name)
        keys = set(re.findall(r"\{([a-z0-9_]+)\}", text))
        assert keys <= set(vals), (name, keys - set(vals))
        out = re.sub(r"\{([a-z0-9_]+)\}", lambda m: vals[m.group(1)], text)
        assert "{" not in out and "}" not in out, name


@test
def m3_no_en_or_em_dashes():
    for name in M3_FILES:
        text = _text(name)
        assert chr(0x2013) not in text and chr(0x2014) not in text, name


@test
def m3_no_links_names_or_contact_leaks():
    for name in M3_FILES:
        text = _text(name)
        assert "http" not in text and "@" not in text, name
        assert not re.search(r"(?i)adroit|clinton|greenworx|abl\b|c3 lane", text), name


@test
def m3_no_partner_status_or_guarantee_claims():
    for name in M3_FILES:
        text = _text(name)
        assert not re.search(r"(?i)we are (a |an )?(google|microsoft|aws) partner", text), name
        assert not re.search(r"(?i)microsoft partner|aws partner|certified", text), name
    scams = _text("spot-seo-scams.md")
    assert "No one can guarantee a number one spot" in scams
    for line in scams.splitlines():
        if re.search(r"(?i)guarantee", line):
            assert re.search(r"(?i)no one can guarantee|cannot|promises? a ranking", line), line


@test
def m3_fake_dates_never_called_a_penalty():
    text = _text("why-we-dont-fake-dates.md")
    assert "Low or Lowest" in text and "fake dates" in text
    assert not re.search(r"(?i)penal", text)
    assert "do not set rankings" in text.lower()


@test
def m3_domain_letters_check_registrar_and_do_not_pay():
    text = _text("spot-seo-scams.md")
    line = next(l for l in text.splitlines() if "Domain renewal" in l)
    assert "Do not pay" in line and "registrar" in line and "forward" in line.lower()
    assert "whois.auda.org.au" in line
    assert "1300 732 929" in text


@test
def m3_australian_spelling_and_plain_words():
    for name in M3_FILES:
        text = _text(name)
        assert not re.search(r"(?i)\b(optimiz|organiz|recogniz|color|favorite|license\b|center\b)", text), name


@test
def m3_annual_check_covers_required_topics():
    text = _text("annual-service-and-pricing-check.md").lower()
    for word in ("services", "prices", "staff", "licences", "insurance", "photos"):
        assert word in text, word


@test
def m3_holiday_sheet_covers_every_channel():
    text = _text("holiday-hours-and-contact-sync.md")
    for word in ("website", "Business Profile", "Bing", "Apple Business", "Facebook", "voicemail", "out-of-office",
                 "{approver}", "{urgent_contact}"):
        assert word in text, word
    assert "Apple Business Connect" not in text  # renamed April 2026 (references/17)


@test
def m3_scam_sheet_covers_every_scam():
    text = _text("spot-seo-scams.md").lower()
    for word in ("guarantee", "google partner", "llms.txt", "bought reviews", "domain renewal",
                 "{approver}", "{reply_contact}", "{urgent_contact}"):
        assert word in text, word


@test
def m3_passes_repo_domain_lint_and_sales_guarantee_rule():
    docs = [(n, _text(n)) for n in M3_FILES]
    assert not lint.check_domains(docs, lint.load_allowlist(ROOT))
    for name, text in docs:  # same pattern as the sales-template test, so these files can join that list
        assert not re.search(r"(?i)guarantee[ds]?\b.{0,40}\b(rank|ranking|page one|first page|#?1|top)", text), name
