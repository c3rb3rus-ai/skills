---
name: "tdd"
description: "Test-driven development with a red-green loop at agreed seams. Use when building features or fixing bugs test-first, or when the user says tdd or red-green."
---

# Test-driven development

Source: adapted from mattpocock/skills @ abeeaf9 (skills/engineering/tdd, MIT, Copyright 2026 Matt Pocock). Vetted 2026-11-24: Low risk, no scripts, network or secret access. Changes: Python examples, folded in tests.md and mocking.md, added deny-path-first tests for security controls and repo workflow rules.

TDD is the red, then green loop. Read the repo's GLOSSARY.md (if any) so test names use the project's terms, and respect ADRs in the area you touch.

## What a good test is

Tests verify behaviour through public interfaces, not implementation details. A good test reads like a spec ("denied tool call is never executed") and survives refactors.

- Tests what callers care about, through the public interface only.
- One logical assertion per test; name says WHAT, not HOW.
- Expected values come from an independent source (a known literal, a worked example, the spec), never recomputed the way the code does.

```python
# GOOD: observable behaviour through the interface
def test_high_risk_call_is_denied():
    result = registry.request("rm_rf", args={...})
    assert result.status == "denied"

# BAD: implementation detail
def test_policy_calls_checker(mocker):
    spy = mocker.spy(policy, "_check_tier")
    ...
    assert spy.call_count == 1

# BAD: tautological
assert total(items) == sum(i.price for i in items)
# GOOD
assert total([Item(10), Item(5)]) == 15
```

## Seams: where tests go

A seam is the public boundary you test at. Before writing any test, list the proposed seams, one line each on what it catches and misses, and confirm them with the user. No test at an unconfirmed seam. If the interface shape itself is unclear, use the codebase-design skill for vocabulary.

## Security controls get tests first

For any control (policy, approval, deny list, auth, input validation), the first tests prove the deny path: the forbidden action fails, the bypass attempt fails, the replay fails. A control without a failing-then-passing deny test is not done.

## Mocking

Mock only at system boundaries: external APIs, time, randomness, sometimes the filesystem or database (prefer a real test DB or tmp_path). Never mock your own modules or internal collaborators. Design for it: pass dependencies in (dependency injection) and prefer one function per external operation over a generic fetcher.

## Anti-patterns

- Implementation-coupled: breaks on refactor when behaviour didn't change.
- Tautological: passes by construction.
- Horizontal slicing: all tests first, then all code. Work in vertical slices instead.

## Rules of the loop

1. Red first: write one failing test, run it, show it fail for the right reason.
2. Green: only enough code to pass. No speculative features.
3. One seam, one test, one minimal change per cycle.
4. Refactor in review, not inside the loop.
5. Run only the failing tests while iterating; full suite before commit.
6. Follow the repo's own workflow (for example branch, PR, merge) and its configured approval mode.
