"""Offline test harness for Clinton-SEO (standard library only).

- FixtureServer: serves a fixture folder on 127.0.0.1 with redirects, custom status codes,
  headers, {{BASE}} substitution and request capture (including POST bodies). No internet.
- run_script(): runs a script with the current interpreter in isolated mode (-I).
- test(): registers a test. xfail="WP-ID" marks a KNOWN DEFECT owned by a later work package:
  the test is expected to fail until that WP fixes it. If it starts passing, the run FAILS
  with "XPASS" so the owner removes the marker in the same commit.
- main(): runs the registered tests and exits non-zero on any failure or XPASS.
  --shard K/N runs every Nth test starting at the Kth, so N processes at once cover all of them exactly once.

Fixture routing file: <fixture>/_routes.json, for example
  {"/old": {"status": 301, "location": "/new"},
   "/missing": {"status": 200, "file": "soft404.html"},
   "/private/": {"status": 200, "file": "private.html", "headers": {"X-Robots-Tag": "noindex"}}}
Files ending .html .xml .txt .json .csv have "{{BASE}}" replaced with the server origin."""
import functools, http.server, json, os, pathlib, shutil, subprocess, sys, tempfile, threading, traceback

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
FIXTURES = ROOT / "tests" / "fixtures"
TEXT_EXT = {".html", ".xml", ".txt", ".json", ".csv"}
CTYPES = {".html": "text/html; charset=utf-8", ".xml": "application/xml", ".txt": "text/plain; charset=utf-8",
          ".json": "application/json", ".csv": "text/csv", ".js": "application/javascript", ".gz": "application/gzip"}


class SkipTest(Exception):
    pass


def skip(msg):
    raise SkipTest(msg)


class _Handler(http.server.BaseHTTPRequestHandler):
    server_version = "FixtureServer/1.0"

    def log_message(self, *a, **k):
        pass

    def _send(self, status, body=b"", ctype="text/html; charset=utf-8", headers=None):
        self.send_response(status)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        if body or status not in (204, 301, 302, 303, 307, 308):
            self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _file_body(self, rel):
        p = (self.server.root / rel.lstrip("/")).resolve()
        if self.server.root not in p.parents and p != self.server.root:
            return None, None
        if p.is_dir():
            p = p / "index.html"
        if not p.is_file():
            return None, None
        data = p.read_bytes()
        if p.suffix in TEXT_EXT:
            data = data.replace(b"{{BASE}}", self.server.base.encode())
        return data, CTYPES.get(p.suffix, "application/octet-stream")

    def _handle(self):
        path = self.path.split("?", 1)[0]
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else b""
        self.server.requests.append({"method": self.command, "path": self.path, "body": body.decode("utf-8", "replace"),
                                     "headers": dict(self.headers)})
        route = self.server.routes.get(path)
        if route and route.get("ua"):
            # user-agent rules: [{"contains": "OAI-SearchBot", ...route fields}], first match replaces the route
            ua = self.headers.get("User-Agent", "")
            for rule in route["ua"]:
                if rule["contains"].lower() in ua.lower():
                    route = rule
                    break
        if route:
            status = route.get("status", 200)
            headers = dict(route.get("headers", {}))
            if "location" in route:
                headers["Location"] = route["location"].replace("{{BASE}}", self.server.base)
                return self._send(status, b"", headers=headers)
            data, ctype = (self._file_body(route["file"]) if "file" in route else (route.get("body", "").encode(), "text/html; charset=utf-8"))
            return self._send(status, data or b"", ctype or "text/html; charset=utf-8", headers)
        if self.command == "POST":
            return self._send(200, b'{"ok":true}', "application/json")
        data, ctype = self._file_body(path)
        if data is None:
            return self._send(404, b"<html><body><h1>404</h1></body></html>")
        return self._send(200, data, ctype)

    do_GET = do_HEAD = do_POST = _handle


class FixtureServer:
    """with FixtureServer("site-static") as s: s.base, s.url("/x"), s.requests"""

    def __init__(self, fixture):
        self.root = (FIXTURES / fixture).resolve() if not os.path.isabs(str(fixture)) else pathlib.Path(fixture).resolve()
        routes_file = self.root / "_routes.json"
        self.routes = json.loads(routes_file.read_text(encoding="utf-8")) if routes_file.exists() else {}

    def __enter__(self):
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.httpd.root, self.httpd.routes, self.httpd.requests = self.root, self.routes, []
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        self.httpd.base = self.base
        self.requests = self.httpd.requests
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        return self

    def url(self, path="/"):
        return self.base + path

    def __exit__(self, *exc):
        self.httpd.shutdown()
        self.httpd.server_close()


_BASH = []


def bash_path():
    """A bash that actually runs, or None. On Windows, plain "bash" can be the WSL launcher with no
    Linux installed (as on GitHub's Windows runners), so prefer Git Bash and test with a real command."""
    if _BASH:
        return _BASH[0]
    cands = []
    if os.name == "nt":
        for base in (os.environ.get("ProgramFiles", r"C:\Program Files"), os.environ.get("ProgramFiles(x86)", "")):
            if base:
                cands.append(os.path.join(base, "Git", "bin", "bash.exe"))
    cands.append(shutil.which("bash"))
    found = None
    for c in cands:
        if not c or not os.path.exists(c):
            continue
        try:
            r = subprocess.run([c, "-c", "echo ok"], capture_output=True, text=True, timeout=20)
        except Exception:
            continue
        if r.returncode == 0 and r.stdout.strip() == "ok":
            found = c
            break
    _BASH.append(found)
    return found


def run_script(name, *args, rc=0, expect=(), expect_not=(), env=None, cwd=None, timeout=120):
    """Run scripts/<name> (or a .sh with bash). Asserts exit code and output substrings. Returns output."""
    path = SCRIPTS / name
    cmd = ([bash_path() or "bash", str(path)] if name.endswith(".sh") else [sys.executable, "-I", str(path)]) + [str(a) for a in args]
    e = dict(os.environ)
    e.update(env or {})
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, env=e, cwd=cwd)
    out = r.stdout + r.stderr
    if rc is not None:
        assert r.returncode == rc, f"{name}: exit {r.returncode}, expected {rc}\n{out[-2000:]}"
    for s in expect:
        assert s in out, f"{name}: expected {s!r} in output\n{out[-2000:]}"
    for s in expect_not:
        assert s not in out, f"{name}: did not expect {s!r} in output\n{out[-2000:]}"
    return out


def tempdir():
    d = pathlib.Path(tempfile.mkdtemp(prefix="cseo-test-"))
    _TEMPS.append(d)
    return d


def have(exe):
    return shutil.which(exe) is not None


_TESTS, _TEMPS = [], []


def test(fn=None, *, xfail=None, why=""):
    """Register a test. xfail='A3' marks a known defect owned by WP A3 (why = short description)."""
    def deco(f):
        _TESTS.append((f, xfail, why))
        return f
    return deco(fn) if fn else deco


def main():
    argv, shard = sys.argv[1:], (1, 1)
    if "--shard" in argv:
        i = argv.index("--shard")
        try:
            shard = tuple(int(x) for x in argv[i + 1].split("/"))
            assert len(shard) == 2 and 1 <= shard[0] <= shard[1]
        except (IndexError, ValueError, AssertionError):
            print("--shard needs K/N with 1 <= K <= N, for example 2/6", file=sys.stderr)
            sys.exit(2)
        del argv[i:i + 2]
    only = [a for a in argv if not a.startswith("-")]
    counts = dict(passed=0, failed=0, skipped=0, xfail=0, xpass=0)
    for f, xf, why in _TESTS[shard[0] - 1::shard[1]]:
        name = f.__name__
        if only and not any(o in name for o in only):
            continue
        try:
            f()
        except SkipTest as s:
            counts["skipped"] += 1
            print(f"skip   {name}: {s}")
            continue
        except Exception as e:
            if xf:
                counts["xfail"] += 1
                print(f"xfail  {name}  [known defect, owner {xf}: {why}]")
            else:
                counts["failed"] += 1
                print(f"FAIL   {name}\n{''.join(traceback.format_exception_only(type(e), e)).strip()}")
            continue
        if xf:
            counts["xpass"] += 1
            print(f"XPASS  {name}: defect owned by {xf} now passes. Remove xfail='{xf}' from this test in the same commit.")
        else:
            counts["passed"] += 1
            print(f"ok     {name}")
    for d in _TEMPS:
        shutil.rmtree(d, ignore_errors=True)
    print("\n" + ", ".join(f"{v} {k}" for k, v in counts.items()))
    bad = counts["failed"] + counts["xpass"]
    print("RESULT:", "FAILED" if bad else "PASSED")
    sys.exit(1 if bad else 0)
