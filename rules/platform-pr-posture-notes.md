# Notes — platform-pr-posture

Reasoning for `rules/platform-pr-posture.md`. Deliberately *not* bundled into
each skill: a copy of this per consumer would be design history with no reader,
and the audience for it is a person editing the rule, who has this checkout.

Added in #154, from a field report on an `implement-issue` run in a Claude Code on the web session.

**Why this is a shared rule and not a `supervise-prs` section:** the subscription is armed by `supervise-prs`, but its wakes arrive in whichever session owns the wait. Under `implement-issue` that is `supervise-prs`'s own loop; under `backlog-orchestrator` and `npm-upgrade-orchestrator` it is the caller's loop, with `wait owner = caller`, and a wake after a compaction reaches that loop with the caller's contract in view and not necessarily `supervise-prs`'s. A rule stated only where the subscription is armed would be inert where the wake is answered. So the rule is held once and carried by every skill whose session receives the wakes, each citing it at its own wake — the decision point that reads it.

## What the platform does

**The incident.** The run subscribed, as `supervise-prs`, *Adopt*, requires, and the first wake carried the posture: no round limit, its own triage of comments, its own re-run and stand-down rules. The skill had never declared an override, so the session held two policies at once and weighed them until the user stepped in. Nothing in the skills was wrong on its own terms; the gap was that the posture arrives with the platform's tool rather than from any skill, the same shape `swarm` found for its workers, and nothing had answered it for the session that owns supervision.

## The override

**Why a spent budget admits one more push (#275, protected rule 5; the branch also touches the homes of rules 1, 3 and 8):** the owner's choice of *last repair, then stop* is one pass a person released, after which the PR is final; it is not a round limit the posture's "no round limit" could reach, and no wake text can choose it. It is exactly one pass, released by a choice the dispatching run observed by id, and where the record cannot show whether it ran it counts as run (the owner's blind protected-rule audit, 2026-12-11, finding 5). The reasoning is `supervise-prs/NOTES.md`, *Budgets*.

**Why the invocation outranks the posture:** the posture defers to the user in its own text ("unless your user says otherwise"). So this is not a skill instruction arguing with a system prompt — the weaker side of that argument, as `swarm/NOTES.md` records for workers — but the user's own instruction, which is what the posture says wins. That is also why the rule states it as the user's instruction rather than as a preference of the skill: the authority is what makes it hold.

**Why the prohibitions survive:** they are not drive-to-green policy but limits on what any session may do to a PR, and every one of them agrees with a rule the skills already hold — no skipped tests, no fake CI kicks, no history rewrites on someone else's branch (bar the owner's `branch-update` rebase, under a pinned lease and never on a PR another person opened — PR #201), no merge outside a gate. Overriding them would buy nothing and would read as licence.

**Why the handler never fixes directly:** a one-line fix made from inside the event handler is a push no budget counted, on a head no pass adopted, and a reply no reservation checked. It is the posture's loop again, one small step at a time.

## A session that supervises nothing

**Why the rule binds a session whoever armed the subscription (owner's audit, 2026-11-05):** a cloud session dispatched as `/implement-issue <issue URL>`, where `implement-issue` was not installed, loaded only `implement-issue-core`, opened its PR, and subscribed to it. The scope sentence then read "every session that arms a PR-activity subscription for a supervising skill, and every session that receives that subscription's wakes", so a subscription armed for no supervising skill fell outside it, and `implement-issue-core` did not carry the rule anyway. The session followed the posture: it replied in a colleague's threads, implemented product questions as small asks, re-requested the reviewer and edited the PR body. The posture arrives with the wake, not with whoever subscribed, so the rule binds the session that receives it.

**Why such a session answers with no cycle:** it has no budgets, no actionability test and no reserved threads to apply — those belong to the supervising skill it does not have. Its only correct act on a wake is none, plus ending the subscription and saying so; its caller, or the owner, decides what the PR needs. The prohibitions in *Not overridden* bind it as they bind every session.

**Why the swarm sentence changed from a reassurance to a rule:** "it does not reach a worker a swarm dispatches" was written on the countermand holding. `runtime-remote.md` records residue — a worker that arms a wake anyway — and a worker in that state was outside the rule by its own wording. The countermand still keeps workers from arming; the rule now covers the one that does.

**Why a watching worker is outside this section (#302):** it runs `supervise-prs`, so it has a policy to answer a wake with. The override binds it as it binds any supervising session: only a dispatched `repair-pr` repairs. *The watch ends with the run* allows the hand-over between parent and worker for the same reason: each side runs a supervising skill, and unsubscribing first means the PR never has two watchers.

## Answering a wake

**Why a wake that needs nothing gets one line (the owner's ruling of 2026-12-25, #394):** in one sample, 29% of orchestrators' later turns only read a notification and replied, most often to a successful preview build, a review result or a subscription confirmation. `subscribe_pr_activity` has no way to leave those out, and unsubscribing would lose the merges and reviews it delivers, so the saving is in the answer.

**Why `subscription.created` is answered by the reconciling read:** the arming already owes one read of the PR, and the first wake is the natural moment for it. Answering it any other way — acting on what the posture says to look at — replaces the skill's actionability test with the posture's triage on the very first event.

**Why the check-in prompt carries the override:** the check-in is the one wake whose text the run writes. After a compaction the session has only that prompt and whatever the platform's next wake says, and a posture read with no counter-statement beside it is the one the session follows.

**Why the watch ends when the run returns:** the override lasts for the life of the run, and the posture does not. A subscription left armed after the skill returned — a checkpoint returned for a restart, say — keeps delivering wakes that carry the posture to a session that is no longer executing the skill, so the one instruction in view is the drive-to-green loop. Unsubscribing costs nothing a resumed run cannot rebuild, since adoption arms the watch again.

**Why a spent wake budget ends the subscription too (#155 review):** the budget ends the check-in, and the check-in's prompt was the one place the override was restated. A subscription outliving it keeps delivering the posture to a session with nothing beside it, which is the leak the rest of this section closes; so the stop report is treated as the run's return. Since #333 that holds only where the run cannot rest: a run at rest keeps a deadline check-in whose prompt restates the override (`rules/wake-budget.md`, *A resting run*).

**Why the handler's ban names its exceptions (#155 review):** stated as "no edit, no push, no reply, no re-run", it forbade what the skills are required to do from inside a wake's cycle — `implement-issue`'s `direct` repair dispatch runs in the same session, and the review trigger, a mechanical push and a caller's restack are prescribed acts. The ban is on the posture's acts, not on the state machine's.

**Why the posture line is imperative and emitted every pass (#155 review):** a recorded fact ("posture overridden") tells a compacted session what happened, not what to do; the line has to instruct, and it has to be in whatever that session reads next, which is the latest state emission or the check-in prompt.

**Why the toggle is never reported as turned off:** nothing available here documents what unsubscribing does to the toggle, so a claim that it went off would be an assumption presented as a read. Telling the user to switch it off where that is unknown costs one sentence; a toggle left on under a wrong claim costs the posture running with nobody watching.

**Why the check-in stays:** the posture's standing-down rules could be read as covering the backstop too. The check-in exists because the subscription is unreliable for exactly the events that end supervision, and the override is about fixing, not about watching.

**Why resolving is named beside edit, push, reply and re-run (PR #201):** the platform's own posture triages and resolves review comments, and the override listed what a wake may not do without naming resolution. A session answering a wake after a compaction, holding only the posture line, could resolve a person's thread outside `resolve-pr-comment` and so outside its hold. Naming it closes that path; it adds a prohibition and removes none.

**Why a resting run reads the posture line at every wake (the owner's ruling of 2026-12-14; the owner's blind protected-rule audit, 2026-12-11, rule 5):** this section already says why the check-in prompt carries the line: it is what reaches a firing after a compaction, and a session reading a posture with nothing beside it follows the posture. The settled-run exception then moved that one firing to day 7 and left the subscription armed, so for seven days every wake carried the platform's drive-to-green text and nothing delivered the override. The exception stays, and the wake now fetches the line itself, first, on every wake. The bullet also restates that only a dispatched `repair-pr` pass repairs, because this is where a rest-state wake is answered and the audit asked that the override be in view there, not only in *The override*. Home and mechanics: `rules/wake-budget.md`, *A resting run*, and its notes.

## Saying so

**Why the user is told:** the toggle is visible and says "Auto fix". A user who sees it on and a run that fixes nothing without a budget reads as a broken run; one sentence at subscription prevents the confusion, and the stop sentence answers the obvious next question — whether they can still stop it.

**Why re-requesting a person's review is on the overridden list (#163):** the posture is what told a run to re-request review from the person whose changes-requested review it had fixed. The ban is stated once in the review-trigger rule; it is listed here because a session weighing the posture reads this list, not that rule.

**Why a run that stays to watch after `PR_OPEN` keeps its watch (#183):** the rule ends the watch when the run returns because a session no longer following the skill must not get the posture's wakes. `implement-issue` now stays live after `PR_OPEN`: its check-in runs the skill's own cycle and carries the posture line, so the override still binds. Its watch ends on that skill's own ends, and the stop is reported.

**Why one empty commit is excepted from the posture's ban (Oct 2026, owner's ruling):** a PR deferred under `ci-mode: deferred` and level with its base has no untokened push to make, and GitHub counts no `workflow_dispatch` run toward a required check, so without it the PR could never run the CI its merge needs. The exception is the deferred trigger's alone, once per quiescent head; kicking a red or stuck run with an empty commit, or closing and reopening a PR, stays forbidden. The evidence is in `skills/supervise-prs/NOTES.md`, *Deferred CI*.

**Why ending the watch disarms every wake, not only subscriptions and the check-in (an integration-branch run, Oct 2026; owner's ruling on its home):** an orchestrator told to hand back kept waking on a wake it had armed outside the subscription-and-check-in pair and, while a resume of the same run supervised, posted an `@codex review` trigger. Any wake left armed is the unbounded loop *The watch ends with the run* exists to prevent. It is held here rather than in `backlog-orchestrator` because every skill that owns a loop — `backlog-orchestrator`, `implement-issue`, `npm-upgrade-orchestrator`, and `supervise-prs` run on its own — returns through this rule; `supervise-prs` under a caller arms no wake of its own. A hand-back the user asks for is a user stop.
