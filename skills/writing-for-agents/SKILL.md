---
name: "writing-for-agents"
description: "Guide for writing documents agents read: skills, CLAUDE.md or AGENTS.md files, and docs reached by a pointer. Use when creating or editing a skill or any CLAUDE.md."
---

# Writing for agents

Adapted from Matt Pocock's writing-for-agents skill (github.com/mattpocock/skills @ abeeaf9, MIT, Copyright 2026 Matt Pocock). Vetted 2026-11-25: Low risk, reference text only. Changes: condensed, folded in SKILL-MECHANICS.md, added a no-secrets rule for agent files.

Goal: the agent takes the same *process* every run. Every always-loaded line costs tokens and attention on every turn.

## Pointers

A **pointer** is any always-loaded line that names other material and when to reach it: a skill description, a CLAUDE.md line naming a doc. Its wording, not its target, decides how reliably the agent reaches it.
- Lead with the trigger word.
- One trigger per distinct case; collapse synonyms.
- If must-have material is reached unreliably, sharpen the pointer first; inline the material only if that fails.

## The two costs

- **Context load**: always-loaded text (CLAUDE.md, skill descriptions) costs on every turn.
- **Cognitive load**: what the user must remember exists. Spend it only where their judgement matters.

## Layout

- **Steps** (ordered actions) go at the top. **Reference** (rules, definitions) sits below or in a separate file behind a pointer.
- Inline what every case needs; push behind a pointer what only some cases reach.
- Keep a concept's definition, rules and caveats together under one heading.
- **Sprawl** (too long, even if every line is live) thins attention. Split by case or by sequence.

## Completion criteria

Every step ends on a checkable condition. Vague ends ("understanding reached") invite rushing. Prefer exhaustive, checkable ones ("every modified module has a test at its seam"). Sharpen the criterion before restructuring.

## Words

- **Leading words**: use a compact, well-known term the model already understands (*tight* loop, *red* test, *tracer bullet*) instead of repeating a description. Reuse the same word everywhere.
- **State the positive**: say what to do ("write one-line comments"), not just what to avoid. Keep prohibitions for hard guardrails (security rules) and pair each with the positive behaviour.

## Pruning

- **One source of truth** per meaning; don't duplicate.
- Don't restate what the environment shows (config files, `--help`, directory layout). Record what can't be looked up: conventions, reasons, gotchas.
- Delete stale lines and **no-ops** (instructions the model already follows by default). Removing is as important as adding.
- Mechanical rules belong in checks (linters, hooks, CI), not prose (see the retro skill).

## Skills specifically

- The description is the skill's always-loaded pointer: lead with what it does, then "Use when ..." with distinct triggers. Under about 200 characters.
- Two skills with near-identical descriptions compete; merge them or make the triggers clearly different.
- Credit adapted sources with repo, commit and license in the body.

## Security for agent files

- Keep `~/.claude/CLAUDE.md` slim (working style, security rules); project facts go in each repo's CLAUDE.md.
- Never put secrets, LAN IPs, hostnames or personal details in any of these files. They get read by every session and often get committed.
