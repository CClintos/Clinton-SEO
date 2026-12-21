"""Stands in for the claude CLI so run_evals.py can be tested without spending plan usage."""
import json, os, pathlib, re, sys

if "--version" in sys.argv:
    print("9.9.9 (stub)")
    sys.exit(0)
prompt = sys.stdin.read()
if "# Rubric grader" in prompt:
    listed = prompt.split("## Criteria\n", 1)[1].split("## Answer to grade", 1)[0]
    ok = os.environ.get("STUB_GRADE", "pass") == "pass"
    rows = [{"n": int(n), "pass": ok, "reason": "stub"} for n in re.findall(r"(?m)^(\d+)\. ", listed)]
    reply = json.dumps({"criteria": rows})
else:
    here = pathlib.Path(".claude/skills/clinton-seo")
    leaked = (here / "evals").exists() or (here / "tests").exists()
    reply = "stub answer: no skill" if leaked or not (here / "SKILL.md").is_file() else "stub answer: FAQ rich results are no longer shown"
print(json.dumps({"is_error": os.environ.get("STUB_ERROR") == "1", "result": reply, "modelUsage": {"stub-model-1": {"costUSD": 0}}}))
