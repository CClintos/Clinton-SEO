#!/usr/bin/env python3
"""Back up a file or folder before editing it, and prove the copy is identical (Windows, macOS, Linux).
Usage: backup_verify.py PATH TAG          -> PATH.YYYYMMDD-TAG.bak (file or folder), SHA-256 checked
       backup_verify.py --hash PATH       -> sha256sum-style lines for a file or every file in a folder
Refuses to overwrite an existing backup. Exit 0 OK, 1 mismatch or backup exists, 2 bad input.
Replaces backup_verify.sh, which needs bash and sha256sum (often missing on Windows)."""
import sys, hashlib, pathlib, shutil, datetime


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def files(root):
    root = pathlib.Path(root)
    if root.is_file():
        return {root.name: root}
    return {p.relative_to(root).as_posix(): p for p in sorted(root.rglob("*")) if p.is_file()}


def hashes(root):
    return {rel: sha256(p) for rel, p in files(root).items()}


def main(argv):
    if len(argv) == 2 and argv[0] == "--hash":
        p = pathlib.Path(argv[1])
        if not p.exists():
            print("error: not found:", p, file=sys.stderr); return 2
        for rel, h in hashes(p).items():
            print(f"{h}  {rel}")
        return 0
    if len(argv) != 2 or argv[0].startswith("-"):
        print(__doc__); return 2
    src, tag = pathlib.Path(argv[0]), argv[1]
    if not src.exists():
        print("error: not found:", src, file=sys.stderr); return 2
    dst = src.with_name(f"{src.name}.{datetime.date.today():%Y%m%d}-{tag}.bak")
    if dst.exists():
        print("backup exists:", dst); return 1
    if src.is_dir():
        shutil.copytree(src, dst)
    else:
        shutil.copy2(src, dst)
    a, b = hashes(src), hashes(dst) if src.is_dir() else {src.name: sha256(dst)}
    if a != b:
        diff = sorted(set(a.items()) ^ set(b.items()))
        print("MISMATCH", dst, "differs on:", ", ".join(sorted({k for k, _ in diff}))[:300]); return 1
    print(f"OK {dst} ({len(a)} file{'s' if len(a) != 1 else ''}, sha256 match)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
