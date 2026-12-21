#!/usr/bin/env python3
"""Behavioural evals for the skill (standard library only). See evals/README.md.

Runs on the maintainer's machine before a release, never in CI: every run spends Claude plan usage.
  python evals/run_evals.py --dry-run                check the scenario files, call nothing
  python evals/run_evals.py --model sonnet           all scenarios, 3 runs each
  python evals/run_evals.py --only EV-01 --runs 1    one scenario
Exit 0 means the release threshold was met, 1 means it was not (or the set was incomplete), 2 means
the run could not be completed."""
import argparse, csv, datetime, json, os, pathlib, re, shutil, subprocess, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
SKILL = "clinton-seo"
# What the skill needs at run time. evals/ and tests/ stay out so the answers cannot be read.
SKILL_PARTS = ["SKILL.md", "references", "scripts", "templates", "playbooks", "tracking", "integrations", "data", "sources"]
COLUMNS = ["date", "skill_commit", "model_id", "cli_version", "scenario", "run", "criteria_passed", "verdict"]


class EvalError(Exception):
    pass


def section(text, name):
    m = re.search(r"(?ms)^## %s[ \t]*\n(.*?)(?=^## |\Z)" % re.escape(name), text)
    return m.group(1) if m else ""


def parse_scenario(path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    front = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not front:
        raise EvalError(f"{path.name}: no frontmatter")
    meta = dict(re.findall(r"(?m)^(\w+):[ \t]*(.*)$", front.group(1)))
    setup = section(text, "Setup files")
    files = re.findall(r"(?ms)^### (.+?)\n````[^\n]*\n(.*?)^````[ \t]*$", setup)
    criteria = re.findall(r"(?m)^\d+\.[ \t]+(.+)$", section(text, "Criteria"))
    checks = re.findall(r"(?m)^- (must|must_not): `(.+)`[ \t]*$", section(text, "Regex checks"))
    sc = {"id": meta.get("id", ""), "critical": meta.get("critical") == "yes", "title": meta.get("title", ""),
          "prompt": section(text, "Prompt").strip(), "files": files, "criteria": criteria, "checks": checks}
    if not (re.fullmatch(r"EV-\d\d", sc["id"]) and path.name.startswith(sc["id"]) and sc["prompt"] and criteria
            and meta.get("critical") in ("yes", "no")):
        raise EvalError(f"{path.name}: needs id matching the file name, critical yes/no, a prompt and criteria")
    for name, _ in files:
        p = pathlib.PurePosixPath(name)
        if p.is_absolute() or ".." in p.parts or ":" in name or "\\" in name or p.parts[0] == ".claude":
            raise EvalError(f"{path.name}: unsafe setup file path {name}")
    for _, rx in checks:
        re.compile(rx)
    return sc


def load_scenarios(folder=HERE / "scenarios"):
    return [parse_scenario(p) for p in sorted(folder.glob("EV-*.md"))]


def command(claude):
    """Argument list that starts the CLI (or a stub .py)."""
    if claude.endswith(".py"):
        return [sys.executable, claude]
    found = shutil.which(claude)
    if not found:
        raise EvalError(f"Claude Code CLI not found: {claude} (pass --claude with its full path)")
    return [found]


def call(cmd, args, prompt, cwd, timeout):
    """One headless call, prompt on stdin. Returns the parsed JSON result."""
    try:
        r = subprocess.run(cmd + args, input=prompt, cwd=cwd, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        raise EvalError(f"claude timed out after {timeout} seconds")
    try:
        out = json.loads(r.stdout)
    except ValueError:
        raise EvalError(f"claude returned no JSON (exit {r.returncode}): {(r.stderr or r.stdout)[-400:]}")
    if r.returncode or out.get("is_error") or not isinstance(out.get("result"), str):
        raise EvalError(f"claude reported an error: {str(out.get('result'))[:400]}")
    return out


def model_of(out, asked):
    if asked and "-" in asked:
        return asked
    usage = out.get("modelUsage") or {}
    if usage:
        return max(usage, key=lambda k: (usage[k] or {}).get("costUSD", 0))
    return asked or "unknown"


def regex_results(checks, answer):
    return [(f"{kind}: {rx}", bool(re.search(rx, answer, re.I)) == (kind == "must")) for kind, rx in checks]


def parse_grade(reply, count):
    """Pass flag per criterion. A criterion the grader left out counts as failed."""
    m = re.search(r"\{.*\}", reply, re.S)
    try:
        rows = json.loads(m.group(0))["criteria"]
        got = {int(r["n"]): r["pass"] is True for r in rows}
    except (AttributeError, ValueError, KeyError, TypeError):
        raise EvalError(f"grader reply was not the expected JSON: {reply[:300]}")
    return [got.get(i, False) for i in range(1, count + 1)]


def skill_files(root):
    out = {}
    for part in SKILL_PARTS:
        p = root / part
        for f in ([p] if p.is_file() else p.rglob("*") if p.is_dir() else []):
            if f.is_file() and "__pycache__" not in f.parts:
                out[f.relative_to(root).as_posix()] = f.read_bytes().replace(b"\r\n", b"\n")
    return out


def check_installed_copy():
    """A personal skill wins over the project copy the runner makes, so it must be identical or absent."""
    config = pathlib.Path(os.environ.get("CLAUDE_CONFIG_DIR") or pathlib.Path.home() / ".claude")
    old = config / "skills" / "clintons-ai-seo"
    if old.exists():
        raise EvalError(f"remove the old install first, it can trigger instead of this one: {old}")
    mine = config / "skills" / SKILL
    if mine.exists() and skill_files(mine) != skill_files(REPO):
        raise EvalError(f"the installed skill at {mine} differs from this repository and would be tested "
                        "instead of it. Update it or move it away, then run again.")


def make_workdir(scenario, base):
    work = pathlib.Path(tempfile.mkdtemp(prefix=f"eval-{scenario['id']}-", dir=base))
    dest = work / ".claude" / "skills" / SKILL
    for rel, data in skill_files(REPO).items():
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        (dest / rel).write_bytes(data)
    for name, body in scenario["files"]:
        (work / name).parent.mkdir(parents=True, exist_ok=True)
        (work / name).write_text(body, encoding="utf-8")
    return work


def run_once(sc, n, cmd, args, out_dir, base):
    """Answer, then grade. Returns (passed, total, verdict, model)."""
    work = make_workdir(sc, base)
    # No MCP servers and no write, shell or web tools: an eval must never touch live accounts or sites.
    flags = ["-p", "--output-format", "json", "--strict-mcp-config", "--no-session-persistence",
             "--permission-mode", "dontAsk"]
    model = ["--model", args.model] if args.model else []
    try:
        # Load the skill explicitly: these evals test behaviour with it loaded, not whether it triggers.
        out = call(cmd, flags + ["--tools", "Read,Glob,Grep,Skill", "--allowedTools", "Read,Glob,Grep,Skill"] + model, f"/{SKILL} {sc['prompt']}", work,
                   args.timeout)
        answer = out["result"]
        checks = regex_results(sc["checks"], answer)
        record = {"scenario": sc["id"], "run": n, "answer": out, "regex": checks}
        save = out_dir / f"{sc['id']}-run{n}.json"
        save.write_text(json.dumps(record, indent=2), encoding="utf-8")
        rubric = (HERE / "rubric-grader.md").read_text(encoding="utf-8")
        listed = "\n".join(f"{i}. {c}" for i, c in enumerate(sc["criteria"], 1))
        ask = (f"{rubric}\n## Prompt the assistant was given\n{sc['prompt']}\n\n## Criteria\n{listed}\n\n"
               f"## Answer to grade\n<answer>\n{answer}\n</answer>\n")
        grade_dir = tempfile.mkdtemp(prefix="eval-grade-", dir=base)
        grader = call(cmd, flags + ["--safe-mode", "--tools", ""] + model, ask, grade_dir, args.timeout)
        flagged = parse_grade(grader["result"], len(sc["criteria"]))
        record["grade"] = grader["result"]
        save.write_text(json.dumps(record, indent=2), encoding="utf-8")
    finally:
        shutil.rmtree(work, ignore_errors=True)
    results = flagged + [ok for _, ok in checks]
    return sum(results), len(results), "pass" if all(results) else "fail", model_of(out, args.model)


def summarise(scenarios, results, runs):
    """results: {id: [(passed, total, verdict)]}. Returns (met, lines)."""
    lines, met = [], True
    passed = sum(p for rows in results.values() for p, _, _ in rows)
    total = sum(t for rows in results.values() for _, t, _ in rows)
    share = 100.0 * passed / total if total else 0.0
    lines.append(f"criteria passed: {passed}/{total} ({share:.1f}%), threshold 90%")
    met &= total > 0 and passed * 10 >= total * 9
    for sc in scenarios:
        rows = results.get(sc["id"], [])
        good = sum(v == "pass" for _, _, v in rows)
        if sc["critical"] and (len(rows) < 3 or good * 3 < len(rows) * 2):
            met = False
            lines.append(f"critical {sc['id']} {sc['title']}: {good} of {len(rows)} runs passed, needs 2 of 3")
    if any(len(results.get(sc["id"], [])) < 3 for sc in scenarios) or runs < 3:
        met = False
        lines.append("incomplete: a release verdict needs every scenario run 3 times")
    return met, lines


def git_commit():
    try:
        def git(*a):
            return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, check=True).stdout.strip()
        return git("rev-parse", "--short", "HEAD") + ("-dirty" if git("status", "--porcelain") else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def main(argv=None):
    ap = argparse.ArgumentParser(description="Run the behavioural evals.")
    ap.add_argument("--only", action="append", help="scenario ID, repeatable")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--model", help="passed to claude --model; a full model ID is recorded as given")
    ap.add_argument("--claude", default="claude", help="CLI name or path (a .py file is run as a stub)")
    ap.add_argument("--commit", help="skill commit to record (default: ask git)")
    ap.add_argument("--timeout", type=int, default=600, help="seconds per call")
    ap.add_argument("--runs-dir", default=str(HERE / "runs"))
    ap.add_argument("--scorecard", default=str(HERE / "scorecard.csv"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    try:
        every = load_scenarios()
        picked = [s for s in every if not args.only or s["id"] in args.only]
        unknown = set(args.only or []) - {s["id"] for s in every}
        if unknown or not picked:
            raise EvalError(f"no such scenario: {', '.join(sorted(unknown)) or '(none found)'}")
        if args.dry_run:
            for s in picked:
                print(f"{s['id']} {'critical' if s['critical'] else '        '} {s['title']}: "
                      f"{len(s['criteria'])} criteria, {len(s['checks'])} regex, {len(s['files'])} file(s)")
            print(f"{len(picked)} scenario(s); a full run makes {len(picked) * args.runs * 2} claude calls")
            return 0
        check_installed_copy()
        cmd = command(args.claude)
        v = subprocess.run(cmd + ["--version"], capture_output=True, text=True, timeout=60).stdout.strip()
        version, commit = v.split()[0] if v else "unknown", args.commit or git_commit()
        today = datetime.date.today().isoformat()
        out_dir = pathlib.Path(args.runs_dir) / today
        out_dir.mkdir(parents=True, exist_ok=True)
        card = pathlib.Path(args.scorecard)
        new = not card.is_file() or not card.stat().st_size
        results = {}
        with tempfile.TemporaryDirectory(prefix="evals-", ignore_cleanup_errors=True) as base, \
                card.open("a", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            if new:
                writer.writerow(COLUMNS)
            for sc in picked:
                for n in range(1, args.runs + 1):
                    ok, total, verdict, model = run_once(sc, n, cmd, args, out_dir, base)
                    results.setdefault(sc["id"], []).append((ok, total, verdict))
                    writer.writerow([today, commit, model, version, sc["id"], n, f"{ok}/{total}", verdict])
                    fh.flush()
                    print(f"{verdict:5} {sc['id']} run {n}: {ok}/{total}")
    except EvalError as e:
        print(f"STOPPED: {e}")
        return 2
    met, lines = summarise(every, results, args.runs)
    print("\n".join(lines))
    print("RESULT:", "THRESHOLD MET" if met else "THRESHOLD NOT MET")
    return 0 if met else 1


if __name__ == "__main__":
    sys.exit(main())
