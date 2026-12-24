"""Local pre-push guard for a public repository.

Install it as the pre-push hook of every clone that can push to a public repo
(see README "Pre-push guard"). Before git sends anything, it refuses the push
when the commits being pushed:
  1. come from another repository's history: any root commit that is not
     already a root of the remote's main branch (stops a private repo, or a
     branch built on one, from being pushed here by mistake), or
  2. carry an unapproved author/committer identity, or a denied term in a
     commit message or an added line (the same checks as identity_guard.py).

The denied terms are never stored on disk. They come from the command in git
config `prepushguard.termsCommand` (for example a password manager CLI that
prints a secure note), run without a shell. If that setting is missing, the
command fails, or it prints nothing usable, the push is refused (fail closed).
Reports name the ref, commit or file:line only, never the matched value.

Hook use: git calls it with <remote-name> <url> and feeds lines of
"<local-ref> <local-sha> <remote-ref> <remote-sha>" on stdin.
"""

from __future__ import annotations

import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import identity_guard as ig  # noqa: E402

ZERO = "0" * 40
TERMS_COMMAND_KEY = "prepushguard.termsCommand"
TERMS_TIMEOUT_SECONDS = 120


class PushRefused(Exception):
    """A reason to refuse the push. Never carries a denied term."""


def _git(*args: str) -> str:
    return ig._git(*args)


def _git_ok(*args: str) -> bool:
    return subprocess.run(["git", *args], capture_output=True).returncode == 0


def load_terms() -> list[str]:
    try:
        cmd = _git("config", "--get", TERMS_COMMAND_KEY).strip()
    except subprocess.CalledProcessError:
        cmd = ""
    if not cmd:
        raise PushRefused(f"git config {TERMS_COMMAND_KEY} is not set")
    try:
        proc = subprocess.run(shlex.split(cmd), capture_output=True, text=True,
                              timeout=TERMS_TIMEOUT_SECONDS)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        raise PushRefused("the deny-terms command could not run") from None
    if proc.returncode != 0:
        raise PushRefused("the deny-terms command failed (is the vault unlocked?)")
    try:
        return ig.parse_terms(proc.stdout)
    except ig.GuardError as e:
        raise PushRefused(str(e)) from None


def roots(rev: str) -> set[str]:
    return set(_git("rev-list", "--max-parents=0", rev).split())


def check_update(remote: str, local_ref: str, local_sha: str, remote_sha: str,
                 terms: list[str]) -> list[str]:
    if local_sha == ZERO:
        return []  # deleting a remote ref publishes nothing
    main = f"refs/remotes/{remote}/main"
    if not _git_ok("rev-parse", "--verify", "--quiet", main):
        raise PushRefused(f"{main} is missing; run git fetch {remote} first")
    foreign = roots(local_sha) - roots(main)
    if foreign:
        return [f"{local_ref}: history from another repository "
                f"(root {sorted(foreign)[0][:7]} is not a root of {remote}/main)"]
    if remote_sha != ZERO and _git_ok("cat-file", "-e", f"{remote_sha}^{{commit}}"):
        base = remote_sha
    else:
        base = _git("merge-base", main, local_sha).strip()
    commits = ig.load_commits(base, local_sha)
    added = ig.added_lines(_git("diff", "--no-color", "-U0", base, local_sha))
    return [f"{local_ref}: {p}" for p in
            ig.check_identities(commits) + ig.check_content(commits, added, terms)]


def main(argv: list[str], stdin) -> int:
    if len(argv) < 2:
        print("pre-push guard: expected <remote> <url> from git", file=sys.stderr)
        return 1
    remote = argv[1]
    updates = [line.split() for line in stdin.read().splitlines() if line.strip()]
    try:
        terms = load_terms()
        problems = []
        for u in updates:
            if len(u) != 4:
                raise PushRefused("unexpected input from git")
            local_ref, local_sha, _remote_ref, remote_sha = u
            problems += check_update(remote, local_ref, local_sha, remote_sha, terms)
    except PushRefused as e:
        print(f"pre-push guard: refusing push: {e}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError:
        print("pre-push guard: refusing push: a git command failed", file=sys.stderr)
        return 1
    for p in problems:
        print(f"pre-push guard: {p}", file=sys.stderr)
    if problems:
        print("pre-push guard: refusing push", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv, sys.stdin))
