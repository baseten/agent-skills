# summarize-wave — design notes

Companion to `SKILL.md`. That file is the contract; this one holds the reasoning, keyed by section. Read a section's note before changing its rules or when applying them to a case the contract doesn't obviously cover. Nothing here overrides the contract.

## When it runs

**Per settled wave, not once at the end of a whole backlog**, because a wave's findings are perishable: the worker reports, review findings, and diffs that produced them are in the current session's context, and a later session reconstructing them from PR bodies gets a thinner, less accurate account. Follow-ups also need to exist while the remaining backlog is still running, so the next wave picks them up instead of rediscovering the same defect.

**Before `plan-merge-order`**, because the summary can change what should merge, or whether something should merge at all — a bug found mid-run, a follow-up that ought to land first. Ranking first buries that under a table the user has already started acting on. Where the caller ranks nothing (`implement-issue` settles one PR), the constraint is satisfied trivially: what it forbids is a ranking computed *before* the summary, not a caller without one. A one-issue run is a wave of one, and nothing in this skill reads differently at that size.

**The empty case still gets one line** because silence is indistinguishable from a skipped step.

## Sources

**Why a run-held report is an input (2026-11-13):** worker reports moved off the PR wherever a return value or message reaches the run (`swarm` NOTES, *How a worker's report actually reaches you*), so a caveat a worker raised is now often on no forge. The caller passes the reports it holds. Without them this skill would summarize a wave with its caveats missing.


Durable evidence, not the orchestrator's recollection, because a restarted session summarizing the same wave must produce substantially the same text — the summary participates in restart-safe workflows. Run context is welcome only as enrichment (why a worker abandoned an approach, what a reviewer and worker disagreed about); it never replaces the record. A worker's report is where a deliberately raised caveat lives, so the caller passes it as received.

## Action points

**Why a reserved thread is never an `IN_FLIGHT_FIX`:** it would un-settle the wave with nothing able to act on it. The sentence moved here from the contract for room (#426, 2027-01-02).

**Why a ruling is `unconfirmed` wherever *Adopt* would read `unknown` (#378):** the text named a replaced head that can't be read, but not a list of them that can't. Either may hide a `Repair-Last:` trailer, so the test is *Adopt*'s own. Scenario: #20.

**Why a ruling's `NO_CODE_CHANGE` is refused work and any other finding's is dropped (#378):** a ruling whose change is unpushed reads as an `IN_FLIGHT_FIX`, so with no conductor each settle would have sent it again, spending no cycle. The owner asked for a change and none was made, so they hear why. A finding nobody ruled on, and which no longer holds, needs nobody. The ruled `NO_CODE_CHANGE` is named there beside the pointer: with the pointer alone, the scenario's reader gave the ruled PR no action point, since the pass had said the head already met the ruling. The outcomes are not listed, because a list without the definition's limits (which pass types, the stale push, when it ends) read as a wider definition. Scenario: #20.

**Why a CI pass that returned `FAILED` or `NEEDS_USER` refuses its work, as a finding pass does (#255):** `repair-pr` returns `FAILED` with nothing pushed where a CI failure's cause stays unproven, and that spends no cycle, so the CI budget never refuses the red check. Read as `IN_FLIGHT_FIX`, it would go back to a repair at the next settle with nothing new to go on. It is a `DECISION` until the owner rules.

**Why a final PR's refused work offers no repair, and its choice is an `IN_FLIGHT_FIX` only until its pass has run (#275):** once the owner chose *last repair, then stop*, every further repair is refused by that choice, so offering try again or the option again would put a choice to the owner that nothing may carry out. The choice itself is the one ruling that still dispatches: read as `supervise-prs/last-repair.md`, item 3, reads it, a `chosen` one is an `IN_FLIGHT_FIX` marked `last`, so it reaches dispatch under every caller and after a restart, the way any recorded ruling does. A relayed ruling or a conductor-posted go never counts as the choice. The first version read the choice only from a walkthrough ruling's marker, so a choice the orchestrator's reply watch dispatched, which records no ruling, was missed: after its pass pushed, the summary offered try again and the option once more (Codex's P2 and review-skill round 1 on #290). The trailer, and the `last repair` the caller passes, were then what every route left; a plain owner comment this skill cannot tell from the run's own writes is asked about, never counted (`supervise-prs/NOTES.md`, *Budgets*). **The owner's blind protected-rule audit, 2026-12-11 (findings 1 and 2), narrowed that:** this skill holds no ids, so reading a trailer as `run` made a PR final on commit content, and its `last` mark on a ruling read by its marker was dispatched past a spent budget on text alone (protected rule 2). Now only the record the caller passed makes a PR final here; a trailer or a comment reads `unconfirmed`; and a ruling's `IN_FLIGHT_FIX` is marked `last` as a candidate that the dispatching run, which holds the ids, verifies before any pass. The candidate is still emitted because after a restart nothing else surfaces the ruling. The option's text also says what choosing it does to later findings (the owner's ruling of 2026-12-14).

**Why `IN_FLIGHT_FIX` is included even though the orchestrator owns it:** the caller relies on that class to discover a PR is not finished, so filtering the list to human-only items would hide exactly the finding that stops an unfinished PR being ranked as ready.

**Why the classes and `MERGE_RISK` answer different questions:** the first three classes say who owns the follow-up; `MERGE_RISK` says the merge decision must account for it. An item can carry both — a verified defect with no ticket that must land before one of this wave's PRs is a `NEW_ISSUE` *and* a `MERGE_RISK`, and reporting only the first tells the caller to file a ticket while leaving it free to rank that PR for merge.

**Why an item names the planned work waiting on it (#148, owner's ruling 2026-09-29):** `backlog-orchestrator` settles over a PR whose question has been raised as an item — the settle exists to get that question to the owner — even where unstarted work in scope depends on the PR. Settled then means "waiting on you", not "done", and nothing in a summary told the two apart: the owner read a finished-looking wave and did not know three issues were parked behind their answer. The dependency is read from the durable graph rather than taken from the orchestrator, for the same reason as everything else here — a restarted summary must say the same thing.

**Why a claim in an action point needs a read first:** the `where` and the `why` are exactly where a recollection gets stated as a fact, and a `DECISION` is the expensive place for one — the owner rules from it, holding less of the codebase than the run does.

**The timing incident behind the outside-observer `MERGE_RISK`:** a scanner moved from manual to hourly pings left a five-minute healthcheck flapping every hour for a day.

**Why an uneditable body drift is a `MERGE_RISK` carrying a replacement (#163, owner's ruling 2026-09-30):** the run may no longer rewrite a published body a person has read, so the fix is the author's, and the replacement is what makes it a minute's work; the merge still holds on it, as it did when the run edited instead.

**Why a review round stalled after its re-trigger is a `DECISION` (round 2 of the pre-merge audit of #200, owner's ruling):** the round holds the merge, nobody in the run may request it again on its own initiative, and what moves it — merge without the unanswered request, re-trigger once more, or wait — is the owner's choice. Classed as anything else, the walkthrough would never ask it and the gate would stay shut on a question nobody put; classed `IN_FLIGHT_FIX`, the caller would look for a dispatch that does not exist. It holds only its own PR, by the owner's later ruling (`settle-and-merge` NOTES, *The merge gate*), so the action point says so: read as an ordinary `DECISION`, it would be reported as holding the whole wave.

**Why merely-informational items are dropped:** a list padded with observations trains the reader to skim past the real items.

**Why a held worker stops holding its dependents when its item retires (#151):** `swarm`, *Blocked workers*, now retires a hold's `NEEDS_USER` item when the worker is observed to resume, be released or be redispatched. A worker that resumed is ordinary in-flight work again, so naming its issue's dependents as waiting on the owner would report a partial settle over an answer already given. The clause cites the retirement rather than restating it.

**Why a lost runner is named here (#397, the branch review):** a PR can be `needs-user` because GitHub lost its runner twice, with every budget left. None of the refusals above covered that, so the red check could be handed back as an `IN_FLIGHT_FIX`, or the owner offered *last repair, then stop*, which would make the PR final over a job with nothing to repair.

**Why an unpushed ruling must be recoverable** (moved from the contract to make room): left out, the change would have no dispatch path and the merge gate would stay shut for good.

## Collapse recurring findings

N workers independently patching around one wrong shared fixture is a single follow-up with N sites: reporting it N times buries the pattern and invites N duplicate tickets. A worker keeping an unscoped shared-file edit out of its own PR is *correct* behavior — the central fix being nobody's job is precisely what the class-level action point exists to correct, which is why the report states why each worker was right to patch locally.

## Verify before reporting a defect

A defect reported by a worker is a claim about that worker's environment, which may be misconfigured in ways the worker cannot see. An unverified action point costs a person the same investigation twice — once to discover the report is wrong, once to find what was actually true.

## Deduplicate against the tracker

A run that proposes the same fixture fix in five consecutive wave summaries has stopped being useful — hence checking existing tickets (including ones an earlier wave of the same run opened) before proposing, and reporting the existing URL instead.

## Creating follow-up issues

Read-only by default because opening tracker issues is a separate authority, consistent with this repo's other read-only reporting skills; explicit invocation authorization is what flips it, and even then never for an issue the summary did not propose or that deduplication matched.
