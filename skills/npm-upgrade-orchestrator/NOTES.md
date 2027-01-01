# npm-upgrade-orchestrator — design notes

Companion to `SKILL.md`. That file is the contract; this one holds the reasoning behind its rules, keyed by section. Read a section's note before changing its rules or when applying them to a case the contract doesn't obviously cover. Nothing here overrides the contract.

Derived from orchestrating thirteen major-version upgrades in a single repository. The rules below encode what that run got wrong as much as what it got right.

## The opening line

**Why the file is read again after a compaction (#353, 2026-12-31):** only about the first 5,000 tokens of a skill come back, and this one is longer. `skills/supervise-prs/NOTES.md`, *The opening line and the section order*, has the reasoning and how the size was counted. Room for it came from a shorter pointer to this file and a closing remark on why dropping a bot's PR is a defect, whose rule stands beside it.

## Why triage cannot be delegated

Triage produces three outputs the dispatch depends on: which candidates are viable, which are coupled, and which model each warrants. An agent cannot determine its own model assignment, and coupling is a property of the *set* rather than of any member — an agent scoped to one package cannot see that another must move with it.

The failure this prevents is concrete. Naive per-package automation produces exactly the broken artifact the contract describes: one package advanced, its siblings stale, installation failing against a version-pinned patch. That is not a bug in the automation; it is the consequence of having no layer that reasons about the set.

## What dispatch forwards, and why the queue's own PRs are adopted

Added after the review round on [PR #72](https://github.com/baseten/agent-skills/pull/72), which reported one instance of this — deriving the set from the open bump queue produces a batch that the "work already open on a branch or PR" viability item then empties, because every candidate arrived as exactly such a PR.

That is one cell of a larger table, so the whole axis was walked rather than the instance patched. The axis is: **every conclusion triage reaches that `upgrade-npm-dependency` re-derives from its own narrower scope**, and the question per cell is *what supplies this there?*

| triage output | the agent's consuming phase | forwarded before? | survives a target move? | what re-derivation produced |
|---|---|---|---|---|
| Viability | *Viability gate* | **no** — the contract's supply list named the other three | licence and cooldown: no, per package. Peer caps: no, group-wide — any member moving voids it for all | the reported defect: an adopted bump PR reads as work already in flight, and the agent stops on the very PR that supplied its candidate |
| Coupling | *Viability gate*, peer caps | named, but the agent had no notion of a group | **no** — membership is *derived* from peer requirements at the targets, so a move can add or drop a member; the worker reports and stops rather than reshaping its own task, on the move itself and not on the set having come out different | a companion moving in the same task still declares its cap at the installed major, so the group blocks on its own member |
| Breaking changes | *Research* | yes | **no** — the research described one release | consistent; re-derivation is merely wasted work |
| Usage surface | *Usage audit* | yes | **no** — same | consistent; same |
| Routine-bump clearance | *Dispatch*'s batching, and the model selection it implies | not applicable — it routes rather than travels | **no**, and this is the sharp one: the route it picks has no viability gate in it, so a cleared patch whose PR advances to a breaking release bypasses the whole skill | added in the same round as the target rule, and exempted from it by oversight until the round after |
| Adopted bump PR | *Task*'s two worktree cases, and *Viability gate*'s in-flight item | yes, by URL | **identity only** — the URL survives any move; the PR's *state* was never the verdict's to give, since it can merge, close, advance or be superseded in the dispatch gap | before the gate distinguished a bot bump from a colleague's branch, re-derivation stopped the agent on the very PR that supplied its candidate; the row is here because forwarding a *state* would have looked identical and failed silently |
| Target version, per package | *Task*'s reuse rule, and *Viability gate*'s first three items | **no** — added as a triage output without a row, in the round that wrote this rule | n/a — it *is* the thing that moves | the worker is told to compare current target against triaged target and has no triaged target to compare with, so a stale licence, cooldown or peer clearance is reused and reads as compliance |

Two defects, one column fix: **at that round** dispatch began forwarding the viability verdict, the coupled set and any adopted PR, and the agent's gate began reading a supplied verdict instead of re-deriving that item. The payload is four items now — the per-package target was added a round later, for the reason the next paragraph gives — so read this sentence as the state it left, not as the current list, which the contract's *Dispatch* holds. The two safe cells stay forwarded for cost alone, and the contract now says which reason applies to which — an unlabelled list is what let the load-bearing entries drop out of it.

The target version was added to the payload a round after the worker was told to compare against it: a consumer obligation whose operand the producer never sends. It fails differently from a stale restatement. A restatement contradicts and can be read as a contradiction, while a missing operand makes the rule silently unrunnable, and reusing a stale clearance reads as compliance.

The general form: **adding a rule that compares against something the caller knows is also a change to the caller's contract.** Ask what the new rule reads, and whether anything supplies it, in the same pass that writes the rule.

**A new triage output owes this table a row before it ships**, answering the same question — what supplies this at the agent's gate, and what does the agent conclude without it.

The routine-bump row is the one to read first, because it is the only cell whose failure is not a wrong answer but a **wrong route**. Every other target-dependent finding, if stale, gets a chance to be caught: the worker runs a gate, reads research, writes characterization tests. A stale routine clearance skips all of that by construction — batching is what "cleared" means — so a patch that advances into a breaking release ships with every check it meets passing, because the checks that would have failed are the ones the route removed. It was also exempted from the target rule by oversight for a round, which is the ordinary shape here and a worse cost than usual.

Adopting a bot PR is not merely an exemption from the in-flight item. A bump PR is a machine's opening move on the work the run was sent to do, and it carries a lockfile resolution and a CI history worth having; superseding it silently also leaves the queue re-proposing the same bump forever. So the contract adopts or repairs it and says which, and reserves the duplicate finding for **somebody else's attempt at the same upgrade** — a colleague's branch, another run's PR — which is the case the item was written for. What the open work *is* decides that, never what supplied the candidate. As round seven found, the rule was first written for *a derived set's own source*, because the bump queue is where the defect was reported, so a candidate from the outdated report whose triage found a bot PR was still removed, while the worker's gate kept it: the two contracts disagreed about the same PR depending on how its candidate had been found.

## Why file count is explicitly demoted

Surface area is the intuitive proxy for effort and it is wrong in both directions, which is worse than being wrong in one.

A framework upgrade importing into 432 modules resolved to a three-line configuration change, because the migration's staged flags had already been enabled — the imports were unchanged API. A package with four direct imports required a new mandatory provider component, a changed session lifecycle, and a test double rebuilt from scratch, because the count measured direct imports and missed the provider layer wrapping them.

The estimate is therefore an opening position to be revised by reading what the APIs actually do, not an input to be trusted. The contract keeps it because it is cheap and better than nothing, and marks it as requiring critical reading because trusting it produced both errors above.

## Why model selection keys on failure mode

The question that predicts required capability is not "how much code" but "if this is wrong, how does it announce itself".

A mechanical rename across many files fails loudly — the build breaks, and a mid-tier model iterating against a compiler converges. A validation rule that loosens produces a passing build, a green suite, and an application that accepts input it should reject. No amount of iteration finds that, because nothing is failing; it requires reasoning about semantics that were never written down.

Hence the split. It also explains the asymmetry rule: over-assignment spends budget, under-assignment ships a defect that the run's own verification declares absent.

## Why escalation to the highest tier is authorized rather than assumed

Across a batch of thirteen it was necessary zero times, and the tier's cost is not proportionate to its marginal benefit on migrations of this shape. Requiring authorization makes the default correct while leaving the escalation available where a case genuinely warrants it.

## Why concurrency is bounded

The naive dispatch is full width, and it is wrong for a reason that is invisible until it happens: agents performing an upgrade each run a test suite, and test suites are the most resource-hungry thing in a repository.

Dispatched at full width, a thirteen-agent batch drove one machine to a load average of 288 with under 200 MB of memory free, and killed a quarter of the run through watchdog timeouts and starvation. The agents were not at fault and their work was not recoverable from the failure.

The same reasoning extends to shared infrastructure: simultaneous container-image builds triggered by a batch of pushes exhausted a build service used by the whole repository, degrading unrelated engineers' work. Staggering costs wall-clock time that is cheaper than the failure.

Concurrency has a second cost that is not about resources at all, found later and from a merged defect rather than a failed run: a batch shares one lockfile. Each agent resolves it against the base as the agent found it, and each merge moves that base under every PR still open — so the first merge is safe and none of the ones after it are, without anything failing to say so. The branch installs, its tests pass, CI is green and the merge is conflict-free, because two upgrades editing different entries of the same lockfile do not conflict; what merges is a resolution the base had already removed.

The lever is partly the same one, which is why the rule sits beside it, and partly not — as round three of that PR established. This layer then defined no merge gate and merged nothing (`README.md` limits autonomous merging to the explicitly gated skills; since Sept 2026 this skill is one, under `auto-merge-dependencies`, and its Merge section occupies the moment for the PRs it merges), so "re-resolve immediately before merging" was an instruction with no owner: the worker ends at handoff, and nothing in either contract occupies the moment the rule names.

What this layer *can* do is the one thing neither the worker nor the merger is positioned to: it sees the whole batch, so it knows when a merge has moved the base under PRs that are still open. So the check is carried rather than held — each agent records the base its lockfile was resolved against, and this run compares that against the current base every supervision pass and at close-out, naming the PRs that have gone stale and redispatching them. The comparison costs one read per PR and it is the only thing between a handoff-time result and a merge that trusts it hours later. `upgrade-npm-dependency`, *Migration and verification*, states the per-agent half and its own expiry.

Staggering survives unchanged, for its original reason.

## Why "green" gates on the required check specifically

The note on why green gates on every required check moved to `rules/ci-and-review-verdicts-notes.md` with the rule (#144).

## Why a cleared minor is dispatched differently from an uncleared one

From round two of the same PR: *Enumerate* keeps minors and patches on the stated grounds that a minor is a common source of breaking changes, and *Dispatch* sent every surviving candidate through `upgrade-npm-dependency` — whose own scope is a major, or a minor that ships breaking changes. A routine patch therefore went through a workflow that did not claim to cover it, and the two documents disagreed about what the worker was for.

Filtering minors out of the batch would have thrown away the reason they are in it. Broadening the worker to every bump would have sent audited-clean patches through a viability gate, a research pass and a characterization phase that have nothing to act on. The resolution is that neither the version distance nor the bucket decides: **unruled-out risk does**, and triage is what rules it out. A cleared candidate has already had the phases performed on it, at the batch level, by the layer that can see the whole set; an uncleared one has not, whatever its version number says. So the cleared ones batch into one routine-bump task and the rest dispatch like majors — and the clearance is reported with its evidence, because it is a triage conclusion and the next run reads it as one.

Round twenty-nine, from a repository-scoped pass rather than a diff review, found the batching decision carries a second consequence nobody had walked: **the routine batch is the one task in the run that executes no named contract.** Everything this section delegates by pointing at `upgrade-npm-dependency` — re-running the in-flight search, reading an adopted PR's current state, re-resolving the lockfile and recording the base, re-checking each candidate's target — reaches that task through nothing. The exclusion itself is right; there is no migration to research. But it was written as though the only thing being excluded were the phase order, when what actually rode on those cross-references was a set of rules about the **dispatch gap**, which apply to a routine bump exactly as they apply to a major.

The sharpest cell is the lockfile. The routine batch is the most exposed task in the run — many candidates, one file, one PR — and it was the only one whose producer contract was inherited rather than stated. So the obligations are now written out to that agent directly. **A cross-reference is a supply mechanism, and it supplies nothing to a task that never invokes the target.** That is the same defect class as the missing operand recorded above, one level up: there the caller failed to send a value the rule reads, here the caller pointed at a document the reader never opens.

The routine target re-check had a second defect of its own, and it is the more transferable one. It was written as "re-check every batched candidate's target immediately before that task lands" — **a moment no layer here occupied**, since this run then merged nothing (it now merges where the repository opted in, and its Merge section occupies the moment for those PRs). The lockfile rule had the same defect and was rewritten to *carry* its check to actors that exist rather than hold it (`upgrade-npm-dependency` NOTES, *Why the lockfile is re-resolved against the base, not against the base as it was*); the re-check is carried the same way.

From round thirty: each of three things the batch agent is told answers a way it went wrong when told only to re-check targets. With no definition of what moves one, it checks the registry and stops the batch on any upstream release. With no disposition for a moved target, it re-triages work that is not its to re-route. With no exception for bot bump PRs, on the one route where nearly every candidate has one, the in-flight search empties the batch it was given.

From the final pre-merge pass: two other rules reached this route late. The superseding closure was deferred in the worker's contract and not on the batch route, and the coupled-siblings rule was stated at some of the batch's removal points and not others, which is why its scope sentence says every removal "on this route" rather than pointing below.

**The general lesson: a list written from the cases a round happened to find cannot show that it is short.** The batch's obligations were first written out as fewer than there were, and everything written to confirm them repeated the short list. Where a rule enumerates, name the property that generates the list, so the next reader can test a new case against it.

## Why supervisors emit only state changes, and only actionable ones

A supervisor that re-emits unchanged state trains its reader to ignore it, which defeats the purpose at exactly the moment something real occurs.

The subtle form of this bug: including a varying value in the compared representation. A check *count* increments as a run progresses, so a PR whose state is unchanged re-reports on every tick. The compared value must contain only what constitutes state.

## Why infrastructure is separated explicitly

The note on why infrastructure is separated explicitly moved to `rules/ci-attribution-notes.md` with the rule (#144).

## Why a changed failure signature is read rather than retried

The note on why a changed failure signature is read rather than retried moved to `rules/ci-attribution-notes.md` with the rule (#144).

## Why declined upgrades are recorded where decisions live

A closed PR's comment thread is not a durable record; the next attempt begins from the same outdated dependency list with no knowledge of why the previous attempt stopped. Where an upgrade is blocked on a licence change, an unresolvable peer, or a scheduling decision, that reasoning belongs in the issue tracker, and the record is more valuable than the PR that produced it.

## Merge

**Why dependency merges have their own opt-in and their own gate (Sept 2026, owner's ruling):** `auto-merge` opens backlog-orchestrator's invariant 12 gate, which is built for a settled wave — a summary, rulings, review rounds — and none of that exists for a Dependabot bump. A repository can reasonably want triage-cleared bumps landing unattended while every feature PR still waits for a person, so the permission is a separate key rather than a second meaning for the first. The gate splits on what changed rather than on the version number: a cleared minor or patch changes no code and has nothing for a reviewer to read, so a review round there spends quota on nothing; any major, and any bump whose upgrade needed application changes, is a code change and gets the same automated review a code change would.

**Why a workflow edit left for the owner holds the merge (#377, pre-PR review):** the pinned job stays green on the old version, so every other condition here can pass without the edit. An approval alone doesn't release it, because the edit still has to be made, and neither does a reply accepting the merge without it, for the reason a stalled round's doesn't (next entry): this gate can't tell the owner's reply from the run's own writes. The owner accepts by merging.

**Why the trigger check and the release read the round's heads (round 2 of the pre-merge audit of #200):** this gate carries a review across mechanical pushes, so a round spans more than one head here under any `ci-mode`; checking only the current head for an existing trigger would buy a carried round a second request with every mechanical push, against `rules/review-trigger.md`, *A stalled round*. **Why a stalled round never merges here (blind audit after the fix):** the owner's choice to merge without one reaches `settle-and-merge`'s gate only once the walkthrough retires the item, and this gate has neither a walkthrough nor an outstanding-`DECISION` condition, nor the run's own write ids in its check-in prompt to tell the owner's reply from its own trigger. Released on a reply here, it would merge an unreviewed PR on the weakest reading of the owner's choice, so the merge is left to the owner.

## Supervise

**Why the override is stated here too (#154):** this run owns the wait, so the wakes of the subscriptions `supervise-prs` armed arrive in this run's loop, carrying the platform's posture — and a CI-failure wake on a bot's bump PR is exactly the event that posture answers with a push. This run dispatches no repair at all, which is the sharpest disagreement with the posture of any caller, so the one line that says so has to be where this loop waits (`rules/platform-pr-posture-notes.md`).

**Why the loop is this run's and `supervise-prs` runs inside it (#144, owner's ruling):** this run acts on every pass — two carried checks return PRs to it, a deferred review falls due once a PR is green, and a stale lockfile needs its own redispatch — so handing the loop to the supervisor would leave it returning after nearly every pass anyway. The wait it arms is bounded by `rules/wake-budget.md`; before the extraction this run's wait on its PRs was not stated at all.

**Why a re-resolution push is passed as a substantive caller push:** it changes what is installed, so it is not identity or ordering, and a review round counts for a later head only where every push since is mechanical. Locking the branch for as long as the re-resolution agent runs is what keeps the supervisor from dispatching onto a branch this run is mutating.

## Close out

**Why the close-out names recovery refs (#292, review round 1):** `swarm`'s lifecycle reports a recovery ref outstanding, or ended but undeletable where the remote refuses the delete, but this skill's close-out lists what it forwards item by item and did not include it, so a `checkpoints/` branch left behind by a refused delete reached nobody. The sweep that added the same row to `backlog-orchestrator`'s closing report found the gap here. One case is listed wrongly for now: a ref that ended by the ancestor check, whose delete was refused, reads as outstanding again once its PR squash-merges and its branch is deleted, because `swarm`'s reachability counts a merged PR's head only by equality (`swarm` NOTES, *Checkpoint compliance*, the gap left open).

**Why the close-out says its verification detail goes in no forge write (the owner's blind protected-rule audit, 2026-12-11, on #292):** the close-out names what verified an ended ref, which is right in a session report and barred in a forge write (protected rule 7). The clause now says the report is the session's, and it lists a `checkpoints/` branch no record of this run matches as held for the owner (`swarm`, *The recovery ref's lifecycle*).

**Why the close-out names ended holds as well as standing ones (#151):** `swarm`, *Blocked workers*, retires a hold's `NEEDS_USER` item once the worker is observed to resume, be released or be redispatched, and records how it ended. This run's merge gate reads no held worker's item, so nothing here waits on one; but a close-out that named only the holds still standing would drop, without trace, a permission the owner granted mid-run — the allowlist entry that stops the next run blocking on the same tool is exactly what the report exists to carry.

## Task: Node and pnpm (owner's request, 2026-11-22)

**Why Node and pnpm leave this skill for the shared rule:** a runtime or package-manager move is not one package's upgrade. It touches `.nvmrc`, `engines`, `packageManager`, the lockfile's format, CI, hosting and the project's cloud environment, and the phases here would miss most of them. The procedure is `rules/node-and-pnpm-upgrades.md`, and its reasoning is in that rule's notes.
