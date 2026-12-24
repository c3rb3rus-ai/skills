"""End-to-end tests for ci/pre_push_guard.py, run through a real `git push`.

Deny paths first. Every name and term here is made up; real deny terms only
come from the user's password manager at push time.
"""

import subprocess
import sys
from pathlib import Path

import pytest

GUARD = Path(__file__).resolve().parent.parent / "ci" / "pre_push_guard.py"
OK_NAME = "c3rb3rus-ai"
OK_EMAIL = "333969096+c3rb3rus-ai@users.noreply.github.com"
TERM = "zebrafinch"


def git(cwd, *args, check=True, env=None):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          check=check, env=env)


def identity(repo, name=OK_NAME, email=OK_EMAIL):
    git(repo, "config", "user.name", name)
    git(repo, "config", "user.email", email)


def commit_file(repo, name, text, message="Add a file"):
    (repo / name).write_text(text)
    git(repo, "add", name)
    git(repo, "commit", "-q", "-m", message)


@pytest.fixture
def clone(tmp_path):
    remote = tmp_path / "public.git"
    seed = tmp_path / "seed"
    git(tmp_path, "init", "-q", "--bare", "-b", "main", str(remote))
    git(tmp_path, "init", "-q", "-b", "main", str(seed))
    identity(seed)
    commit_file(seed, "LICENSE", "MIT\n", "Add licence")
    git(seed, "push", "-q", str(remote), "main")

    work = tmp_path / "work"
    git(tmp_path, "clone", "-q", str(remote), str(work))
    identity(work)
    hook = work / ".git" / "hooks" / "pre-push"
    hook.write_text(f'#!/bin/sh\nexec "{sys.executable}" -I "{GUARD}" "$@"\n')
    hook.chmod(0o755)
    terms = tmp_path / "terms.py"
    terms.write_text(f"print('{TERM}, someone@example.org')\n")
    git(work, "config", "prepushguard.termsCommand", f"{sys.executable} -I {terms}")
    return work


def push(repo, *args):
    return git(repo, "push", "origin", *args, check=False)


def refused(result):
    return result.returncode != 0 and "pre-push guard: refusing push" in result.stderr


# --- deny paths -------------------------------------------------------------

def test_refuses_when_terms_command_not_set(clone):
    git(clone, "config", "--unset", "prepushguard.termsCommand")
    commit_file(clone, "a.md", "fine\n")
    assert refused(push(clone, "main"))


def test_refuses_when_terms_command_fails(clone):
    git(clone, "config", "prepushguard.termsCommand", "false")
    commit_file(clone, "a.md", "fine\n")
    assert refused(push(clone, "main"))


def test_refuses_when_terms_command_is_missing(clone):
    git(clone, "config", "prepushguard.termsCommand", "/nonexistent/bw get notes x")
    commit_file(clone, "a.md", "fine\n")
    assert refused(push(clone, "main"))


def test_refuses_when_terms_command_prints_nothing(clone):
    git(clone, "config", "prepushguard.termsCommand", "true")
    commit_file(clone, "a.md", "fine\n")
    assert refused(push(clone, "main"))


def test_refuses_denied_term_in_added_line_without_echoing_it(clone):
    commit_file(clone, "a.md", f"written by {TERM.title()}\n")
    r = push(clone, "main")
    assert refused(r)
    assert "a.md:1" in r.stderr
    assert TERM not in r.stderr.lower()


def test_refuses_denied_term_in_commit_message(clone):
    commit_file(clone, "a.md", "fine\n", message=f"Notes from {TERM}")
    r = push(clone, "main")
    assert refused(r)
    assert TERM not in r.stderr.lower()


def test_refuses_unapproved_identity(clone):
    identity(clone, "Jane Q Example", "jane@example.com")
    commit_file(clone, "a.md", "fine\n")
    assert refused(push(clone, "main"))


def test_refuses_history_from_another_repository(clone, tmp_path):
    other = tmp_path / "private"
    git(tmp_path, "init", "-q", "-b", "main", str(other))
    identity(other)
    commit_file(other, "personal.md", "clean words only\n", "Private start")
    git(clone, "fetch", "-q", str(other), "main:private-main")
    r = push(clone, "private-main")
    assert refused(r)
    assert "history from another repository" in r.stderr


def test_refuses_merge_that_brings_in_other_history(clone, tmp_path):
    other = tmp_path / "private"
    git(tmp_path, "init", "-q", "-b", "main", str(other))
    identity(other)
    commit_file(other, "personal.md", "clean words only\n", "Private start")
    git(clone, "fetch", "-q", str(other), "main:private-main")
    git(clone, "merge", "-q", "--allow-unrelated-histories", "-m", "Merge", "private-main")
    assert refused(push(clone, "main"))


def test_refuses_when_remote_main_is_unknown(clone):
    git(clone, "update-ref", "-d", "refs/remotes/origin/main")
    commit_file(clone, "a.md", "fine\n")
    assert refused(push(clone, "main"))


def test_nothing_reaches_the_remote_when_refused(clone):
    before = git(clone, "ls-remote", "origin", "main").stdout
    commit_file(clone, "a.md", f"{TERM}\n")
    push(clone, "main")
    assert git(clone, "ls-remote", "origin", "main").stdout == before


# --- allow paths ------------------------------------------------------------

def test_allows_clean_commit_to_main(clone):
    commit_file(clone, "a.md", "generic wording\n")
    assert push(clone, "main").returncode == 0


def test_allows_new_clean_branch(clone):
    git(clone, "checkout", "-q", "-b", "feature")
    commit_file(clone, "b.md", "generic wording\n")
    assert push(clone, "-u", "feature").returncode == 0


def test_allows_branch_deletion(clone):
    git(clone, "checkout", "-q", "-b", "feature")
    commit_file(clone, "b.md", "generic wording\n")
    assert push(clone, "feature").returncode == 0
    assert push(clone, "--delete", "feature").returncode == 0


def test_checks_only_new_commits_on_an_existing_branch(clone):
    commit_file(clone, "a.md", "generic wording\n")
    assert push(clone, "main").returncode == 0
    commit_file(clone, "c.md", "more generic wording\n")
    assert push(clone, "main").returncode == 0
