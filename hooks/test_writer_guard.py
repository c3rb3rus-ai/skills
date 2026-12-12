#!/usr/bin/env python3
"""PreToolUse guard for the test-writer Claude Code subagent.

Install at ~/.claude/hooks/test_writer_guard.py (install.py does this).

Allowlist, deny by default:
- Edit and Write: only files inside <project>/tests/ or <project>/test/
  (symlinks resolved).
- Bash: only test runs (pytest, `npm test`, `npx --no vitest run`) and plain
  `git status` / `git diff`, with a small set of safe options and no shell
  syntax.
- Every other Claude Code tool: blocked.

Fails closed: bad input, a missing project dir or any crash exits 2,
which Claude Code treats as "block this call". Standard library only.
"""

import json
import os
import re
import shlex
import sys

# Characters allowed in a Bash command: no ; & | > < $ ` ( ) quotes,
# newlines, globs or braces, so nothing else can be chained or redirected.
SAFE_COMMAND = re.compile(r"[A-Za-z0-9_./:= -]+")
SAFE_K_EXPR = re.compile(r"[A-Za-z0-9_]+")
PYTEST_FLAGS = {"-q", "-v", "-vv", "-x", "-s", "-ra", "-rA", "--lf", "--ff",
                "--co", "--collect-only", "--no-header", "--sw"}
PYTEST_PREFIXES = (["pytest"], ["python", "-m", "pytest"], ["python3", "-m", "pytest"])
TB_VALUES = {"short", "long", "line", "no", "native", "auto"}
TEST_DIRS = ("tests", "test")
# `npx --no` refuses to download a package that isn't installed, so this
# can't fetch code from the network.
VITEST_PREFIX = ["npx", "--no", "vitest", "run"]
GIT_DIFF_FLAGS = {"--stat", "--cached", "--staged", "--name-only"}


def _inside(path, root):
    """True if path is strictly inside root, after resolving symlinks."""
    real = os.path.realpath(path)
    return real != root and os.path.commonpath([real, root]) == root


def _check_file(tool_input, project_dir):
    path = tool_input.get("file_path")
    if not isinstance(path, str) or not path:
        return "file_path missing or not a string"
    if not os.path.isabs(path):
        path = os.path.join(project_dir, path)
    if not any(_inside(path, _root(project_dir, d)) for d in TEST_DIRS):
        return "test-writer may only edit files inside tests/ or test/"
    return None


def _root(project_dir, name):
    return os.path.realpath(os.path.join(project_dir, name))


def _test_path_ok(arg, project_dir):
    file_part = arg.split("::", 1)[0]
    if ".." in file_part.split("/") or os.path.isabs(file_part):
        return False
    full = os.path.join(project_dir, file_part)
    for name in TEST_DIRS:
        root = _root(project_dir, name)
        if os.path.realpath(full) == root or _inside(full, root):
            return True
    return False


def _check_vitest(args, project_dir):
    for arg in args:
        if arg.startswith("-"):
            return f"vitest option not allowed: {arg}"
        if not _test_path_ok(arg, project_dir):
            return f"vitest path must be inside tests/ or test/: {arg}"
    return None


def _check_pytest(args, project_dir):
    i = 0
    while i < len(args):
        arg = args[i]
        if arg in PYTEST_FLAGS:
            i += 1
        elif arg.startswith("--tb=") and arg[5:] in TB_VALUES:
            i += 1
        elif arg == "-k":
            if i + 1 >= len(args) or not SAFE_K_EXPR.fullmatch(args[i + 1]):
                return "-k needs one plain word"
            i += 2
        elif arg.startswith("-"):
            return f"pytest option not allowed: {arg}"
        elif _test_path_ok(arg, project_dir):
            i += 1
        else:
            return f"pytest path must be inside tests/ or test/: {arg}"
    return None


def _check_git(args):
    if args == ["status"]:
        return None
    if args and args[0] == "diff":
        rest = args[1:]
        if "--" in rest:
            idx = rest.index("--")
            flags, paths = rest[:idx], rest[idx + 1:]
            if any(p.startswith("-") or ".." in p.split("/") for p in paths):
                return "bad git diff path"
        else:
            flags = rest
        if all(f in GIT_DIFF_FLAGS for f in flags):
            return None
    return "only `git status` and plain `git diff` are allowed"


def _check_bash(tool_input, project_dir):
    command = tool_input.get("command")
    if not isinstance(command, str) or not command.strip():
        return "command missing or not a string"
    if not SAFE_COMMAND.fullmatch(command):
        return "shell syntax not allowed (no ; & | > < $ ` quotes or newlines)"
    words = shlex.split(command)
    for prefix in PYTEST_PREFIXES:
        if words[: len(prefix)] == prefix:
            return _check_pytest(words[len(prefix):], project_dir)
    if words == ["npm", "test"]:
        return None
    if words[: len(VITEST_PREFIX)] == VITEST_PREFIX:
        return _check_vitest(words[len(VITEST_PREFIX):], project_dir)
    if words[0] == "git":
        return _check_git(words[1:])
    return ("only pytest, `npm test`, `npx --no vitest run`, `git status` "
            "and `git diff` may run")


def check(event, project_dir):
    """Return None to allow the call, or a reason string to block it."""
    if not isinstance(event, dict):
        return "hook input is not an object"
    project_dir = os.path.realpath(project_dir)
    tool = event.get("tool_name")
    tool_input = event.get("tool_input")
    if not isinstance(tool_input, dict):
        return "tool_input missing"
    if tool in ("Edit", "Write"):
        return _check_file(tool_input, project_dir)
    if tool == "Bash":
        return _check_bash(tool_input, project_dir)
    return f"tool not allowed for test-writer: {tool!r}"


def main():
    try:
        project_dir = os.environ.get("CLAUDE_PROJECT_DIR")
        if not project_dir:
            reason = "CLAUDE_PROJECT_DIR not set"
        else:
            reason = check(json.loads(sys.stdin.read()), os.path.realpath(project_dir))
    except Exception as exc:  # fail closed on anything unexpected
        reason = f"guard error: {type(exc).__name__}"
    if reason:
        print(f"Blocked by test-writer guard: {reason}", file=sys.stderr)
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    main()
