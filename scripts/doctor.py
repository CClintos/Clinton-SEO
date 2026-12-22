#!/usr/bin/env python3
"""Check this computer is ready to run the scripts. Read only, apart from a temporary file it deletes. No network calls.
Usage: doctor.py
Reports: Python version, console encoding, time zone data, optional tools (node, git), write access to the
current folder, how old the Google update log is, and which API keys and settings are set. Key names are printed as "set" or "not set".
Values are never printed, not even in part.
Exit 0 when the core scripts can run, 1 when they cannot (Python older than 3.10, or the current folder is
not writable), 2 on bad arguments. Missing keys and optional tools never fail the check."""
import argparse, datetime, json, os, shutil, sys

MIN_PYTHON = (3, 10)
LOG_DAYS = 14   # our own limit for calling the update log old
# Environment variables the scripts read, with the script that uses each one. Test hosts are left out.
KEYS = (
    ("BING_WEBMASTER_API_KEY", "bing_wmt.py"),
    ("CLARITY_API_TOKEN", "clarity_snapshot.py"),
    ("CRUX_API_KEY", "performance_check.py"),
    ("DATAFORSEO_LOGIN", "dfs_client.py"),
    ("DATAFORSEO_USERNAME", "dfs_client.py, instead of DATAFORSEO_LOGIN"),
    ("DATAFORSEO_PASSWORD", "dfs_client.py"),
    ("GA4_API_SECRET", "lead_to_ga4.py"),
    ("GA4_MEASUREMENT_ID", "lead_to_ga4.py"),
    ("GBP_ACCESS_TOKEN", "gbp_report.py --api"),
    ("GEMINI_API_KEY", "ai_prompt_runner.py"),
    ("GOOGLE_NL_API_KEY", "entity_gap.py"),
    ("INDEXNOW_KEY", "indexnow.py"),
    ("PSI_API_KEY", "performance_check.py"),
    ("SERPAPI_API_KEY", "serp_fetch.py"),
    ("SERPER_API_KEY", "serp_fetch.py"),
)
SETTINGS = (
    ("CLINTON_SEO_LEDGER", "usage ledger for metered APIs"),
    ("CLINTON_SEO_CACHE", "optional cache folder for osm_competitors.py"),
    ("CRAWL_BROWSER", "optional browser for crawl_audit.py --rendered"),
)
TOOLS = (("node", "Lighthouse CI, Unlighthouse"), ("git", "version control and the pre-commit lint"))


def python_ok(version=None):
    return tuple(version or sys.version_info)[:2] >= MIN_PYTHON


def writable(folder):
    """True when a file can be created in folder. The file is removed straight away."""
    # One attempt only: tempfile retries almost without end on Windows when permissions deny the folder.
    path = os.path.join(folder, f"doctor-{os.urandom(8).hex()}.tmp")
    try:
        os.close(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
        os.remove(path)
        return True
    except OSError:
        return False


def timezone_data():
    try:
        import zoneinfo
        zoneinfo.ZoneInfo("Australia/Sydney")
        return True
    except Exception:
        return False


def update_log(path=None, today=None):
    """One line on when the Google update log was last checked."""
    path = path or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "google-updates.json")
    try:
        with open(path, encoding="utf-8") as f:
            checked = datetime.date.fromisoformat(json.load(f)["last_verified"])
    except (OSError, ValueError, KeyError, TypeError):
        return "could not be read (data/google-updates.json)"
    age = ((today or datetime.date.today()) - checked).days
    return f"last checked {checked.day} {checked:%B %Y}" + (f", {age} days ago. Run updates_fetch.py to look for newer updates" if age > LOG_DAYS else "")


def is_set(name):
    return "set" if os.environ.get(name) else "not set"


def main(argv=None):
    argparse.ArgumentParser(description="Check this computer is ready to run the scripts.").parse_args(argv)
    encoding = getattr(sys.stdout, "encoding", None) or "unknown"
    py, write = python_ok(), writable(".")
    print("Core")
    print(f"  Python {sys.version_info[0]}.{sys.version_info[1]}: " + ("ok" if py else "too old, needs 3.10 or newer"))
    print("  Write access to the current folder: " + ("ok" if write else "no, run from a folder you can write to"))
    print(f"  Console encoding: {encoding}" + ("" if encoding.lower().replace("-", "").startswith("utf")
                                               else " (some characters may show as ?; setting PYTHONUTF8=1 helps)"))
    print("  Time zone data: " + ("found" if timezone_data() else "not found (not required; on Windows it comes from the tzdata package)"))
    print("  Google update log: " + update_log())
    print("\nOptional tools")
    for name, use in TOOLS:
        print(f"  {name}: {'found' if shutil.which(name) else 'not found'} ({use})")
    print("\nAPI keys (needed only for the script named; values are never shown)")
    for name, use in KEYS:
        print(f"  {name}: {is_set(name)} ({use})")
    print("\nSettings")
    for name, use in SETTINGS:
        print(f"  {name}: {is_set(name)} ({use})")
    ok = py and write
    print("\nRESULT: " + ("core scripts can run" if ok else "core scripts cannot run, fix the lines under Core"))
    return 0 if ok else 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
