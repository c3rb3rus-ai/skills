# Vetting: mattpocock/skills @ abeeaf9

Status: Final · reviewed 2026-11-24 and 2026-11-25 · Method: skill-vetting skill.

- **Source:** https://github.com/mattpocock/skills @ `abeeaf9`. MIT, Copyright 2026 Matt Pocock.
- **Scope:** the skills listed below and every file they reference.
- **Overall verdict: Adopt with changes. Risk: Low.** All reviewed skills are reference text. The only script found prompts the user and reads answers; it makes no network calls and reads no secrets.

| Skill | Verdict | Risk | Findings | Changes made in this repo |
|---|---|---|---|---|
| tdd (+ tests.md, mocking.md) | Adopt with changes | Low | No scripts, network or secret access. | Python examples; folded in the reference files; security controls get deny-path tests first; follow the repo's own workflow and approval mode. |
| diagnosing-bugs | Adopt with changes | Low | Optional `hitl-loop.template.sh` only prompts and reads answers. | Secret-redaction section; privileged steps (sudo, installs, service restarts) go to the user as commands with a rollback, not run by the agent; security bugs note the exposure window. |
| codebase-design (+ DEEPENING.md) | Adopt with changes | Low | Reference text. "Design it twice" ran parallel sub-agents by default. | Parallel sub-agents made opt-in; trust-boundary guidance added; Python examples. |
| grill-with-docs + domain-modeling | Adopt with changes | Low | Reference text only, no scripts or network. | Merged into one skill; folded in glossary and ADR formats; identity guard; abuse-case scenarios for security code. |
| writing-for-agents (+ SKILL-MECHANICS.md) | Adopt with changes | Low | Reference text only. | Condensed; no-secrets rule for agent files. |
| grilling, retro | Ideas only | Low | Reference text. | Rewritten: grill uses read-only subagents for sweeping lookups; retro ranks fixes (check, standard, navigation, instruction) and adds a security-impact field and a no-weakening rule. |

## Why adapt instead of install

Installing the upstream repo as a plugin would track a moving target: the reviewed text could change after review. Adapted copies freeze the reviewed text, carry their source commit in a header, and are re-reviewed before any upstream changes are pulled in.
