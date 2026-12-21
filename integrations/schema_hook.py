#!/usr/bin/env python3
"""Opt-in Claude Code PostToolUse hook: validate JSON-LD after Edit or Write of .html, .htm or .jsonld files.
Reads the hook event JSON on stdin. CRITICAL findings: exit 2 with them on stderr (Claude sees them; the file
is already written, nothing is undone). Warnings only: exit 0 with additionalContext. Anything else: silent.
Install: see integrations/README.md. The hook pattern is adapted from claude-seo (AgriciDaniel, MIT)."""
import sys, os, json

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from _common import read_text_any
from schema_validate import validate

MAX_BYTES = 10 * 1024 * 1024


def main():
    try:
        event = json.loads(sys.stdin.buffer.read().decode("utf-8-sig", errors="replace") or "{}")
        path = (event.get("tool_input") or {}).get("file_path") or ""
        if not path.lower().endswith((".html", ".htm", ".jsonld")) or os.path.getsize(path) > MAX_BYTES:
            return 0
        text = read_text_any(path)
    except (OSError, ValueError, AttributeError):
        return 0
    if not path.lower().endswith(".jsonld") and "ld+json" not in text.lower():
        return 0
    found = validate([(path, text)])
    lines = [f"- [{level}] {msg}" for _, level, msg in found if level != "INFO"]
    if any(level == "CRITICAL" for _, level, _ in found):
        print(f"Schema check of {path} found critical errors:\n" + "\n".join(lines), file=sys.stderr)
        return 2
    if lines:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                                 "additionalContext": f"Schema check warnings for {path}:\n" + "\n".join(lines)}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
