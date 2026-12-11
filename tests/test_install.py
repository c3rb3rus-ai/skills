"""Tests for install.py. It copies local files only, never deletes, backs up
what it overwrites, refuses symlinks, and changes nothing without --apply."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
INSTALL = REPO / "install.py"


def run(*args, cwd=None):
    return subprocess.run([sys.executable, "-I", str(INSTALL), *args],
                          capture_output=True, text=True, timeout=30, cwd=cwd)


def installed(dest):
    return sorted(str(p.relative_to(dest)) for p in dest.rglob("*") if p.is_file())


EXPECTED = sorted(
    [f"agents/{p.name}" for p in (REPO / "agents").glob("*.md")]
    + ["hooks/test_writer_guard.py"]
)


# --- Deny / no-change paths first -------------------------------------------

def test_default_is_dry_run_and_writes_nothing(tmp_path):
    dest = tmp_path / ".claude"
    r = run("--dest", str(dest))
    assert r.returncode == 0
    assert not dest.exists()
    assert "dry run" in r.stdout.lower()


def test_check_reports_drift_with_exit_1(tmp_path):
    r = run("--dest", str(tmp_path / ".claude"), "--check")
    assert r.returncode == 1
    assert not (tmp_path / ".claude").exists()


def test_refuses_symlinked_target_file(tmp_path):
    dest = tmp_path / ".claude"
    (dest / "agents").mkdir(parents=True)
    victim = tmp_path / "victim.txt"
    victim.write_text("keep me")
    (dest / "agents" / "reviewer.md").symlink_to(victim)
    r = run("--dest", str(dest), "--apply")
    assert r.returncode != 0
    assert victim.read_text() == "keep me"


def test_refuses_symlinked_target_dir(tmp_path):
    dest = tmp_path / ".claude"
    dest.mkdir()
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (dest / "agents").symlink_to(elsewhere)
    r = run("--dest", str(dest), "--apply")
    assert r.returncode != 0
    assert list(elsewhere.iterdir()) == []


def test_never_deletes_other_files(tmp_path):
    dest = tmp_path / ".claude"
    (dest / "agents").mkdir(parents=True)
    mine = dest / "agents" / "my-own-agent.md"
    mine.write_text("mine")
    assert run("--dest", str(dest), "--apply").returncode == 0
    assert mine.read_text() == "mine"


def test_backs_up_before_overwrite(tmp_path):
    dest = tmp_path / ".claude"
    (dest / "agents").mkdir(parents=True)
    (dest / "agents" / "reviewer.md").write_text("old local edit")
    r = run("--dest", str(dest), "--apply")
    assert r.returncode == 0
    backups = list((dest / "backups").rglob("reviewer.md"))
    assert len(backups) == 1
    assert backups[0].read_text() == "old local edit"


# --- Allow paths -------------------------------------------------------------

def test_apply_installs_exact_copies(tmp_path):
    dest = tmp_path / ".claude"
    assert run("--dest", str(dest), "--apply").returncode == 0
    assert installed(dest) == EXPECTED
    for rel in EXPECTED:
        assert (dest / rel).read_bytes() == (REPO / rel).read_bytes()


def test_check_clean_after_apply_and_second_apply_is_noop(tmp_path):
    dest = tmp_path / ".claude"
    run("--dest", str(dest), "--apply")
    assert run("--dest", str(dest), "--check").returncode == 0
    run("--dest", str(dest), "--apply")
    assert not (dest / "backups").exists()


def test_installed_files_are_not_group_or_world_writable(tmp_path):
    dest = tmp_path / ".claude"
    run("--dest", str(dest), "--apply")
    for rel in EXPECTED:
        assert (dest / rel).stat().st_mode & 0o022 == 0, rel


def test_works_from_any_cwd(tmp_path):
    dest = tmp_path / ".claude"
    assert run("--dest", str(dest), "--apply", cwd=tmp_path).returncode == 0
    assert installed(dest) == EXPECTED
