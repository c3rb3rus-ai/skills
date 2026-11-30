# c3rb3rus skills

Security-focused skills for Claude Code and other agents that read `SKILL.md` files, plus a hardened Claude Code permissions baseline and the vetting reports behind every third-party adaptation.

Status: **v0.1**. Plain Markdown only: no scripts, hooks, plugins or network calls.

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

## Install (manual copy)

There is deliberately no install script. Read the skill first, then copy it.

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
