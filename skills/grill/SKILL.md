---
name: "grill"
description: "Interview the user in numbered rounds with recommended defaults to settle a plan, decision or build before any work starts. Use before building anything non-trivial or when the user says grill."
---

# Grill

Rewritten from ideas in Matt Pocock's grilling skill (github.com/mattpocock/skills @ abeeaf9, MIT, Copyright 2026 Matt Pocock), vetted 2026-11-24, Low risk, reference text only. Changes: read-only subagent rule for lookups, identity guard, no-secrets rule. For repo design work that should also write GLOSSARY.md and ADRs, use grill-with-docs instead.

Goal: reach shared understanding before building, so the first version is the right one.

## How

1. Map the decisions as a tree. A decision is on the **frontier** when everything it depends on is already settled.
2. Ask the whole frontier in one round. Number every question, most decision-critical first, and give your recommended answer for each so the user can reply "defaults" or answer only the ones they care about:

   **Q1 - <title>**: <question, with options if useful>
   Default: <your recommendation, one line why>

3. Word each question so "yes" accepts the default.
4. Facts are your job, decisions are the user's. Look up anything findable (repo, docs, project memory, the web) instead of asking. Ask only questions that change what gets built.
   - Small lookups (one or two files, one search): do them yourself, inline.
   - Sweeping lookups (many files, unfamiliar codebase): dispatch a **read-only** subagent (for example Claude Code's built-in Explore agent, which has edit and write tools removed but keeps a shell and is read-only by instruction), so the main conversation stays lean. Never give a lookup subagent edit or write tools, and tell it not to run commands that change anything.
   - Don't block on a running lookup: ask the frontier questions that don't depend on it now.
5. After each round, recompute the frontier and ask the next round. Don't ask a question whose answer depends on one still open.
6. Stop when the frontier is empty. Summarize the settled decisions in a short list, then ask "anything else before I build?" Build nothing until the user confirms.

## Rules

- Challenge weak answers bluntly and say why; recommend what fits the user's goals, not what's easiest.
- Keep rounds short (about 3 to 7 questions).
- Anything that changes what a project IS (name, goal, category, scope) is the user's decision: put it to them explicitly, never settle it by assumption.
- Record confirmed decisions where the project expects them (a decisions log, repo ADRs).
- Never ask for secrets; point to the password-manager item instead.
