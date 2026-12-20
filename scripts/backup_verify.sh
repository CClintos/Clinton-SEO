#!/bin/sh
# Deprecated: use scripts/backup_verify.py, which also handles folders and works on Windows without bash.
# Usage: backup_verify.sh FILE TAG   -> creates FILE.YYYYMMDD-TAG.bak and checks it is identical
set -e
f="$1"; tag="$2"; b="$f.$(date +%Y%m%d)-$tag.bak"
[ -e "$b" ] && { echo "backup exists: $b"; exit 1; }
cp -p "$f" "$b"
[ "$(sha256sum < "$f")" = "$(sha256sum < "$b")" ] && echo "OK $b" || { echo "MISMATCH"; exit 1; }
