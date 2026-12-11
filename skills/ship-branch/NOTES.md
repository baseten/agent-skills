# ship-branch — design notes

Companion to `SKILL.md`. That file is the contract; this one holds the reasoning, keyed by its section names. Nothing here overrides the contract.

## Ship a branch

**Why this skill exists at all (Oct 2026):** the supervised path — `supervise-prs`, settle, the merge gate — was reachable only by implementing a tracked issue through `implement-issue-core`. Work done in an ordinary session from a Slack thread or prose had no way in short of filing an issue first or hand-assembling `supervise-prs`'s inputs, which default to zero budgets when nobody passes them. The entry point belongs in `implement-issue` (its NOTES, *Phase 1, from an existing branch*, say why); this skill is the name a user asking to "ship this branch" finds.

**Why it restates nothing:** every rule it could carry — the preflight, the dependency-view hold, the issue-less confirmation — is already stated at the decision point that reads it in `implement-issue`. A summary here would serve no decision point of its own, which is the case `CLAUDE.md` says to collapse rather than reconcile.

## Inputs

**Why a dependency control is forwarded (#273):** `implement-issue` reads a control on an existing branch to prove an empty dependency view before settle, and a conductor can carry one in a dispatch where the repository's file sets none. This skill reads nothing itself, so the conductor's rule to pass every argument the run's skill reads would drop it here, on exactly the small branches the control was added for.

**Why the forwarded control says when it is used (the owner's blind protected-rule audit, 2026-12-11):** the input forwarded a carried control unconditionally, with nothing here saying the repository's file governs where it sets one.

**Why inputs are values:** the same reason `supervise-prs` takes them that way — the callee never reads its caller's contract to find out what to do (`supervise-prs`, *Inputs*).

## Boundaries

**Why an existing PR is not this skill's:** see `implement-issue/NOTES.md`, *Phase 1, from an existing branch* — its counters are already spent, and this path passes 0. `supervise-prs` alone is not a substitute: it defaults to zero budgets, so the boundary says so rather than pointing there as a route.
