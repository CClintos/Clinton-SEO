"""N1 to N7 (v3.5): agent-ready forms, Google-Extended and Google-Agent checks, test shards, and the new guidance."""
import json, subprocess, sys
from harness import FixtureServer, ROOT, run_script, tempdir, test

HEAD = '<html><head><meta name="viewport" content="width=device-width"><title>Quote</title></head><body><a href="tel:0200000000">Call us</a>'


def _form(inner, extra=""):
    f = tempdir() / "form.html"
    f.write_text(f'{HEAD}<form action="/send" method="post">{inner}<button>Send</button></form>{extra}</body></html>', encoding="utf-8")
    return run_script("conversion_check.py", f)


@test
def n2_every_way_to_name_a_field_passes():
    out = _form('<label for="a">Name</label><input id="a" name="name">'
                '<label>Email <input type="email" name="email"></label>'
                '<span id="p">Phone</span><input type="tel" name="phone" aria-labelledby="p">'
                "<textarea name='message' aria-label='Your message'></textarea>"
                '<label for=s>Service</label><select id=s name=service><option>Repairs</option></select>')
    assert "agent:" not in out, out


@test
def n2_unnamed_and_placeholder_fields_are_listed():
    out = _form('<input name="name"><input type="email" name="email" placeholder="Email"><label for="m"></label><textarea id="m" name="message"></textarea>')
    assert "no label on name, message" in out, out
    assert "only placeholder text names email" in out, out


@test
def n2_select_options_are_not_a_label():
    out = _form('<input type="email" name="email" aria-label="Email"><label><select name="service"><option>Repairs</option></select></label>')
    assert "no label on service" in out, out


@test
def n2_broken_aria_labelledby_is_not_a_name():
    out = _form('<input type="email" name="email" aria-labelledby="missing">')
    assert "no label on email" in out, out


@test
def n2_hidden_fields_honeypots_and_search_are_skipped():
    out = _form('<label for="e">Email</label><input id="e" type="email" name="email"><input type="hidden" name="token">'
                '<input type="checkbox" name="botcheck"><input name="website2" tabindex="-1"><!-- <input name="old"> -->',
                '<form role="search"><input name="s"></form>')
    assert "agent:" not in out, out
    assert "no captcha or honeypot" not in out, out


@test
def n2_clickable_div_needs_a_role():
    field = '<input type="email" name="email" aria-label="Email">'
    assert "1 clickable div or span" in _form(field + '<div onclick="go()">Send</div>')
    assert "clickable div" not in _form(field + '<div role="button" tabindex="0" onclick="go()">Send</div>')


@test
def n1_google_extended_block_warns_but_does_not_fail():
    r = tempdir() / "robots.txt"
    r.write_text("User-agent: Google-Extended\nDisallow: /\n\nUser-agent: GPTBot\nDisallow: /\n", encoding="utf-8")
    out = run_script("ai_crawler_check.py", "https://example.com.au", "--robots-file", r, "--no-fetch", rc=0, expect=["0 FAIL, 1 WARN", "Gemini app"])
    lines = {b: next(l for l in out.splitlines() if f" {b} " in l) for b in ("Google-Extended", "GPTBot")}
    assert lines["Google-Extended"].strip().startswith("WARN") and lines["GPTBot"].strip().startswith("note"), lines


@test
def n1_blocked_google_agent_warns_and_blocked_search_bot_fails():
    def site(bot):
        d = tempdir()
        page = "<html><head><title>Home</title></head><body>" + "word " * 50 + "</body></html>"
        (d / "index.html").write_text(page, encoding="utf-8")
        (d / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
        (d / "_routes.json").write_text(json.dumps({"/": {"status": 200, "file": "index.html", "ua": [
            {"contains": bot, "status": 403, "body": "no"}]}}), encoding="utf-8")
        return d
    with FixtureServer(site("Google-Agent")) as s:
        out = run_script("ai_crawler_check.py", s.base, rc=0, expect=["WARN  Google-Agent", "0 FAIL, 1 WARN"])
        assert any("Google-Agent" in r["headers"].get("User-Agent", "") for r in s.requests), out
    with FixtureServer(site("OAI-SearchBot")) as s:
        run_script("ai_crawler_check.py", s.base, rc=1, expect=["FAIL  OAI-SearchBot"])


@test
def n0_shards_cover_every_test_once():
    d = tempdir()
    (d / "t.py").write_text(f"import sys; sys.path.insert(0, {str(ROOT / 'tests')!r})\nimport harness\n"
                            "for i in range(7):\n    def f(): pass\n    f.__name__ = f't{i}'; harness.test(f)\nharness.main()\n", encoding="utf-8")

    def run(*a):
        return subprocess.run([sys.executable, "-I", str(d / "t.py"), *a], capture_output=True, text=True, timeout=60)
    seen = [l.split()[1] for k in (1, 2, 3) for l in run("--shard", f"{k}/3").stdout.splitlines() if l.startswith("ok")]
    assert sorted(seen) == [f"t{i}" for i in range(7)], seen
    for bad in ("0/3", "4/3", "x", "1/2/3"):
        assert run("--shard", bad).returncode == 2, bad
    assert run("--shard").returncode == 2


@test
def n3_to_n7_guidance_is_present():
    def ref(n):
        return next((ROOT / "references").glob(n + "-*.md")).read_text(encoding="utf-8")
    ai, law, local = ref("12"), ref("23"), ref("17")
    assert "Never sell this as a ranking" in ai and "(unverified)" in ai.split("## Claim the business in ChatGPT", 1)[1].split("\n## ", 1)[0]
    assert "that put the client first: do not write them" in ai
    assert "1 July 2027" in law and "not yet in force" in law and "standard form contracts" in law
    assert "select regions" in local and "time-bound promotions" in local
    mcp = (ROOT / "integrations" / "README.md").read_text(encoding="utf-8")
    assert "searchconsole.googleapis.com/mcp" in mcp and "not announced" in mcp
