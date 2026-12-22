"""R5: AI prompt baselines (region label, like-for-like diff, optional multi-part prompts). No live API calls."""
import json, re, sys

from harness import FixtureServer, FIXTURES, ROOT, SCRIPTS, run_script, tempdir, test

sys.path.insert(0, str(SCRIPTS))
from ai_prompt_runner import read_panel  # noqa: E402

R5 = FIXTURES / "r5"
OLD = R5 / "old-bundle.json"


def _bundle(folder, name, **changes):
    b = json.loads(OLD.read_text(encoding="utf-8"))
    b.update(changes)
    path = folder / name
    path.write_text(json.dumps(b), encoding="utf-8")
    return path


def _run(*extra):
    out = tempdir()
    with FixtureServer("r5/mock") as s:
        env = {"CLINTON_SEO_LEDGER": str(out / "ledger.json"), "GEMINI_API_KEY": "test", "GEMINI_BASE": s.base}
        log = run_script("ai_prompt_runner.py", "--config", R5 / "client.json", "--client", "ABC", "--panel", R5 / "panel.md",
                         "--out-dir", out / "o", "--delay", "0", *extra, env=env)
        sent = [r["body"] for r in s.requests]
    path = next((out / "o").glob("*.json"))
    return log, sent, json.loads(path.read_text(encoding="utf-8"))


@test
def r5_run_saves_region_but_does_not_send_it():
    log, sent, b = _run("--region", "  Sydney   NSW ")
    assert b["region"] == "Sydney NSW", b
    assert len(sent) == 2 and "Sydney" not in "".join(sent), sent
    assert "mentioned in 2 of 2" in log and "placeholder" not in log, log
    assert "region" not in _run()[2]


@test
def r5_multi_part_only_on_request():
    log, sent, b = _run("--multi-part")
    assert len(sent) == 4 and len(b["rows"]) == 4 and "skipped 1 prompt" in log, log
    assert b["rows"][2]["prompt"].startswith("Who does blocked drains in Ryde, can they"), b["rows"]
    assert "mentioned in 2 of 2" in log and "multi-part, not in that count: 2 of 2" in log, log
    assert b["multi_part"] == [r["prompt"] for r in b["rows"][2:]], b
    assert [r["source"] for r in b["rows"]] == ["C16 runner"] * 2 + ["C16 runner (multi-part)"] * 2, b["rows"]


@test
def r5_diff_keeps_multi_part_out_of_the_totals():
    d = tempdir()
    base = json.loads(OLD.read_text(encoding="utf-8"))["rows"]
    more = {"prompt": "A multi-part one", "mentioned": "yes", "competitors_named": "Other Pipes", "cited_domain_class": "x.example=other"}
    new = _bundle(d, "new.json", rows=base + [more], multi_part=[more["prompt"]])
    run_script("ai_prompt_runner.py", "--diff", OLD, new,
               expect=["mentioned: 0 of 1 (2026-11-01) -> 0 of 1", "multi-part, not in the totals: 0 of 0 -> 1 of 1"],
               expect_not=["not like for like", "new competitor", "new cited domain"])


@test
def r5_diff_reads_a_bom_file_and_keeps_version_warning_when_forced():
    d = tempdir()
    new = _bundle(d, "new.json", region="Sydney NSW", items=[{"model": "gemini-3.5-flash-lite-002"}])
    new.write_text(new.read_text(encoding="utf-8"), encoding="utf-8-sig")
    mel = _bundle(d, "mel.json", region="Melbourne VIC")
    run_script("ai_prompt_runner.py", "--diff", new, mel, "--force", expect=["different regions", "different model versions"])
    wrong = d / "list.json"
    wrong.write_text("[]", encoding="utf-8")
    run_script("ai_prompt_runner.py", "--diff", wrong, mel, rc=2, expect=["is not a saved bundle"], expect_not=["Traceback"])


@test
def r5_template_baseline_is_unchanged_by_the_optional_block():
    text = (ROOT / "templates" / "ai-prompt-panel.md").read_text(encoding="utf-8")
    assert "## Optional: multi-part questions (5)" in text
    filled = tempdir() / "panel.md"
    filled.write_text(re.sub(r"\[[^\]]+\]", "thing", text), encoding="utf-8")
    base, both = read_panel(filled)[0], read_panel(filled, multi_part=True)[0]
    cut = filled.parent / "cut.md"
    cut.write_text(filled.read_text(encoding="utf-8").split("## Optional")[0], encoding="utf-8")
    assert base == read_panel(cut)[0] and len(both) == len(base) + 5, (base, both)


@test
def r5_diff_old_with_labelled_warns_only():
    d = tempdir()
    new = _bundle(d, "new.json", region="Sydney NSW")
    run_script("ai_prompt_runner.py", "--diff", OLD, new,
               expect=["warning: only the new bundle records a region", "region: not recorded -> Sydney NSW", "mentioned: 0 of 1"])
    run_script("ai_prompt_runner.py", "--diff", new, OLD, expect=["only the old bundle records a region"])
    run_script("ai_prompt_runner.py", "--diff", OLD, OLD, expect_not=["warning", "region:"])


@test
def r5_diff_refuses_other_region_or_model_without_force():
    d = tempdir()
    syd = _bundle(d, "syd.json", region="Sydney NSW")
    same = _bundle(d, "same.json", region="sydney nsw")
    mel = _bundle(d, "mel.json", region="Melbourne VIC")
    other = _bundle(d, "other.json", model="gemini-other", region="Sydney NSW")
    run_script("ai_prompt_runner.py", "--diff", syd, same, expect_not=["warning"])
    run_script("ai_prompt_runner.py", "--diff", syd, mel, rc=2, expect=["different regions", "--force"], expect_not=["mentioned:"])
    run_script("ai_prompt_runner.py", "--diff", syd, other, rc=2, expect=["different models"], expect_not=["mentioned:"])
    run_script("ai_prompt_runner.py", "--diff", syd, mel, "--force", expect=["warning: different regions", "mentioned:"])
    run_script("ai_prompt_runner.py", "--diff", OLD, other, rc=2, expect=["different models"])


@test
def r5_diff_warns_when_reported_version_changes():
    d = tempdir()
    new = _bundle(d, "new.json", items=[{"prompt": "Best plumber near Ryde", "model": "gemini-3.5-flash-lite-002"}])
    run_script("ai_prompt_runner.py", "--diff", OLD, new, expect=["different model versions"])
