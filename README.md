# c3rb3rus skills

Security-focused skills and subagents for Claude Code, plus a hardened Claude Code permissions baseline and the vetting reports behind every third-party adaptation.

Status: **v0.3**. Skills are plain Markdown. v0.2 added four subagents, one hook script (the test-writer guard) and a local install script for them; v0.3 adds the options-sweep skill, a CI identity guard and a local pre-push guard. All scripts are standard-library Python, make no network calls, never use sudo, and are tested in CI.

## Why this exists

Agent skills are a supply-chain surface. A skill is text that an agent with file and shell access will follow. This repo shows one way to adopt them safely:

1. Vet third-party skills at a pinned commit before using them ([vetting/](vetting/)).
2. Adapt the good ones, adding security rules: deny-path-first tests, secret redaction, no self-approval, no secrets in agent files.
3. Credit the source, commit and licence in each skill ([NOTICE.md](NOTICE.md)).
4. Back the prose rules with deterministic permission rules ([settings/](settings/)).

## Skills

| Skill | Use it when | Source |
|---|---|---|
| [tdd](skills/tdd/SKILL.md) | Building or fixing test-first. Security controls get deny-path tests first. | Adapted, mattpocock/skills |
| [diagnosing-bugs](skills/diagnosing-bugs/SKILL.md) | Something is broken, flaky or slow. Redacts secrets; privileged steps go to the user. | Adapted, mattpocock/skills |
| [codebase-design](skills/codebase-design/SKILL.md) | Designing modules and seams. Adds trust-boundary guidance. | Adapted, mattpocock/skills |
| [grill](skills/grill/SKILL.md) | Settling a plan before building, in numbered rounds with defaults. Lookups use read-only subagents. | Rewritten from ideas in mattpocock/skills |
| [grill-with-docs](skills/grill-with-docs/SKILL.md) | Repo design work that should also write GLOSSARY.md and ADRs. Adds abuse-case scenarios. | Adapted, mattpocock/skills |
| [retro](skills/retro/SKILL.md) | Reviewing a session and turning mistakes into checks, not more instructions. | Rewritten from ideas in mattpocock/skills |
| [skill-vetting](skills/skill-vetting/SKILL.md) | Before installing anyone else's skill, plugin, hook or MCP server. | Original |
| [writing-for-agents](skills/writing-for-agents/SKILL.md) | Writing skills, CLAUDE.md or AGENTS.md files. | Adapted, mattpocock/skills |
| [job-search](skills/job-search/SKILL.md) | Running a job hunt: verify postings on the employer's site, tailor only from verified claims, never submit or send without the user's yes. | Original |
| [options-sweep](skills/options-sweep/SKILL.md) | Before any new hardware or software decision: the default, unused built-ins, real alternatives and likely regrets, ranked on merit, then grill. | Original |

## Subagents

General-purpose Claude Code subagents for any project. Each reads the current repo's own rules (CLAUDE.md, README, SECURITY.md, specs) instead of carrying project-specific ones. A project agent with the same name in a repo's `.claude/agents/` overrides these.

| Agent | Tools | Use it when |
|---|---|---|
| [test-writer](agents/test-writer.md) | Read, Grep, Glob, Edit, Write, Bash, behind a guard hook | Writing the failing test first. The [guard](hooks/test_writer_guard.py) limits it to files in `tests/` or `test/` and to `pytest`, `npm test`, `npx --no vitest run`, `git status` and `git diff`, and blocks on any error (fail closed). |
| [reviewer](agents/reviewer.md) | Read, Grep, Glob | Reviewing a change for correctness against the repo's own rules, from a fresh context. |
| [security-reviewer](agents/security-reviewer.md) | Read, Grep, Glob | Reviewing a change for security. It has no shell, so attack strings in its notes can't run. |
| [spec-checker](agents/spec-checker.md) | Read, Grep, Glob | Checking an implementation against its spec, requirement by requirement. |

Why the tool lists matter: when the main session runs in `auto`, `acceptEdits` or `bypassPermissions` mode, a subagent's own `permissionMode` is ignored. Its tool list and hooks are the real limits, so the tests check them.

Install or update (agents and hooks only; it installs no skills):

```bash
python3 install.py            # dry run: shows what would change, writes nothing
python3 install.py --apply    # copies agents/ and hooks/ into ~/.claude
python3 install.py --check    # exits 1 if the installed copies differ from this checkout
```

Read [install.py](install.py) first. It copies local files only, backs up anything it overwrites to `~/.claude/backups/`, never deletes, and stops if a target is a symlink. Start a new Claude Code session afterwards.

## Install skills (manual copy)

Read the skill first, then copy it.

Personal skills (all projects), Linux or macOS:

```bash
mkdir -p ~/.claude/skills
cp -r skills/tdd ~/.claude/skills/
```

Some skills point to others: grill-with-docs runs grill; tdd points to codebase-design; retro and writing-for-agents point to each other. Copy those together. Each folder carries its own `LICENSE`; keep it with the copy.

Project skills (one repo, shared with collaborators): copy the folder into that repo's `.claude/skills/` instead.

To pin what you reviewed, note the commit you copied from:

```bash
git rev-parse HEAD
```

Start a new Claude Code session to pick the skill up. On claude.ai, a skill folder can also be zipped and uploaded as a custom skill.

## Settings baseline

[settings/claude-code-settings.json](settings/claude-code-settings.json) is a permissions baseline for `~/.claude/settings.json`. Read [settings/README.md](settings/README.md) for what each rule does, what it can't stop, and how to merge it with your own settings.

## Pre-push guard

Anything pushed to a public repo is visible at once, even on a branch, so CI checks come too late to stop a leak. [ci/pre_push_guard.py](ci/pre_push_guard.py) is a local git `pre-push` hook that refuses a push before anything is sent when the pushed commits:

- carry history from another repository (any root commit that isn't already a root of the remote's `main`), such as a private repo or a branch built on one, or
- fail the same checks as the CI identity guard: an unapproved author or committer, or a denied term in a commit message or added line.

The denied terms are never written to disk. The hook runs the command in `git config prepushguard.termsCommand` (for example a password manager CLI that prints a secure note) and refuses the push if that setting is missing, the command fails, or it prints nothing usable. It reports only the ref, commit or file:line, never the matched term. Standard-library Python, no network calls of its own; tested end to end through real `git push` runs in CI.

Install it in a clone that pushes to a public repo:

```bash
printf '#!/bin/sh\nexec python3 -I "$(git rev-parse --show-toplevel)/ci/pre_push_guard.py" "$@"\n' > .git/hooks/pre-push
chmod +x .git/hooks/pre-push
git config prepushguard.termsCommand 'bw get notes "deny terms" --nointeraction'
```

A clone that only downloads should have pushing turned off instead: `git remote set-url --push origin DISABLED`.

## Vetting reports

| Date | Target | Verdict |
|---|---|---|
| 2026-11-24/25 | [mattpocock/skills @ abeeaf9](vetting/2026-11-24-mattpocock-skills.md) | Adopt with changes, Low |
| 2026-11-30 | [danielmiessler/LifeOS @ 94bd8f2](vetting/2026-11-30-lifeos-herdr.md) | Reject install, ideas only, High |
| 2026-11-30 | [ogulcancelik/herdr @ e8d7d97](vetting/2026-11-30-lifeos-herdr.md) | Adopt with changes (optional tool), Low to Medium |

## Licence

MIT, see [LICENSE](LICENSE). Adapted skills keep their upstream MIT notices, listed in [NOTICE.md](NOTICE.md).

## Security

See [SECURITY.md](SECURITY.md).
