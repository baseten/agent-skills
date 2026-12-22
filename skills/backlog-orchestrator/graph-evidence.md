# backlog-orchestrator — acting on a worker's evidence about the graph

Part of `backlog-orchestrator`'s contract. `SKILL.md`, *Outcomes*, keeps what every result needs — the outcomes, the record of a confirmed dependency, and what every dispatch asks for about coverage — and points here before the run acts on a result that carries more than confirmations, and before a verified edge is retired; `restart-resume.md`, step 2, points here for the same retirement rule. `SKILL.md` also points here from *How a worker's report actually reaches you* (a worker that stopped on a dependency with no PR), *Authored write form* (the late coverage retrofit) and *Settled wave* (a blocker the DAG lacks), and `deep-validation.md` for what a coverage finding is. Its rules assume `SKILL.md` has been read, and `SKILL.md` assumes them wherever it points here. The reasoning is in `NOTES.md`, under *Outcomes* and, for a worker that stopped with no PR, *How a worker's report actually reaches you*.

**Do the graph work before filling further worker slots.** One worker's disagreement is the cheapest evidence available that the graph is wrong; do not discard it because that worker happened to succeed. It adopts findings, never a re-plan: the validated DAG remains the scheduling graph.

## The four dependency outcomes

| outcome | what it says | do |
| --- | --- | --- |
| `BLOCKED` on an unmet dependency | authoritative new information about the graph, not a worker failure: the readiness computation was wrong, most often because the dependency read behind it was silently partial | never redispatch the same issue unchanged. Retry and escalation budgets do not apply: there is no failure to retry |
| `BLOCKED_EXTERNAL` on an unmet dependency | a known wait, not a graph error. *Every* unmet blocker was external: a worker that found an in-scope one beside it returns `BLOCKED` | stop that path without re-deriving the frontier or invalidating a visibility proof over it. A source disagreement reported beside it is still transport evidence, handled as below |
| `NEEDS_USER` on an unverifiable prerequisite | not a graph error and not a failure, and no in-scope blocker was unmet, so do not re-check for one: the worker could not observe the measure that dependency's class requires, typically a release or deploy state outside the repository and tracker | ask the specific question, and supply the answer as dependency context on the redispatch. Do not invalidate a visibility proof over it. See the limits on what an answer clears, below |
| `NEEDS_USER` on an unproven dependency view | the worker could not establish that its blocker list was *complete*, with or without entries in it: your context arrived without a proven read. A list with one blocker in it is a partial list, not a reassuring one | **act on it before dispatching anything else**: invalidate the relationship-visibility proof for that boundary and re-establish it against a case whose answer is known, exactly as for a visibility disagreement, since every sibling judged READY through that read shares the blind spot. Never answer it by re-asserting readiness |

**What an answer about a prerequisite clears.** Only an affirmative answer clears the blocker. Told the release has not happened, the prerequisite is a known unmet blocker, and the redispatch returns `BLOCKED` or `BLOCKED_EXTERNAL` by its authorization membership. An affirmative answer clears only this blocker, not the issue: this outcome can arrive with an out-of-scope blocker still unmet, so read the reported blockers before expecting a redispatch to proceed.

**An unproven view is not the `dependency transport unavailable` case**, where there is no native read at all and completeness is unproven by construction on every issue: that is a condition of the run, recorded once and carried in the dispatch prompt, never a per-issue outcome that stops anything.

## Retiring a verified edge

By provenance, since provenance decides which read can speak to it. **Provenance is where the edge lives now, not where it came from**: an edge recorded as a comment and later made native by `normalize-github-dependencies` takes the first row from then on.

| provenance | what retires it |
|---|---|
| **native-sourced** | a later native read with **proven visibility for that boundary** that no longer returns it, and nothing else is needed. An unproven read does not retire it: absence observed through an unvalidated transport is not evidence of absence |
| **established from a worker's evidence and recorded as an issue comment** | no native read, since none was ever supposed to show it. Classify it as a prose-only edge — establish whether the relationship still holds, `NEEDS_USER` where the issues cannot settle it — **when a run adopts it**, and once per run, never per dispatch attempt |

An edge a worker found only in prose does not arrive here at all; it is classified first (*A visibility disagreement*). Retirement does not retract the observation: it records, dated the same way, that the relationship no longer holds, so a later read finding the edge again is a change rather than a contradiction.

## A coverage finding

A worker that finds a declared dependency satisfied on paper — closed, merged, correctly linked — but the capability it needed absent from the code has found a **coverage** gap. Accept it on the same terms as an unmet blocker. **Before acting on it, read `deep-validation.md`, *Coverage is not visibility***, for what it does and does not invalidate. Then:

- record it durably against both issues like any other established blocker, **file the prerequisite issue**, hold the affected path behind it, and report it in the checkpoint alongside discovered dependency edges;
- treat it as a trigger the preflight should have caught: the escalation rules (`SKILL.md`, *Escalating to deep validation*) did not fire on a node that needed them;
- **the PR shipping against it must not close its issue.** Verify on the returned PR that `create-pr` linked it with `Part of:` and `Blocked by:` rather than `Closes:`. The issue stays open, linked to its prerequisite; a human closes it once the gap is filled;
- **where the finding arrives late**, retrofit an already-open PR by `references/authored-write-form.md`, *Editing a PR body after it is created*: the non-closing form is edited in only where that rule allows, and otherwise the drift is reported with the non-closing replacement body. Where a merge already auto-closed the issue, reopen it; never accept the close.

## An availability disagreement

**Only a visibility disagreement is transport evidence.** An availability disagreement says your base or completion claim was stale, and in either direction and either class it touches no visibility proof. Two things pick the repair: the direction, and **the dependency class the worker reported** — read it rather than assuming a base problem.

| direction | code dependency | non-ancestry dependency |
|---|---|---|
| you asserted satisfied, worker observed otherwise | your base no longer holds — recalculate and restack, and check whether it was wrong when calculated or overtaken since, because a revert or force-push that keeps happening is a different problem from one bad calculation | your completion claim no longer holds — recheck it, or keep waiting; ancestry is irrelevant and no restack fixes it |
| you asserted unmet, worker found it available | your constraint may be obsolete — recheck rather than leaving the issue parked | same: recheck the constraint, do not park indefinitely |

## The worker could not read, and you could

Where the worker's probed transport returns no edges — GitHub with no authenticated `gh` (`validate-backlog`, *GitHub dependency reads depend on where you are running*) — it reports native as **unreadable** and its blocker set as unproven. Nothing was compared, so this is never a visibility disagreement and invalidates no proof. Where a read *was* available, *A visibility disagreement* applies normally, GitHub included.

**In the mixed case — a local orchestrator with an authenticated cross-repo `gh` dispatching cloud workers that have none — the obligation is yours: perform a contemporaneous dependency read yourself before accepting that PR, or hold it.** The worker's prose-only check cannot catch a blocker added between your preflight and its dispatch. Neither the context you already hold nor the worker's report qualifies. This obliges the refresh, **not** a decision about whether to dispatch: that was taken before this worker ran, under the carrying-unproven-completeness rule at the *dispatch* gate, and repeating it here would let the PR through on the stale preflight. Where both sides are in the cloud the limitation is symmetric and this does not apply.

## A worker that stopped with no PR

This is for a worker that stopped **on a dependency** before any PR existed. Where neither its return value nor a message reached this run, all it leaves is the `needs_action` line of its session record. **That line is a pointer, written by the runtime summarizing the turn, not by the worker.** It cannot carry several blockers, so its silence about others is no evidence there are none, and how reliably it keeps the blocker's URL and the worker's credential identity is **untested**. Where it names **any** blocker the worker could see and you could not, your view of that boundary is short, whether or not the named edge was already in your set. Repeating the read under your own credential reproduces the blind spot and looks like confirmation.

Decide in order. **Every step resolves to step 4 when its input is missing**: absent is never treated as matching, as empty or as agreeing, and an unknown credential identity is treated as differing.

1. **Can the blocking edge be identified at all?** If not, go to 4.
2. **Did both sides read the same transport, and is the edge already in this run's dependency set?** Test the transport first: if the worker's credential reached edges yours cannot, **go to 4** whatever the membership answer. Where both read the same transport and the edge is in your set, only its *state* differs — an open PR not in the selected base, a prerequisite incomplete by its own measure, a `BLOCKED_EXTERNAL` that is a known wait. Reconcile that edge's state (*An availability disagreement*) and stop. **Do not invalidate visibility for it.**
3. **If the edge is absent from your set, rule out an intervening change first** (*A visibility disagreement*): re-read now. If it appears, it was added between your readiness computation and the worker's read; reconcile it as an ordinary new dependency. If it does not, it is invisible to your credential or was removed since, and **only a demonstrable removal resolves that** — otherwise go to 4.
4. **The boundary is unproven.** Take the block as disproof of your own view, not a claim to re-check. Establish visibility against a known-true case (`validate-backlog`, *Transport visibility*); where none is available, hold the issue as the *unproven dependency view* kind of `NEEDS_USER`, which holds every sibling dispatched through the same read.

   **Unless the boundary is already classified `dependency transport unavailable`**: no known-true case can exist there. The worker blocked on prose, the only source either of you has, so reconcile the blocker from the issue's own text, and where that cannot identify it, escalate **this issue** as an unverifiable prerequisite — never the boundary, and hold no sibling.

## A visibility disagreement

Some other source named an edge the worker's native read did not return, or your two reads differ. **It is first evidence about the transport, only second about one edge**: adding the single dependency a worker happened to find and re-deriving against the same view leaves every other hidden edge hidden.

**First, compare native read against native read.** Your context is a union: edges from your own native read, plus blockers recorded as issue comments from earlier workers' evidence, which a worker's native read is *supposed* to lack. Apply what follows only to edges your own native read produced, by the provenance you marked on each edge you supplied (`SKILL.md`, *Implementation worker contract*, step 9).

**Then, for a native-sourced edge** — one **you supplied** that the worker's native read lacks, or one **its native read has** that your context omitted — compare the credential identity behind your read with the one the worker reports:

- **Distinct identities** — a mismatch proves a partial view only where the reads are also contemporaneous: an edge added or removed in between makes both credentials correct. Rule that out first — re-read the relationship through both identities, or check the edge's own history — and then invalidate.
- **The same identity** — a subagent worker inheriting this session's credential, the common case — proves nothing on its own: the edge may have changed between the reads, or caller context gone stale. Take the ordinary corroboration path (`validate-backlog`, *Transport visibility*) and treat it as evidence.

The direction says whose view was partial. Yours missing an edge the worker saw means **your** frontier was computed short: recheck it for every issue that shared that read, not only this one. The worker missing an edge you had means its transport is the partial one, and the recovery below applies as written.

**Which recovery applies turns on that boundary's visibility proof** (`SKILL.md`, *Proving a transport can see the graph*).

**Visibility unproven, or the proof invalidated** — treat it as truncation, not as one missing edge. **This presupposes a proof existed to lose; it does not apply to a boundary classified `dependency transport unavailable`**, where none was ever obtainable:

1. adopt the named dependencies **provisionally** — real enough to schedule against, not yet established;
2. invalidate the relationship-visibility proof for that credential, exactly as an authorization error would;
3. **re-establish the proof** before filling further worker slots: a read with proven visibility for the boundary, established against a case whose answer is already known, not merely another read through another credential, which can share the blind spot. You do not know what else is missing;
4. **re-evaluate every provisional edge against the read you just obtained.** Where it proves the boundary and still shows no native edge, that edge moves into the proven case below and is classified before it is kept. No provisional edge is persisted until it survives this step;
5. then re-derive readiness for every issue that shared that view, and re-check calculated bases for anything already dispatched against it.

**Visibility proven for that boundary** — prose naming an edge native metadata does not show is more likely stale text than a hidden edge. Do not auto-adopt it. Classify it: verify whether the relationship still holds, not merely whether the referenced issue is implemented, which is all the worker checked, and surface it as `NEEDS_USER` where the issues themselves cannot settle that. Never persist an unclassified prose edge.

When classifying, check whether `validate-backlog` flagged this edge at the preflight, since it warns on exactly this shape. A preflight warning and a worker's report are two observations of the *same prose*, and establish nothing about whether it holds. They do establish that two native reads lacked the edge, which rules out truncation only where at least one of those reads had **proven visibility for this boundary**: then the question narrows to classification — the native edge was never created, or the prose is stale. Without one, take the validated-read path as normal. **The property the conclusion needs is visibility, proven — never a proxy**: a distinct transport, a distinct credential and a distinct moment each fail as stand-ins.

## Persisting what was established

Run state is a cache (invariant 1), and a restart re-expands the same manifest through the same transport that truncated. Record each **established** blocker — a truncation-case edge that survived step 4, or a classified prose edge confirmed to still hold — where the restart path already looks: a comment on the affected issue naming the blocker by canonical full URL and how it was verified, plus the checkpoint output. Persist nothing merely unclassified. Where dependency-write capability exists and the edge is high-confidence, `normalize-github-dependencies` is what makes it native — invoked explicitly, never as a side effect of this reconciliation.
