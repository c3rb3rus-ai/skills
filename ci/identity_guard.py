"""Commit identity and real-name guard for CI.

Fails the build when, in the commits being checked:
  1. any author or committer is not an approved identity (allowlist), or
  2. a commit message or an added line contains a denied term.

The approved identity below is public already (GitHub noreply address). The
denied terms (real names, personal emails) are NOT in the repo: they come from
the JSAI_DENY_TERMS Actions secret, one per line or comma-separated. If that
secret is missing the check fails closed. Reports name the commit or file:line
only, never the matched value, so CI logs don't repeat what they block.

Usage (in CI): python ci/identity_guard.py <base-sha> <head-sha>
"""

from __future__ import annotations

import os
import re
import subprocess
import sys

APPROVED_EMAIL = "333969096+c3rb3rus-ai@users.noreply.github.com"
APPROVED_NAMES = {"c3rb3rus-ai", "c3rb3rus"}
# GitHub itself commits web merges and UI edits; allowed only as committer.
GITHUB_COMMITTER = ("GitHub", "noreply@github.com")
MIN_TERM_LENGTH = 3


class GuardError(Exception):
    """The guard can't run safely (bad config). Treated as a failure."""


def parse_terms(raw: str | None) -> list[str]:
    if not raw or not raw.strip():
        raise GuardError("JSAI_DENY_TERMS is not set; refusing to pass without it")
    terms = [t.strip().lower() for t in re.split(r"[\n,]", raw) if t.strip()]
    if not terms:
        raise GuardError("JSAI_DENY_TERMS has no usable terms")
    if any(len(t) < MIN_TERM_LENGTH for t in terms):
        raise GuardError(f"every deny term must be at least {MIN_TERM_LENGTH} characters")
    return terms


def _approved(name: str, email: str) -> bool:
    return name in APPROVED_NAMES and email == APPROVED_EMAIL


def check_identities(commits: list[dict]) -> list[str]:
    problems = []
    for c in commits:
        short = c["sha"][:7]
        if not _approved(c["author_name"], c["author_email"]):
            problems.append(f"commit {short}: author is not the approved identity")
        committer = (c["committer_name"], c["committer_email"])
        if not (_approved(*committer) or committer == GITHUB_COMMITTER):
            problems.append(f"commit {short}: committer is not the approved identity")
    return problems


def check_content(commits: list[dict], added: list[tuple[str, int, str]],
                  terms: list[str]) -> list[str]:
    terms = [t.lower() for t in terms]
    problems = []
    for c in commits:
        msg = c["message"].lower()
        if any(t in msg for t in terms):
            problems.append(f"commit {c['sha'][:7]}: message contains a denied term")
    for path, lineno, text in added:
        low = text.lower()
        if any(t in low for t in terms):
            problems.append(f"{path}:{lineno} contains a denied term")
    return problems


def added_lines(diff: str) -> list[tuple[str, int, str]]:
    """(path, new line number, text) for every added line in a unified diff."""
    out, path, lineno = [], None, 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("@@"):
            m = re.search(r"\+(\d+)", line)
            lineno = int(m.group(1)) if m else 0
        elif path is None:
            continue
        elif line.startswith("+"):
            out.append((path, lineno, line[1:]))
            lineno += 1
        elif not line.startswith("-"):
            lineno += 1
    return out


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True,
                          text=True).stdout


def load_commits(base: str, head: str) -> list[dict]:
    fmt = "%H%x1f%an%x1f%ae%x1f%cn%x1f%ce%x1f%B%x1e"
    raw = _git("log", f"--format={fmt}", f"{base}..{head}")
    commits = []
    for rec in raw.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        sha, an, ae, cn, ce, msg = rec.split("\x1f", 5)
        commits.append({"sha": sha, "author_name": an, "author_email": ae,
                        "committer_name": cn, "committer_email": ce,
                        "message": msg})
    return commits


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print("usage: identity_guard.py <base-sha> <head-sha>", file=sys.stderr)
        return 2
    base, head = argv[1], argv[2]
    try:
        terms = parse_terms(os.environ.get("JSAI_DENY_TERMS"))
    except GuardError as e:
        print(f"identity guard: {e}", file=sys.stderr)
        return 1
    commits = load_commits(base, head)
    added = added_lines(_git("diff", "--no-color", "-U0", base, head))
    problems = check_identities(commits) + check_content(commits, added, terms)
    for p in problems:
        print(f"identity guard: {p}", file=sys.stderr)
    if problems:
        return 1
    print(f"identity guard: {len(commits)} commit(s) checked, all clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
