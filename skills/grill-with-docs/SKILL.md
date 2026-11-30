---
name: "grill-with-docs"
description: "Grill the user about a repo design while building the repo's GLOSSARY.md and ADRs inline. Use for design work on a codebase, when sharpening project terminology, or when recording an ADR."
---

# Grill with docs

Adapted from Matt Pocock's grill-with-docs + domain-modeling skills (github.com/mattpocock/skills @ abeeaf9, MIT, Copyright 2026 Matt Pocock). Vetted 2026-11-25: Low risk, reference text only, no scripts or network. Changes: merged into one skill, folded in GLOSSARY-FORMAT.md and ADR-FORMAT.md, added an identity guard, abuse-case scenarios and repo-rule notes.

Run the **grill** skill's process (numbered rounds, recommended defaults, read-only lookups, confirm before building). While doing it, actively build the repo's domain model.

## During the session

- **Challenge against the glossary.** If the user uses a term that conflicts with GLOSSARY.md, say so at once: "The glossary defines X as A, you seem to mean B. Which?"
- **Sharpen fuzzy words.** Propose one precise term for vague or overloaded ones ("approval: the one-time bound approval, or the y/N prompt?").
- **Stress-test with scenarios.** Invent concrete edge cases that force precise boundaries between concepts. For security code, include abuse cases (replay, bypass, wrong caller).
- **Cross-check the code.** If what the user says disagrees with what the code does, surface it.
- **Update GLOSSARY.md the moment a term settles.** Don't batch.
- **Offer ADRs sparingly** (rules below).
- **Identity guard:** never change what the project IS (name, goal, category, scope) in GLOSSARY.md, an ADR, README or CLAUDE.md without the user's explicit decision. Wording fixes inside the agreed identity are fine.
- Repo changes follow the repo's own rules (for example branch, PR, merge).

## GLOSSARY.md format

One GLOSSARY.md at the repo root (create it when the first term settles). If the repo has several distinct areas, a GLOSSARY-MAP.md at the root lists each area's glossary and how they relate.

```md
# {Context name}

{One or two sentences: what this context is and why it exists.}

## Language

**Bound approval**:
A single-use approval tied to one tool call's exact arguments, expiring after use.
_Avoid_: approval token, confirm
```

- Be opinionated: pick one word per concept and list the rest under _Avoid_.
- One or two sentences; define what it IS, not how it's implemented.
- Only project-specific terms, not general programming concepts.
- Group under subheadings when clusters emerge.
- No implementation details, specs or notes: it is a glossary only.

## ADRs

Live in `docs/adr/`, numbered `0001-slug.md`, `0002-slug.md` (scan for the highest number; create the folder with the first ADR).

Offer one only when all three hold:
1. **Hard to reverse**: changing course later is costly.
2. **Surprising without context**: a future reader would ask "why this way?"
3. **A real trade-off**: genuine alternatives existed.

Good candidates: architecture shape, trust boundaries and where enforcement lives, technology with lock-in, scope decisions (including explicit no's), deliberate deviations from the obvious path, constraints not visible in code, non-obvious rejected alternatives.

Template (one paragraph is enough):

```md
# {Short title of the decision}

{1-3 sentences: context, what we decided, and why.}
```

Optional only when they add value: Status (proposed, accepted, deprecated, superseded by ADR-NNNN), Considered options, Consequences.
