---
name: "retro"
description: "Review a finished work session and propose fixes to the agent's environment, preferring automated checks over more instructions. Use when the user says retro or after a session with repeated mistakes."
---

# Retro

Rewritten from ideas in Matt Pocock's retro skill (github.com/mattpocock/skills @ abeeaf9, MIT, Copyright 2026 Matt Pocock), vetted 2026-11-24, Low risk, reference text only. Changes: ranked fix ladder (check, standard, navigation, instruction), security-impact field, no-weakening rule.

Goal: each mistake an agent makes should become harder to make again, ideally impossible.

## Steps

1. Read the session (default: the current one). List what went wrong or was slow: wrong file, wrong assumption, a rule broken, a failed command, rework, wasted tokens, something the user had to correct.
2. For each, pick the strongest fix that fits, in this order:
   1. **Deterministic check**: test, type check, linter rule, pre-commit hook (e.g. gitleaks), CI job, or a Claude Code hook or permission rule in settings.json. Check what the repo already runs first: an existing check that's unwired or broken is the finding.
   2. **Coding standard**: a judgement-call rule no tool can check goes in the repo's CODING_STANDARDS.md (create it if missing; mechanical rules never go there).
   3. **Navigation aid**: a pointer in the repo's CLAUDE.md or a GLOSSARY.md term, so the agent finds the right thing faster.
   4. **Instruction**: a CLAUDE.md or skill line. Last resort. Write it using the writing-for-agents skill.
3. Also flag: CLAUDE.md lines that should become checks, stale or no-op rules to delete, and repos with no guardrail at all (no CI, no pre-commit).
4. Report most severe first. For each: what happened, the proposed fix, exact file or command, and the security impact.
5. Apply nothing without the user's OK. Repo changes follow the repo's own rules (for example branch, PR, merge).

## Rules

- Never weaken a security control to remove friction.
- Never put secrets in a fix; reference the password-manager item.
- If a fix changes ~/.claude files that are generated from a master copy, change the master copy, not the generated file.
- A comment the user makes about one topic is not a new standing rule; propose rules only for what they stated as rules or for repeated mistakes.
