---
name: ship-branch
description: Take work already committed to a branch that has no PR through the same supervised path implement-issue gives a tracked issue — review it with review-loop, fix a failing check whoever wrote the code, open the PR with create-pr, supervise it through CI and review with bounded repairs, settle, and merge where the repository opted into auto-merge. For work implemented from a Slack thread, prose, or an issue outside an orchestrated run. A thin entry point to implement-issue's *Phase 1, from an existing branch*; it holds no rule of its own. Use when asked to ship, supervise or "put through the PR process" a branch that has no PR yet.
---

# Ship a branch

**First, `references/run-start.md`**: hand off to an installed skill that extends this one where that rule says to, then print the version line before invoking `implement-issue`, which prints its own.

Then invoke `implement-issue` with the branch as its **existing branch**, and the issue URL or brief the user gave. That skill holds every rule this run follows, its *Phase 1, from an existing branch* first. This file adds none bar that shared rule, and reading any of them here instead of there is how a copy starts to drift.

## Inputs

Pass `implement-issue`, as values:

- **existing branch**: the branch named, otherwise the current one;
- **base**: the one the user named, if any;
- **source**: the issue URL, or the brief verbatim — a Slack permalink, or the user's prose — with whether the user said there is no issue;
- any narrowing the user stated — `auto-merge` off, a draft preference, `review-loop: off` where they want no review before its PR opens, or, where they want the branch shipped as it is, that nothing may be added to it before then, which rules out fixing a failing check as well;
- a conductor's session id and home repository, each merge it says something waits for, and the account its dispatch names as the invoking user's, where the invocation names them.

`implement-issue` unavailable → stop, naming it. Never run its phases from memory.

## Boundaries

- A branch that already has an open PR is not this skill's. `supervise-prs` supervises one, but repairs nothing unless its caller passes resolved budgets (its *Inputs*); no skill here resolves them for an existing PR yet.
- Return `implement-issue`'s structured result unchanged.
