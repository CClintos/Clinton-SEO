#!/usr/bin/env python3
"""Repo lint and release gate (standard library only).

Run: python -I tests/test_repo_lint.py                   lint this repository
     python -I tests/test_repo_lint.py --staged          also check staged content (pre-commit hook)
     python -I tests/test_repo_lint.py --no-git          walk the folder instead of asking git
     python -I tests/test_repo_lint.py --root DIR        lint another copy (implies --no-git)
     python -I tests/test_repo_lint.py --write-allowlist regenerate tests/domain-allowlist.txt
                                                         (read every new line before committing it)
Exit 0 means clean, 1 means at least one failure. Warnings do not fail."""
import datetime, importlib.util, os, pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent
DENYLIST = ".client-denylist"
ALLOWLIST = "tests/domain-allowlist.txt"
SKIP_DIRS = {".git", "__pycache__", "crawl_out", "node_modules"}

# Bare names (no http://) are only read as domains when they end in one of these.
TLDS = "com|net|org|au|nz|uk|io|ai|dev|app|co|info|biz|gov|edu|xyz|tech|online|sydney|melbourne"
URL_RE = re.compile(r"(?i)(?:https?:|(?<=[\s\"'(=]))//(?:[^\s/@'\"<>]*@)?([a-z0-9][a-z0-9.-]*)")
EMAIL_RE = re.compile(r"(?i)[a-z0-9._%+-]+@((?:[a-z0-9-]+\.)+[a-z]{2,})")
BARE_RE = re.compile(r"(?i)(?<![\w@/.-])((?:[a-z0-9][a-z0-9-]*\.)+(?:%s))(?![\w-]|\.\w|\()" % TLDS)
FICTIONAL_RE = re.compile(r"(^|\.)(example\.(com|net|org)(\.au)?|test|example|localhost|invalid)$")

SECRETS = [
    ("private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("AWS access key", r"\bAKIA[0-9A-Z]{16}\b"),
    ("Google API key", r"\bAIza[0-9A-Za-z_-]{35}"),
    ("Google OAuth token", r"\bya29\.[0-9A-Za-z_-]{20,}"),
    ("GitHub token", r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})"),
    ("Slack token", r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    ("API secret key", r"\bsk-(ant-|proj-)?[A-Za-z0-9_-]{24,}"),
    ("assigned secret", r"(?i)(api[_-]?key|client[_-]?secret|access[_-]?token|password|secret)[\"']?\s*[:=]\s*[\"'][A-Za-z0-9+/_=-]{16,}[\"']"),
]
HEADS = ["GBP categories", "Schema subtype", "Page set", "Buyer question patterns", "Lead qualifier fields",
         "Seasonality", "Directories, registers and associations", "Review platforms", "Google free surfaces",
         "Social platforms", "Compliance", "Do not say", "Review requests"]
PLATFORM_HEADS = ["Where settings live", "Backup and rollback", "Known traps", "JSON-LD and tracking",
                  "Read-only access", "Windows notes", "Sources"]


def read(path):
    """Text of a file, or None when it is binary or unreadable."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    return None if b"\0" in data else data.decode("utf-8", errors="replace")


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True).stdout


def git_list(root, *args):
    return [n for n in git(root, *args).decode("utf-8", "replace").split("\0") if n]


def walk(root):
    out = []
    for base, dirs, files in os.walk(root):
        rel = pathlib.Path(base).relative_to(root).as_posix()
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not (rel == "evals" and d == "runs")]
        out += [(pathlib.PurePosixPath(rel) / f).as_posix() for f in files if f != DENYLIST]
    return sorted(out)


def list_files(root, use_git):
    """(files to scan, files git tracks or None). Scan = tracked plus untracked files that are not ignored."""
    if use_git:
        try:
            scan = git_list(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
            tracked = git_list(root, "ls-files", "-z", "--cached")
            return sorted(f for f in set(scan) if (root / f).is_file()), tracked
        except (OSError, subprocess.CalledProcessError):
            print("warn   git not available here; walking the folder instead")
    return walk(root), None


# --- checks on file contents. Each takes [(relative path, text or None)] and returns failure strings.

def check_private_paths(names):
    fails = []
    for n in names:
        parts = n.lower().split("/")
        base = parts[-1]
        if {"clients", "exports"} & set(parts[:-1]):
            fails.append(f"private: {n}: files under clients/ or exports/ must never be tracked")
        if base == ".env" or base.startswith(".env.") or base.endswith(".env") or base == DENYLIST:
            fails.append(f"secrets: {n}: this file must never be tracked")
    return fails


def check_secrets(docs):
    pats = [(name, re.compile(p)) for name, p in SECRETS]
    return [f"secrets: {n}:{i}: looks like a {name}"
            for n, text in docs if text is not None
            for i, line in enumerate(text.splitlines(), 1)
            for name, p in pats if p.search(line)]


def load_denylist(root):
    path = root / DENYLIST
    if not path.is_file():
        return None
    out = []
    for i, line in enumerate(path.read_text(encoding="utf-8-sig", errors="replace").splitlines(), 1):
        term = line.strip()
        if term and not term.startswith("#"):
            out.append((i, re.compile(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(term), re.I)))
    return out


def check_denylist(docs, terms):
    """Failures name the denylist line, not the client, so logs can be shared."""
    fails = []
    for n, text in docs:
        for ln, pat in terms:
            if pat.search(n):
                fails.append(f"denylist: a file path matches {DENYLIST} line {ln}: {pat.sub('***', n)}")
            for i, line in enumerate((text or "").splitlines(), 1):
                if pat.search(line):
                    fails.append(f"denylist: {pat.sub('***', n)}:{i}: matches {DENYLIST} line {ln}")
    return fails


def domains_in(line):
    found = {m for rx in (URL_RE, EMAIL_RE, BARE_RE) for m in rx.findall(line)}
    out = set()
    for d in found:
        d = d.lower().strip(".-")
        # single labels are placeholders (http://host) and dotted numbers are IP addresses
        if "." in d and not re.fullmatch(r"[\d.]+", d) and not FICTIONAL_RE.search(d):
            out.add(d)
    return out


def load_allowlist(root):
    text = read(root / ALLOWLIST) if (root / ALLOWLIST).is_file() else ""
    return {l.strip().lower() for l in (text or "").splitlines() if l.strip() and not l.startswith("#")}


def allowed(domain, allow):
    parts = domain.split(".")
    return domain in allow or any("*." + ".".join(parts[i:]) in allow for i in range(1, len(parts)))


def scan_domains(docs):
    out = {}
    for n, text in docs:
        if n == ALLOWLIST or text is None:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            for d in domains_in(line):
                out.setdefault(d, f"{n}:{i}")
    return out


def check_domains(docs, allow):
    return [f"domain: {where}: {d} is not in {ALLOWLIST} (review it, then add it)"
            for d, where in sorted(scan_domains(docs).items()) if not allowed(d, allow)]


# --- structure checks

def check_content_rules(root):
    spec = importlib.util.spec_from_file_location("content_rules", HERE / "test_content_rules.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    path = root / "tests" / "content_rules.json"
    if not path.is_file():
        return ["rules: tests/content_rules.json is missing"]
    return mod.check(mod.load(path), root)


def check_skill(root):
    text = read(root / "SKILL.md")
    if text is None:
        return ["skill: SKILL.md is missing"]
    text = text.replace("\r\n", "\n")  # Windows checkouts
    fails = []
    front = re.match(r"---\r?\n(.*?)\r?\n---", text, re.S)
    fields = dict(re.findall(r"(?m)^([a-z-]+):[ \t]*(.*?)[ \t]*$", front.group(1))) if front else {}
    name, desc = fields.get("name", ""), fields.get("description", "")
    if not re.fullmatch(r"[a-z0-9-]{1,64}", name):
        fails.append("skill: frontmatter name must be lowercase letters, digits and hyphens, 64 characters or fewer")
    if not desc or len(desc) > 1024 or re.search(r"<[A-Za-z/]", desc):
        fails.append("skill: description must be 1 to 1024 characters with no XML tags")
    triggers = re.search(r"Use (?:for|when)\s+(.*?)\.(?:\s|$)", desc)
    if not triggers or len(triggers.group(1).split(",")) < 5 or "Not for" not in desc:
        fails.append("skill: description needs 5 or more trigger phrases and a 'Not for' clause")
    if len(text.splitlines()) > 120:
        fails.append("skill: SKILL.md is over 120 lines")
    for f in sorted((root / "references").glob("*.md")):
        lines = (read(f) or "").splitlines()
        if f.name == "README.md":
            continue
        if len(lines) > 400:
            fails.append(f"size: references/{f.name} is over 400 lines")
        elif len(lines) > 100 and not any(l.startswith("Contents:") for l in lines[:6]):
            fails.append(f"size: references/{f.name} is over 100 lines with no 'Contents:' line in the first 6")
    return fails


def check_paths(root):
    """Every file named in SKILL.md and references/README.md exists."""
    fails = []

    def need(src, rel):
        if not ((root / rel).exists() or ("*" in rel and list(root.glob(rel)))):
            fails.append(f"path: {src} names {rel}, which does not exist")

    dirs = "references|scripts|templates|tracking|integrations|playbooks|tests|data|sources|examples|licenses"
    for src in ("SKILL.md", "references/README.md"):
        text = read(root / src)
        if text is None:
            fails.append(f"path: {src} is missing")
            continue
        for m in re.findall(r"(?<![\w.-])((?:%s)/[\w./-]*[\w/])" % dirs, text):
            if re.fullmatch(r"references/\d+", m):
                need(src, m + "-*.md")
            elif "NAME" not in m:
                need(src, m)
    for line in (read(root / "SKILL.md") or "").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) != 5 or cells[0] == "Mode" or set(cells[0]) <= set("-: "):
            continue
        for num in re.findall(r"\b\d{2}\b", cells[1]):
            need("SKILL.md", f"references/{num}-*.md")
        for script in re.findall(r"\b[a-z]+(?:_[a-z]+)+\b|\bindexnow\b", cells[2]):
            need("SKILL.md", f"scripts/{script}.py")
        for out in re.findall(r"\b[\w-]+\.(?:md|csv)\b", cells[4]):
            need("SKILL.md", f"templates/{out}")
    for name in re.findall(r"(?m)^\|\s*([\w-]+\.md)\s*\|", read(root / "references/README.md") or ""):
        need("references/README.md", f"references/{name}")
    return fails


def check_evidence(root, today=None):
    text = read(root / "sources" / "evidence-register.md")
    if text is None:
        return ["evidence: sources/evidence-register.md is missing"]
    today = today or datetime.date.today()
    fails, rows = [], 0
    for i, line in enumerate(text.splitlines(), 1):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or cells[0] == "Topic" or set(cells[0]) <= set("-: "):
            continue
        rows += 1
        where = f"evidence: sources/evidence-register.md:{i}:"
        if len(cells) < 2 or not re.search(r"https?://", cells[1]):
            fails.append(f"{where} no source URL")
        dates = re.findall(r"\d{4}-\d{2}-\d{2}", cells[-1])
        try:
            newest = max(datetime.date.fromisoformat(d) for d in dates)
        except ValueError:
            fails.append(f"{where} no valid date in the last column")
            continue
        if not -1 <= (today - newest).days <= 365:
            fails.append(f"{where} last checked {newest} is not within the last 12 months")
    return fails or ([] if rows else ["evidence: the register has no rows"])


def check_playbooks(root):
    fails = []
    for folder, heads in (("industries", HEADS), ("platforms", PLATFORM_HEADS)):
        books = [f for f in sorted((root / "playbooks" / folder).glob("*.md")) if f.name != "README.md"]
        if not books:
            fails.append(f"playbook: no playbooks in playbooks/{folder}")
        for f in books:
            text = read(f) or ""
            parts = re.split(r"(?m)^## (.+?)[ \t\r]*$", text)
            sec = dict(zip(parts[1::2], parts[2::2]))
            missing = [h for h in heads if not sec.get(h, "").strip()]
            if not text.startswith("# "):
                missing.insert(0, "title")
            if missing:
                fails.append(f"playbook: playbooks/{folder}/{f.name}: missing or empty {', '.join(missing)}")
    return fails


def check_licences(root):
    notices = read(root / "THIRD_PARTY_NOTICES.md") or ""
    fails = [f"licence: licenses/{f.name} is not listed in THIRD_PARTY_NOTICES.md"
             for f in sorted((root / "licenses").glob("*")) if f.is_file() and f.name not in notices]
    for block in re.split(r"\n\s*\n", notices):
        if "NOASSERTION" in block and not re.search(r"(?i)licen[cs]e file|licenses/|\bLICEN[CS]E\b", block.replace("NOASSERTION", "")):
            fails.append(f"licence: NOASSERTION entry has no licence-file evidence: {block.strip()[:80]}")
    return fails


def lint(root, use_git=True, staged=False):
    """Run every check. Returns (failures, warnings)."""
    root = pathlib.Path(root).resolve()
    names, tracked = list_files(root, use_git)
    docs = [(n, read(root / n)) for n in names]
    groups = [docs]
    private = list(tracked if tracked is not None else names)
    if staged:
        staged_names = git_list(root, "diff", "--cached", "--name-only", "-z", "--diff-filter=ACMR")
        blobs = []
        for n in staged_names:
            data = git(root, "show", ":" + n)
            blobs.append((n, None if b"\0" in data else data.decode("utf-8", "replace")))
        groups.append(blobs)
        private += staged_names
    fails, warns = [], []
    terms = load_denylist(root)
    if terms is None:
        warns.append(f"{DENYLIST} not found: client-name check skipped (expected in CI, not on the MSP machine)")
    allow = load_allowlist(root)
    if not allow:
        fails.append(f"domain: {ALLOWLIST} is missing or empty")
    fails += check_private_paths(sorted(set(private)))
    for group in groups:
        fails += check_secrets(group)
        if terms:
            fails += check_denylist(group, terms)
        if allow:
            fails += check_domains(group, allow)
    for check in (check_content_rules, check_skill, check_paths, check_evidence, check_playbooks, check_licences):
        fails += check(root)
    return list(dict.fromkeys(fails)), warns


def write_allowlist(root, use_git):
    names, _ = list_files(root, use_git)
    found = scan_domains([(n, read(root / n)) for n in names])
    keep = {d for d in load_allowlist(root) if d.startswith("*.")}
    new = sorted({d for d in found if not allowed(d, keep)} | keep)
    old = load_allowlist(root)
    head = ("# Domains allowed in tracked text (vendor, tool, government, documentation and fictional ones).\n"
            "# The lint fails on any other domain. Add one only after checking it is not a client.\n"
            "# '*.name' allows subdomains. example.com(.au), .test, .example, .localhost and IPs need no entry.\n")
    (root / ALLOWLIST).write_bytes((head + "\n".join(new) + "\n").encode("utf-8"))
    print(f"wrote {ALLOWLIST}: {len(new)} entries from {len(names)} files")
    for d in sorted(set(new) - old) if old else []:
        print(f"new    {d}  ({found.get(d, '')})")


def main(argv):
    root, use_git = REPO, "--no-git" not in argv
    if "--root" in argv:
        root, use_git = pathlib.Path(argv[argv.index("--root") + 1]).resolve(), False
    if "--write-allowlist" in argv:
        write_allowlist(root, use_git)
        return 0
    staged = "--staged" in argv
    if staged:
        use_git = True
    fails, warns = lint(root, use_git, staged)
    for w in warns:
        print("warn  ", w)
    for f in fails:
        print("FAIL  ", f.encode(sys.stdout.encoding or "utf-8", "replace").decode(sys.stdout.encoding or "utf-8"))
    print("RESULT:", f"FAILED ({len(fails)})" if fails else "PASSED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
