# Security policy

## Reporting a problem

Please report security issues privately through GitHub's **Report a vulnerability** button on this repository's Security tab (private vulnerability reporting). Do not open a public issue for a security problem.

Useful reports include:
- A skill or agent instruction that could make an agent leak secrets, widen its own permissions, or run commands without the user's approval.
- A way around the test-writer guard (editing outside the test folders, or running a command it should block).
- A gap or mistake in `settings/claude-code-settings.json` (a rule that doesn't match what it claims to block).
- A vetting report that got a finding wrong.

## What this repo is, and isn't

- Skills here are plain Markdown instructions.
- The scripts are standard-library Python with tests in CI: `hooks/test_writer_guard.py` (a fail-closed allowlist hook for the test-writer agent), `install.py` (copies agents and hooks into `~/.claude`), `ci/identity_guard.py` (CI name and identity check) and `ci/pre_push_guard.py` (local pre-push leak guard). None makes network calls of its own, uses sudo or deletes files. There are no plugins or MCP servers.
- Every third-party skill was reviewed at a pinned commit before adaptation. Reports are in [vetting/](vetting/).
- The settings file is a **baseline**, not a sandbox. Permission rules reduce risk; they don't replace running agents in an isolated VM or container.

## Treat this repo like any other third-party skill

Read every file before you install it, pin the commit you reviewed, and re-review before pulling updates. The `skill-vetting` skill in this repo describes how.
