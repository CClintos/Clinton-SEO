"""R3: doctor.py and README.md. Run: python -I tests/test_scripts.py r3_"""
import contextlib, io, os, pathlib, re, socket, sys
from harness import ROOT, SCRIPTS, run_script, tempdir, test

sys.path.insert(0, str(SCRIPTS))
import doctor  # noqa: E402

NAMES = [n for n, _ in doctor.KEYS] + [n for n, _ in doctor.SETTINGS]


def _fake(i):
    return "zq" + "Xv7" * 2 + f"-{i:02d}-" + "Jk9w" * 3


@test
def r3_doctor_never_prints_any_part_of_a_value():
    values = {n: _fake(i) for i, n in enumerate(NAMES)}
    out = run_script("doctor.py", env=values, cwd=tempdir(), expect=["core scripts can run"])
    for name, value in values.items():
        assert re.search(rf"(?m)^  {name}: set \(", out), f"{name} not reported as set"
        leaked = [value[i:i + 4] for i in range(len(value) - 3) if value[i:i + 4] in out]
        assert not leaked, f"part of the {name} value was printed"


@test
def r3_doctor_reports_unset_and_passes_without_keys():
    folder = tempdir()
    out = run_script("doctor.py", env={n: "" for n in NAMES}, cwd=folder, expect=["Python ", "Console encoding:", "Time zone data:", "git:", "node:"])
    for name in NAMES:
        assert re.search(rf"(?m)^  {name}: not set \(", out), f"{name} not reported as not set"
    assert not list(folder.iterdir()), "the write check must leave nothing behind"
    run_script("doctor.py", "--nope", rc=2)


@test
def r3_doctor_lists_every_key_the_scripts_read():
    found = set()
    for path in SCRIPTS.glob("*.py"):
        if path.name != "doctor.py":
            found |= set(re.findall(r"[\"']([A-Z][A-Z0-9_]*_(?:KEY|TOKEN|SECRET|PASSWORD|LOGIN|USERNAME|LEDGER))[\"']",
                                    path.read_text(encoding="utf-8")))
    missing = sorted(found - set(NAMES))
    assert not missing, f"doctor.py does not report: {missing}"


@test
def r3_doctor_fails_when_core_cannot_run():
    assert doctor.python_ok((3, 10, 0)) and doctor.python_ok((3, 14, 0)) and not doctor.python_ok((3, 9, 18))
    assert doctor.writable(tempdir()) and not doctor.writable(tempdir() / "missing")
    for attr, broken in (("python_ok", lambda *a: False), ("writable", lambda *a: False)):
        real = getattr(doctor, attr)
        setattr(doctor, attr, broken)
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                assert doctor.main([]) == 1
            assert "cannot run" in out.getvalue()
        finally:
            setattr(doctor, attr, real)


@test
def r3_doctor_write_check_gives_up_when_denied():
    # A permissions refusal on Windows made the first version retry about two billion times.
    calls, real = [], os.open
    def denied(*a, **k):
        calls.append(a)
        assert len(calls) < 5, "the write check keeps retrying"
        raise PermissionError("denied")
    folder = tempdir()
    os.open = denied
    try:
        assert doctor.writable(folder) is False
    finally:
        os.open = real
    assert len(calls) == 1


@test
def r3_doctor_makes_no_network_calls():
    def blocked(*a, **k):
        raise AssertionError("network call")
    real = socket.socket, socket.getaddrinfo, socket.create_connection
    socket.socket, socket.getaddrinfo, socket.create_connection = blocked, blocked, blocked
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            doctor.main([])
    finally:
        socket.socket, socket.getaddrinfo, socket.create_connection = real
    src = (SCRIPTS / "doctor.py").read_text(encoding="utf-8")
    assert not re.search(r"(?m)^\s*(import|from)\s.*\b(urllib|http|socket|subprocess)\b", src)


def _readme():
    return (ROOT / "README.md").read_text(encoding="utf-8")


@test
def r3_readme_links_resolve():
    links = re.findall(r"\]\(([^)\s]+)\)", _readme())
    local = [l.split("#")[0] for l in links if not l.startswith(("http://", "https://", "#"))]
    assert local, "no local links found"
    for rel in local:
        # The lead moves the old plan into docs/archive/ and renames ROADMAP-NEXT.md in one step (R2).
        pending = rel == "docs/archive/roadmap-2026.md" and (ROOT / "ROADMAP-NEXT.md").exists()
        assert (ROOT / rel).exists() or pending, f"README link does not resolve: {rel}"
    for rel in re.findall(r"`((?:scripts|tests|templates|references)/[\w./-]+\.\w+)`", _readme()):
        assert (ROOT / rel).exists(), f"README names a missing file: {rel}"


@test
def r3_readme_required_content():
    text = _readme()
    assert "https://github.com/CClintos/Clinton-SEO/actions/workflows/tests.yml/badge.svg" in text
    for need in ("Quick start: MSP", "Quick start: business owner", "Quick start: contributor", "| Job | Free (default) | Paid, optional |",
                 "tests/test_scripts.py", "tests/cases_*.py", "scripts/doctor.py", "docs/archive/roadmap-2026.md"):
        assert need in text, f"README lacks {need!r}"
    assert text.index("## Renamed in v2.2") > text.index("## Roadmap"), "the rename note belongs at the bottom"
    assert "licensed under" not in text.lower() and "## Licen" not in text, "no licence has been chosen"


@test
def r3_readme_table_matches_references():
    refs = "".join((ROOT / "references" / f).read_text(encoding="utf-8") for f in ("02-free-tool-stack.md", "31-paid-tools-and-trials.md"))
    rows = [l for l in _readme().splitlines() if l.startswith("| ") and not l.startswith("| Job ")]
    assert len(rows) >= 6
    for row in rows:
        paid = row.split("|")[3].strip()
        name = re.split(r",| \(", paid)[0]
        for word in ("licence", "call tracking", "pay as you go", "Local Rank Tracker", "Core"):
            name = name.replace(word, "").strip()
        assert name in refs, f"paid tool not in references: {name}"
    # Each figure as the README writes it, and as the reference writes it.
    figures = (("USD 129", "USD 129"), ("AUD 25 to 45", "AUD 25-45"), ("GBP 199", "GBP 199"), ("USD 14 a month on annual", "14/mo annual"),
               ("USD 0.05 a credit", "0.05 per credit"), ("USD 50 minimum", "USD 50 minimum"), ("USD 100, unverified", "USD 100 minimum (unverified)"),
               ("USD 84 a year", "USD 84/yr"), ("EUR 29", "EUR 29"), ("250 searches a month", "250 searches a month"),
               ("500 URLs", "500 URLs"), ("1,000 rows", "1,000 rows"), ("credits (100)", "100 credits"),
               ("1K backlinks", "1K backlinks"), ("over about 40%", "over about 40%"))
    table = "\n".join(rows)
    for shown, source in figures:
        assert shown in table, f"README table no longer says {shown!r}"
        assert source in refs, f"reference no longer says {source!r}: update the README table"
