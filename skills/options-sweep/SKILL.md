---
name: "options-sweep"
description: "Use before any new hardware or software decision (product, tool, OS, service, major feature or default), or when the user says sweep: surfaces defaults, built-ins and real alternatives, then hands off to grill."
---

# Options sweep

Source: original to this repo (c3rb3rus-ai, MIT). Not adapted from a third-party skill.

Purpose: make sure no good option is missed because the user didn't know to ask about it. Run it before recommending any new hardware or software. Skip it for routine upkeep of something already chosen.

## Steps

1. **Goal and "best".** State the goal, the constraints (security, budget, the user's devices and setup) and what "best" means in this context. If "best" is unclear, ask before going on.
2. **The default.** Say what the user would end up with if they didn't ask: the installer default, the current setup, or the first tutorial result.
3. **Unused built-ins.** List features already in what the user owns or runs that cover part of the need.
4. **Practitioner pick.** Say what an experienced person in that field would choose, and why.
5. **Real alternatives.** Give 2-3 options, each with what it gives up. Check versions, support status and prices against primary sources (official docs, vendor pages, release notes), not memory.
6. **Likely regrets.** For each option, cover lock-in, maintenance load, security exposure, migration pain, and what tends to break in 6-12 months.
7. **Rank on merit.** Order by security, quality, reliability, long-term maintainability and fit for the goal. List convenience separately. If convenience would change the order, even as a tiebreaker, the user decides: show the merit comparison and the convenience difference for each leading option.
8. **Grill.** Hand off to the grill skill for the user's questions. Record the decision only in the user's own words.

## Output

One table: option | merit summary | gives up | convenience | regret risk. Then one recommendation with the reasons that matter, then the grill questions. Don't ask anything a lookup can answer.
