---
name: "codebase-design"
description: "Shared vocabulary and principles for designing deep modules with small interfaces at clean seams. Use when designing or restructuring a module, deciding where a seam goes, or making code more testable."
---

# Codebase design

Source: adapted from mattpocock/skills @ abeeaf9 (skills/engineering/codebase-design with DEEPENING.md, MIT, Copyright 2026 Matt Pocock). Vetted 2026-11-24: Low risk, reference text only. Changes: Python examples, folded in DEEPENING.md, made the parallel sub-agent "design it twice" step opt-in, added trust-boundary notes.

Aim: a lot of behaviour behind a small interface, at a clean seam, testable through that interface. Leverage for callers, locality for maintainers.

## Terms (use exactly)

- **Module**: anything with an interface and an implementation (function, class, package). Avoid: component, service.
- **Interface**: everything a caller must know: signature plus invariants, ordering, error modes, config, performance. Avoid: API.
- **Implementation**: the code inside.
- **Depth**: behaviour a caller gets per unit of interface learned. Deep = small interface, lots behind it. Shallow = interface nearly as complex as the implementation.
- **Seam**: where a module's interface lives; where behaviour can change without editing there. Avoid: boundary.
- **Adapter**: a concrete thing filling an interface at a seam (prod adapter, test fake).
- **Leverage**: what callers get from depth. **Locality**: change and bugs concentrate in one place.

In security code, a **trust boundary** is a seam where trust level changes (model output to registry, user input to policy). Put enforcement in one deep module at that seam so every path crosses it.

## Principles

- Depth is a property of the interface. Internals can be small swappable parts; they just aren't exposed.
- Deletion test: delete the module. If complexity vanishes, it was a pass-through. If it reappears across callers, it earned its keep.
- The interface is the test surface. Needing to test past it means the module is the wrong shape.
- One adapter is a hypothetical seam; two (usually prod + test) make a real one. Don't add a seam nothing varies across.

## Designing for testability

```python
# Testable: dependency passed in, result returned
def score_attempt(answers, key) -> Score: ...

# Hard to test: creates its own dependency, mutates state
def record_attempt(answers):
    db = Database(os.environ["DB_URL"])
    db.save(...)
```

Accept dependencies, return results, keep the surface small.

## Deepening a cluster

Classify each dependency:
1. In-process (pure logic): merge and test through the new interface.
2. Local stand-in exists (SQLite, tmp_path): test with the stand-in; seam stays internal.
3. Remote but yours: define a port; HTTP adapter in prod, in-memory adapter in tests.
4. Third-party: inject it as a port; mock adapter in tests.

Replace, don't layer: once tests exist at the deeper interface, delete the old shallow unit tests.

## Design it twice (opt-in)

When an interface choice is hard to reverse, sketch 2 or 3 radically different interfaces (minimal entry points, maximum flexibility, easiest common case), compare on depth, locality and seam placement, and recommend one. Use parallel sub-agents for this only if the user asks.
