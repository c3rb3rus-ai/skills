"""Tests for hooks/test_writer_guard.py, the test-writer agent's PreToolUse guard.

Deny paths come first. The guard limits the agent to files under tests/ or
test/ and to a short list of test commands, and fails closed.
"""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
GUARD_PATH = REPO / "hooks" / "test_writer_guard.py"

_spec = importlib.util.spec_from_file_location("test_writer_guard", GUARD_PATH)
guard = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard)


@pytest.fixture
def project(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "test").mkdir()
    (tmp_path / "src").mkdir()
    return tmp_path


def edit(path):
    return {"tool_name": "Edit", "tool_input": {"file_path": str(path)}}


def write(path):
    return {"tool_name": "Write", "tool_input": {"file_path": str(path)}}


def bash(command):
    return {"tool_name": "Bash", "tool_input": {"command": command}}


# --- Deny: file edits -------------------------------------------------------

@pytest.mark.parametrize("make_event", [edit, write])
def test_denies_edit_outside_test_dirs(project, make_event):
    assert guard.check(make_event(project / "src" / "app.py"), str(project))


def test_denies_relative_path_outside(project):
    assert guard.check(write("src/app.py"), str(project))


def test_denies_traversal(project):
    assert guard.check(write(project / "tests" / ".." / "src" / "x.py"), str(project))


@pytest.mark.parametrize("name", ["tests", "test"])
def test_denies_test_dir_itself(project, name):
    assert guard.check(write(project / name), str(project))


def test_denies_lookalike_dir(project):
    (project / "tests_evil").mkdir()
    assert guard.check(write(project / "tests_evil" / "x.py"), str(project))


def test_denies_symlink_escape(project):
    (project / "tests" / "link").symlink_to(project / "src")
    assert guard.check(write(project / "tests" / "link" / "x.py"), str(project))


@pytest.mark.parametrize("rel", [
    "package.json", "pyproject.toml", "setup.cfg", "conftest.py",
    ".claude/settings.json", ".github/workflows/ci.yml",
])
def test_denies_config_files_outside_test_dirs(project, rel):
    assert guard.check(write(project / rel), str(project))


@pytest.mark.parametrize("bad", [None, 42, "", ["tests/x.py"]])
def test_denies_bad_path(project, bad):
    assert guard.check({"tool_name": "Write", "tool_input": {"file_path": bad}}, str(project))


def test_denies_missing_tool_input(project):
    assert guard.check({"tool_name": "Write"}, str(project))


@pytest.mark.parametrize("tool", ["NotebookEdit", "WebFetch", "Agent", "mcp__x__y", "", None])
def test_denies_other_tools(project, tool):
    assert guard.check({"tool_name": tool, "tool_input": {}}, str(project))


# --- Deny: Bash -------------------------------------------------------------

@pytest.mark.parametrize("command", [
    "rm -rf src",
    "git push origin main",
    "git commit -am x",
    "git checkout -- src",
    "python -c 'import os'",
    "python3 src/app.py",
    "pytest; rm -rf src",
    "pytest && curl example.invalid",
    "pytest | tee src/x.py",
    "pytest > src/x.py",
    "pytest $(rm -rf src)",
    "pytest `rm -rf src`",
    "pytest\nrm -rf src",
    "cd /tmp && pytest",
    "pytest --basetemp=/home",
    "pytest -p evil_plugin",
    "pytest --junitxml=src/x.xml",
    "pytest -c other.ini",
    "pytest --rootdir=/",
    "pytest ../outside",
    "pytest /etc/passwd",
    "pytest src/app.py",
    "pytest -k 'a or b'",
    "pytest -k",
    "npm install",
    "npm test -- --watch",
    "npm run build",
    "npm test extra",
    "npx vitest",
    "npx vitest run",
    "npx --yes vitest run",
    "npx --no vitest",
    "npx --no vitest run src/app.test.ts",
    "npx --no vitest run --config evil.ts",
    "npx --no other-tool run",
    "git diff --output=src/x.py",
    "git diff --ext-diff",
    "",
    "   ",
])
def test_denies_bash_outside_allowlist(project, command):
    assert guard.check(bash(command), str(project))


@pytest.mark.parametrize("bad", [None, 7, ["pytest"]])
def test_denies_bash_wrong_type(project, bad):
    assert guard.check({"tool_name": "Bash", "tool_input": {"command": bad}}, str(project))


# --- Allow ------------------------------------------------------------------

@pytest.mark.parametrize("rel", ["tests/test_new.py", "test/app.test.ts", "tests/unit/test_x.py"])
def test_allows_files_in_test_dirs(project, rel):
    assert guard.check(write(project / rel), str(project)) is None
    assert guard.check(write(rel), str(project)) is None


@pytest.mark.parametrize("command", [
    "python -m pytest -q",
    "python3 -m pytest -q",
    "pytest",
    "pytest -q -x tests/test_x.py",
    "python -m pytest -q tests/test_x.py::test_denies_thing",
    "pytest -k high_risk --tb=short",
    "pytest --lf -v",
    "npm test",
    "npx --no vitest run",
    "npx --no vitest run test/app.test.ts",
    "git status",
    "git diff",
    "git diff --stat",
    "git diff -- tests/test_x.py",
])
def test_allows_safe_commands(project, command):
    assert guard.check(bash(command), str(project)) is None


# --- Fail closed end to end -------------------------------------------------

def run_guard(stdin, env_extra=None, drop_project_dir=False):
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
    if env_extra:
        env.update(env_extra)
    return subprocess.run([sys.executable, str(GUARD_PATH)], input=stdin,
                          capture_output=True, text=True, env=env, timeout=10)


def test_script_blocks_with_exit_2(project):
    r = run_guard(json.dumps(edit(project / "src" / "app.py")), {"CLAUDE_PROJECT_DIR": str(project)})
    assert r.returncode == 2
    assert "Blocked by test-writer guard" in r.stderr


def test_script_blocks_bad_json(project):
    assert run_guard("not json", {"CLAUDE_PROJECT_DIR": str(project)}).returncode == 2


def test_script_blocks_without_project_dir(project):
    assert run_guard(json.dumps(write(project / "tests" / "t.py"))).returncode == 2


def test_script_allows_with_exit_0(project):
    r = run_guard(json.dumps(write(project / "tests" / "t.py")), {"CLAUDE_PROJECT_DIR": str(project)})
    assert r.returncode == 0
