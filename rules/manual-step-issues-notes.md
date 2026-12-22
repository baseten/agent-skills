# Notes — manual-step-issues

Reasoning for `rules/manual-step-issues.md`. Deliberately *not* bundled into
each skill: the audience is a person editing the rule, who has this checkout.

## Owner steps, and when they are issues

**Why an issue, and why a shared rule (2026-10-31):** owner steps — post-deploy
checks, keys, backfills, console actions — were surfacing in PR bodies, wrap-up
comments and chat, where nothing tracked whether they had been done and the next
session could not find them. The owner asked for every one to be filed as a
`[Manual]` issue under the repository's manual-steps epic. Three skills produce these issues (`conductor`, `backlog-orchestrator`, and `plan-feature` since 2026-11-04) and
one consumes them (`walk-owner-steps`), so the form is stated once here rather than
three times; a producer that drifted from the consumer's expectations would file
issues `walk-owner-steps` cannot walk.

**Why one issue per sitting:** `walk-owner-steps` walks one issue at a time with the
owner at a server; an issue that mixes a root console step with a later check
that waits on a deploy cannot be finished in one session, and its *Done when*
never reads true at the end of one.

**Why filing is opt-in (owner's rulings, 2026-11-02):** the first ruling made filing optional with the default on; a later one turned the default off, because creating issues and an epic is an outward write a repository that never asked for it should not get from upgrading a skill. A repository opts in with `manual-steps.issues: true`. The earlier reasoning: the rule was written for
the owner's own repositories, where a manual-steps epic is how they work. A work
deployment that tracks such steps elsewhere turns it off with
`manual-steps.issues: false` in its policy file. The form and the secret rule
still apply to the reported steps, because the failure they prevent — a step
lost, or a key pasted into a record — does not depend on where the step is
written. The epic number and server specifics moved into the same section, out
of skill text, because the repository is public and the values are one
repository's.

## The form

**Why the dependency warning:** `validate-backlog` and
`normalize-github-dependencies` read `blocked by` statements in issue text, and
the normalizer promotes them into native edges. That is wanted here — a backfill
really does block the issue that needs its data — but it means a loosely written
header manufactures real blockers. `Not for an orchestrator` keeps the issue out
of dispatch while still letting its edges hold the work that waits on it.

## Never a secret

**Why the paste-back is specified:** the owner is pasting server output into a
session that records it on GitHub. Saying in advance which output proves a step
without exposing a value is what keeps a paste from carrying one.

**Why `Blocked by` and `Unblocks` are set as native edges too (the owner's ruling on #273, 2026-12-16; round 1 of the protected-rule audit, 2026-12-21):** the ruling is that every skill that writes a DAG sets native blocked-by edges through GitHub's dependency API, and a manual-step issue's two lines were left as text, which a native read cannot see. They go through `normalize-github-dependencies`, which owns proving its read before it writes, so a run whose read cannot prove the write leaves the text and says so rather than writing on a blind spot. An `Unblocks` edge lands on an issue the run may not have filed, so each skill's own limit on that still holds — `backlog-orchestrator` never changes the dependencies of issues in its scope unasked.
