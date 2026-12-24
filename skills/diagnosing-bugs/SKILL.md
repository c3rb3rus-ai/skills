---
name: "diagnosing-bugs"
description: "Disciplined loop for hard bugs and performance regressions: build a red feedback loop, minimise, hypothesise, instrument, fix with a regression test. Use when something is broken, failing, flaky or slow."
---

# Diagnosing bugs

Source: adapted from mattpocock/skills @ abeeaf9 (skills/engineering/diagnosing-bugs, MIT, Copyright 2026 Matt Pocock). Vetted 2026-11-24: Low risk; its optional human-in-the-loop script only prompts and reads answers. Changes: tightened, added secret-redaction, device and approval rules.

Skip a phase only with a stated reason. Read GLOSSARY.md and nearby ADRs first if they exist.

## Redact

Never show a secret. Write `<REDACTED>` in its place. Credentials stay in the environment or a password manager, never in commands, logs, files or chat. Quote only the lines of a captured artifact that carry the signal.

## Phase 1: Build a feedback loop (the real work)

Get one command that goes red on THIS bug. In rough order: failing test at the seam that reaches the bug; curl script against a dev server; CLI run with a fixture, diffed against a known-good output; headless browser script (Playwright); replay of a captured payload or log; a throwaway harness; a fuzz loop for "sometimes wrong"; `git bisect run` between a good and bad commit; a differential run old vs new; last resort, a guided script where the user does the manual steps and types back what they saw.

Tighten it: faster, sharper (assert the exact symptom), deterministic (pin time, seed randomness, isolate files and network). Flaky bugs: raise the reproduction rate until it's debuggable.

Done when you have run one command, shown its redacted output, and it is red-capable, deterministic, fast and runnable without a human. If you can't build one, stop, list what you tried, and ask the user for access, a redacted artifact, or permission for temporary instrumentation. No loop, no hypotheses.

On the user's machines: anything needing sudo, service restarts, package installs or config changes goes to the user as commands with an explanation and a rollback step; the agent does not run them itself.

## Phase 2: Reproduce and minimise

Confirm the loop shows the symptom the user described, not a nearby one, across several runs. Then cut inputs, config and steps one at a time until every remaining piece is needed for the failure.

## Phase 3: Hypothesise

Write 3 to 5 ranked, falsifiable hypotheses: "If X is the cause, changing Y makes it disappear." Show the list to the user before testing; continue with your ranking if they're away.

## Phase 4: Instrument

Each probe tests one prediction; change one variable at a time. Prefer a debugger or REPL, then targeted logs at boundaries. Tag every debug log with a unique prefix like `[DEBUG-a4f2]`. Performance: measure a baseline first, then bisect.

## Phase 5: Fix and regression test

If a seam exercises the real bug pattern: turn the minimised repro into a failing test, watch it fail, fix, watch it pass, re-run the original Phase 1 loop. If no correct seam exists, record that as a design finding.

## Phase 6: Cleanup

- Original repro no longer reproduces.
- Regression test passes, or the missing seam is documented.
- `grep` the debug prefix and remove all instrumentation.
- Throwaway harnesses deleted.
- The confirmed cause is stated in the commit or PR message.
- If it was a security bug, say so plainly and note the exposure window.
