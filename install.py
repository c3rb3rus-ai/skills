#!/usr/bin/env python3
"""Install this repo's Claude Code agents and hooks into ~/.claude.

Read this file before running it. What it does, and nothing else:

- Copies agents/*.md to <dest>/agents/ and hooks/*.py to <dest>/hooks/.
  It installs no skills (skills saved to a Claude account already sync).
- Default is a dry run: it prints what would change and writes nothing.
  --apply writes. --check exits 1 if anything differs (for drift checks).
- Before overwriting a file that differs, it copies the old one to
  <dest>/backups/agents-<UTC time>/.
- It never deletes files, never follows a symlinked target (it stops), uses
  no network, never calls sudo, and runs no other program.

Usage:
    python3 install.py                 # dry run against ~/.claude
    python3 install.py --apply         # install
    python3 install.py --check         # exit 1 if installed copies differ
    python3 install.py --dest DIR ...  # another target, e.g. for testing

Standard library only.
"""

import argparse
import difflib
import os
import shutil
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent
SOURCES = {"agents": "*.md", "hooks": "*.py"}


def plan(dest):
    """Return (rel_path, src, dst, state) for every file, state in new/changed/same."""
    items = []
    for folder, pattern in SOURCES.items():
        for src in sorted((REPO / folder).glob(pattern)):
            rel = Path(folder) / src.name
            dst = dest / rel
            if not dst.exists() and not dst.is_symlink():
                state = "new"
            elif not dst.is_symlink() and dst.read_bytes() == src.read_bytes():
                state = "same"
            else:
                state = "changed"
            items.append((rel, src, dst, state))
    return items


def refuse_symlinks(dest, items):
    """Stop if dest, a target folder or a target file is a symlink."""
    paths = [dest] + [dest / folder for folder in SOURCES] + [dst for _, _, dst, _ in items]
    bad = [str(p) for p in paths if p.is_symlink()]
    if bad:
        print("Refusing: these targets are symlinks, so writing could land elsewhere:", file=sys.stderr)
        for p in bad:
            print(f"  {p}", file=sys.stderr)
        sys.exit(3)


def show(items):
    for rel, src, dst, state in items:
        print(f"{state:8} {rel}")
        if state == "changed" and not dst.is_symlink():
            old = dst.read_text(errors="replace").splitlines(keepends=True)
            new = src.read_text().splitlines(keepends=True)
            sys.stdout.writelines(difflib.unified_diff(old, new, f"installed/{rel}", f"repo/{rel}"))


def apply(dest, items):
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    backup_root = dest / "backups" / f"agents-{stamp}"
    for rel, src, dst, state in items:
        if state == "same":
            continue
        dst.parent.mkdir(parents=True, exist_ok=True, mode=0o755)
        if state == "changed":
            backup = backup_root / rel
            backup.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            shutil.copy2(dst, backup)
        tmp = dst.with_name(dst.name + ".tmp-install")
        shutil.copyfile(src, tmp)
        os.chmod(tmp, 0o644)
        os.replace(tmp, dst)  # atomic on the same filesystem


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--dest", type=Path, default=Path.home() / ".claude",
                        help="target folder (default ~/.claude)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true", help="write the changes")
    mode.add_argument("--check", action="store_true", help="exit 1 if anything differs")
    args = parser.parse_args()

    dest = args.dest.expanduser().absolute()
    items = plan(dest)
    refuse_symlinks(dest, items)
    show(items)
    pending = [i for i in items if i[3] != "same"]

    if args.check:
        print("up to date" if not pending else f"{len(pending)} file(s) differ")
        sys.exit(1 if pending else 0)
    if not args.apply:
        print(f"dry run: {len(pending)} file(s) would change in {dest}. Re-run with --apply to install.")
        return
    apply(dest, pending)
    print(f"installed {len(pending)} file(s) into {dest}. Start a new Claude Code session to load them.")


if __name__ == "__main__":
    main()
