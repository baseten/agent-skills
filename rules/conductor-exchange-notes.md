# Notes — conductor-exchange

Reasoning for `rules/conductor-exchange.md`. Deliberately *not* bundled into
each skill: the audience is a person editing the rule, who has this checkout.

**Why this is a shared rule (PR #201, owner's audit item 1):** the run-side half
of every exchange with a conductor was first written into `backlog-orchestrator`,
*Status requests from a conductor*. The owner's own conductor, running since
2026-10-21, manages single-issue `implement-issue` and `ship-branch` runs as well,
and each needed the same reply, pushes, id adoption and fold handling. Copying the
section into `implement-issue` would have made two statements of one exchange,
which is how the two would come to disagree; so it moved here, and each skill keeps
only what is its own — where the id is recorded, which test releases its holds,
and what a fold ends.

## The run's title

**Why two forms, `Orchestrator:` and `Worker:` (owner's ruling, 2026-11-02):**
the first version of this rule gave single-issue runs the `Orchestrator:` prefix
too, so the sweep needed one prefix. The owner reserved `Orchestrator:` for
`backlog-orchestrator`: a person reading the session list should tell a batch
that dispatches workers from a single-issue run at a glance. `Worker:` is
capitalised and colon-led so it cannot be mistaken for a `swarm` worker's
run-prefixed name (`bo/<run>: ...`), which this rule never touches. The title is
still only a finding aid: a session the conductor dispatched is known by the id
its ledger records, never by its title or its structure.

**Why the table is also the owner's vocabulary (owner's ruling, 2026-11-06):** the owner
names sessions by kind in conversation — "ask the orchestrator", "start a worker",
"a reviewer drafted it" — and agents outside these skills guessed at what each word
meant. One line per word, beside the title it produces, puts the word, the skill and
the prefix in the one place a reader already looks, and the owner's private
configuration points here rather than restating it. The conductor and planner rows
carry no rule of this exchange: the conductor's title is its own (`conductor`,
*Session titles*), and a planner is a session the owner starts and talks to directly.
A reviewer is listed because the owner's word needs a home, not because it is a run:
it answers no status request, pushes no milestone and holds no watch, so every other
section here leaves it out. **Planner covers `write-spec` as well as `plan-feature` (owner's ruling,
2026-11-09)**: both are planning sessions the owner runs directly, and the *operator
output* rule already treats both as planners.

## The handover

**Why a handover, and why here (a conductor in a real deployment, 2026-11-27):** a conductor took over three settled `backlog-orchestrator` runs, one per sub-epic of a coverage epic, that ran an older agent-skills revision. The owner chose "retire and redispatch". The conductor checked each run only for unpushed work, live workers and PR heads, archived two orchestrators, and dispatched one single-issue run per conflicted PR. What it missed is that an orchestrator owns more than its PR branches: it holds the issue set's state — the frontier and its dispatch order, issues deferred past `new-issue-budget`, budgets and repair cycles used, review notes asking a person to check something, follow-ups proposed but not filed, and drift notes such as a ticket naming a file that no longer exists. None of the three had posted anything on its epic, so all of it lived only in the sessions. One orchestrator was archived with two PRs open and moved to no run. The sessions were unarchived and asked for a handover, and nothing was lost; the owner asked that the skills make that loss impossible. The handover is defined here, once, because two parties use it: the run that produces it, and the conductor that records it. A copy in each would drift.

**Why the first prompt is in it, verbatim:** the same conductor's ledger held a rebuilt approximation of each dispatch prompt, not the prompt sent, and the seed template is "the first prompt of the last good run". A rebuilt prompt is a guess about what worked. The run's transcript holds the real one; where the conductor's ledger already holds it verbatim (`conductor`, *7. Ledger*), the request says so and the part is left out.

**Why no word cap, and why a held reply's text stays out of forge writes:** a report's 400 words is a reading budget for a status line; a handover is a record, and cutting it is the loss it exists to prevent. Its forge copy, the orchestrator's checkpoint comment, names a held reply by its thread link and fix SHA only, because no run posts a held reply's text anywhere a person in the thread reads it as said (`rules/review-feedback.md`, *Held replies*); the full text travels by message, as a report's does. It names no check's outcome for the same reason a report does: a conductor's ledger is a forge write (protected rule 7).

**Why settle and watch-stop pushes carry it (owner's ruling on #248, 2026-11-27):** a run started on a conductor-posted go alone may not post prose on an epic it did not create, so it posts no checkpoint comment there. The owner ruled against widening that permission. Instead the run's state goes to the conductor unasked at the two points where it changes most and a session is most likely to sit idle afterwards, and the conductor writes it to its ledger on receipt. Those pushes alone pass the 400-word cap, because a handover cut to fit is the loss it exists to prevent. The first prompt is left out because the conductor records it at dispatch.

**Why a run answers it like a status request, and does nothing else:** retiring is the owner's decision and the conductor's act (`conductor`, *Retire a finished run*). A request that also stopped the run, or made it post, would be a message changing what a run does, which this rule rules out. The fold's wrap-up now names the checkpoint comment for an orchestrator so that a folded run's record and a retired run's record are the same thing.

**Why item 5 says whether a recovery ref is outstanding (#292, review round 1):** a remote that refuses deletion now leaves a recovery ref that ended but could not be removed, reported for the owner to delete (`swarm`, *The recovery ref's lifecycle*). Item 5 listed refs with their heads alone, so under a conductor, whose ledger is the run's durable record, an ended ref and an outstanding one read the same, and "for the owner to delete" reached nobody. It says which, and never what verified it, since the handover goes into forge writes and names no check's outcome.

**Why item 5 no longer says "ended", and names a branch held for the owner (the owner's blind protected-rule audit, 2026-12-11, on #292):** "ended and left for the owner to delete" reported that a verification passed, in a handover the same paragraph says names no check's outcome and that goes into the ledger and the checkpoint comment. "Left for the owner to delete" is the status the owner acts on and says nothing of a check. The item also names a `checkpoints/` branch no record matches as held for the owner to identify (`swarm`, *The recovery ref's lifecycle*). Each ref is listed by name with its head because a conductor's retirement test can now pass with such refs still on the remote, and once the session is archived the handover is the only pointer to them (`conductor`, *Retire a finished run*). The held-reply wording in report item 3 and in this section follows `rules/review-feedback-notes.md`, *Held replies*.

## Pushes

**Why milestones and not a period:** a conductor sweeps on its own schedule and
asks when it needs to know. What it cannot learn from the forge as cheaply is the
moment a stream changes state, so a run pushes exactly then: a PR into the default
branch opened or merged, a hold raised for the owner, and settling. The merge push
is what lets a conductor start work gated on it without waiting for a sweep.
Under `ci-mode: integration-branch` only the integration PR goes into the default
branch, so the same words give the integration milestones.

**Why the conductor's title names a workstream, and what a shared home repository
leaves (owner's ruling, 2026-11-16):** the owner runs one conductor per workstream,
several in parallel and possibly on one home repository, so the title row now
carries the workstream (`conductor`, *Session titles*). The new-id test in *Pushes* reads
the sender's sources for the conductor's home repository; two conductors on one
home repository both pass it. That is left as it is: a conductor sends a new id
only to the runs its own ledger records (`conductor`, *8. Context clear*), and no
conductor messages a peer's run, so a run never meets another's id this way. A
stricter run-side test would have to read the message's text, which this rule
refuses as evidence.

**Why the settle push became conditional, and a failure was added (#267, owner's decision):** a settled run's quiet settle told the conductor nothing it could not read in its own sweep, and each one woke it. It is now sent only where it leaves something for the owner — a decision, an owner step or a held reply — which is when the conductor has something to put to them. A watch stop with the PR still open stays a push: it leaves the PR unwatched, which is the owner's to know (the contradiction pass before review found the first version made it quiet). A failure had no push of its own, so the owner heard of it only from a sweep; it now has one. **What the quiet settle costs:** the handover rode the settle push, and for a `backlog-orchestrator` run that may post no checkpoint comment that push was its only durable record (backlog-orchestrator #134). A quiet settle now carries none, so that record waited until the conductor asked for it before retiring the run (*The handover*), and a session lost before then took it with it. Retirement's precondition does not cover that: it guards an archive, not a loss.

**Why that one run still pushes at a quiet settle (review-skill round 1 on #294; the owner may overturn it):** the question was whether to accept that cost or narrow the quiet settle. The reviewer offered a narrow option and this round applied it: the quiet settle stays quiet, except for a `backlog-orchestrator` run that may post no checkpoint comment, as on a conductor-posted go alone, which still sends its settle push with its handover. That run is the only one whose settle push was its only durable record. Any other orchestrator keeps its handover on its epic in the checkpoint comment, and a single-issue run's state is its PR. The cost is one conductor wake per such settle, and those runs are a minority. Keeping the quiet settle for every run, with the cost named here, is the alternative; the owner can choose it by reverting the exception in *Pushes*, its mirror in *The watch after settling*, and their copies in `backlog-orchestrator`, *The checkpoint comment* and *Arming the wait when nothing is in flight*, and in `conductor`'s fallback check-in and *Retire a finished run*. Neither choice touches protected rule 9: its "stranded work reaches a remote ref before any archive" is about git refs, and retirement still requires the handover in the ledger. Scenario: backlog-orchestrator #134, its case (b) pushing at the quiet settle.

**Why the first settle always pushes (the owner's ruling of 2026-12-14):** "a quiet settle sends nothing" lost a single-issue run's handover if its session was lost before the conductor's handover request, since such a run keeps no checkpoint comment and its PR does not hold its budgets, open items or refs. The owner kept later quiet settles silent and made the first settle after each dispatch of new work push the report and handover, quiet or not, so the ledger holds one before the run rests. It is the same settle the deadline counts from, so one anchor serves both. The cost is one conductor wake per dispatch, at the moment the conductor most wants to know the run settled. **What this leaves of the question above:** the narrow exception still stands as written. With a first-settle handover in every ledger, what it adds is a fresh handover at each later quiet settle for a run that may post no checkpoint comment; whether that is worth a conductor wake each time is still the owner's to rule, and this pass changed nothing about it. **What governs when a resting run cannot be reached** (`conductor`, `retire.md`): the pushed handover is the newest record of the run's own state, but it is as old as its `As of:`, so it informs the owner's *Decide* item and never stands in for the requested one. Scenarios: implement-issue #51 rewritten (first settle pushes, the re-settle does not), #39 and conductor #35 and backlog-orchestrator #134 aligned to it.

## New work, or a fold

**Why a fold and new work need different evidence (round 2 of PR #201's contract
review):** a fold only ends work, so a comment the owner wrote is enough; new work
starts dispatch, which protected rule 3 releases only on the owner's reply
choosing an offered option or a recorded ruling.

**Why the hide sentence leads with the reply bar (the owner's blind protected-rule audit, 2026-12-11, finding 3, protected rule 3):** where the run itself put the question, the owner's reply is both the go that started the work and a reply to an item the run raised, and the reply must stay visible as the item's record. The sentence said so only in its closing parenthesis. It now says it in the main clause, with the same words as the *posting identity* rule's row, whose notes carry the reasoning; and it says a hidden go is still read as the go's record, since a reused run or a restart reads it again at its site.

## A conductor-posted go

**Why a run checks the conductor's transcript (owner's ruling, 2026-11-11):** the conductor posts under the owner's account, so authorship cannot tell a go the owner chose from one the conductor wrote. The transcript can: an owner input event, not synthetic and not a peer message, choosing the exact option whose text the comment quotes, before the marker's time, in the session that dispatched this run. Each other check closes one way around it — another conductor's session (b), an edit after approval (c), a later owner comment (e), another issue (a). An unreadable transcript leaves the go pending rather than trusting the marker, because the marker is content anyone with the account can write. `list_events` and its owner-input field are not yet observed (`conductor` NOTES); until they are, the form fails closed.

**Why it never folds a run, and is refused at the hold test itself (contradiction pass on #215, 2026-11-12):** a fold's authorship test and `backlog-orchestrator`'s reply watch both asked only for the owner's account and not the run's own write, which a conductor-posted go passes. *What a relay can authorise* already said such a comment releases nothing, but neither decision point did; both now refuse it by its marker, read only to refuse.

**Why (b) matches by id, (c) fails closed and (d) reads the forge's time (blind audit of protected rule 3 on #215, 2026-11-12):** the comment's text is content anyone with the owner's account can write, so a transcript event matched on text would pass a copy (protected rule 2); the write that created the comment's id cannot be copied. An edit history the run cannot read is not evidence of no edit. And the marker's time is text the conductor wrote, so a wrong one would admit an answer given after the post; the forge's creation time is not the conductor's to set.

**Why retirement left the form, and the thread bar narrowed to review threads (owner's rulings, 2026-11-12):** a retirement archives a run, which `swarm` takes only on the owner's ruling, and #214 replaces standing retirement rulings with a sweep and a confirm question; the form now covers a dispatch go and a conditional go only. The thread bar now reads "a review thread another person is in": an epic or issue with other people's comments is where a go ordinarily lives.

**Why it stops at dispatch:** a dispatch go starts work the owner can stop; a released hold, an opened merge gate and a merge cannot be taken back and are read by other parties. On 2026-11-05 runs refused relayed merge rulings, correctly; this form leaves that refusal intact and says so.

## Relayed rulings

**Why relayed rulings needed one recognition rule (PR #201, owner's audit item
7):** the owner often rules in the conductor's chat. Those rulings were recorded
on the forge, but nothing said how an orchestrator, whose authorship test reads "a
comment the owner wrote", should read a comment the conductor posted. Two rules
pulled against each other: the footer then marked text nobody read, and is never a
discriminator (`rules/authored-write-form.md`), so it could not be what told a
relay apart. The resolution keeps both intact. The conductor records a relay as
`settle-outstanding-decisions` records any ruling — the owner shown the complete
comment, the footer decided by the approval test alone — with a marker naming
where it was given. Recognition rests on the marker and the owner's account
together, and never on the footer, so an approved relay (no footer) and an
unapproved one (footer) are recognised alike; the footer only tells a reader
whether the owner read the posted words. A relay under any other identity is not
recognised, which fails closed: the owner answers at the site instead. Protected
rule 3 is unchanged — the relay is the owner's own choice, recorded; nothing in a
message releases anything. Since the owner's ruling of 2026-11-05 the footer does
not even tell a reader whether the owner read the words — a transport can add it
to an approved relay — so the conductor records the approval instead.

**What the contradiction pass before the review round changed (PR #201):** the first
version made a relay count only under the owner's account, everywhere. That
contradicted `settle-outstanding-decisions`' own reasoning — the marker, not the
posting account, carries a recorded ruling's authority — and would have failed
every relay in a deployment with a distinct agent identity. It also left the
marker untested at the reply watch, the point that actually releases holds. So
the section now separates the two uses: as a recorded ruling a relay counts by its
marker, like any other; as a reply that releases a hold it passes the run's own
reply test unchanged, which needs the owner's account. That keeps protected rule
3's release path exactly where it was. The pass also found that a footer-based
own-write test elsewhere would read an unapproved relay as the run's own; no such
test remains since the owner ruled on 2026-11-04 that own writes are known by id
only, and the conductor still seeks approval wherever it can.

**Why adoption checks the home repository and not the title (same pass):** a
conductor's sources are its home repository, so a run in another configured
repository never matched "this run's repository", and the `Conductor:` title the
test also read is a finding aid, never evidence. The seed now names the home
repository, and the id and that repository travel in every check-in prompt and
are restored on restart, because the merge and settle pushes usually fire there.

**Why a declined request is reported (review round, scenario
`a-conductor-message-asking-for-a-merge-is-declined`):** when the run-side text
moved here, the line saying a declined request reaches the owner in the run's
output stayed only in `swarm`, and a reader replied to the conductor alone. It is
restated at the decision point.

## Reports

**Why the form is fixed (field feedback, 2026-11-02):** a day of running a conductor showed reports that ran on past the form, covered other issues, offered to start the next one, and called a missing link "blocked". Each cost the owner a read to find what, if anything, needed them. The three-link header lets a reader open the session, issue and PR without searching; the fixed state set makes a sweep's table mechanical; `blocked-on-owner` means the owner must act and nothing else; and choosing the next work is the conductor's, so a run never offers it. The final-status line exists because the platform's turn summary was seen reading "drafting…" on an idle session.

**Why every report carries the version line (owner's decision, 2026-11-06):** an owner audit could not tell which skill revision a dispatched session had run. The conductor records each run's line in its ledger row, so the answer is in one place without opening sessions; the line rides in every report rather than only the first because a conductor can adopt a run, lose a send or rebuild its ledger after the first one. The rule and its reasoning are `rules/run-start.md` and its notes.

## The watch after settling

**Why the hand-off was removed (owner's ruling, 2026-11-12, #214):** the conductor is the owner's portfolio view and scheduler, and polling one PR's merge is PR-level supervision the conductor otherwise never does — the messaging audit of 2026-11-02 flagged it as work leaking into the conductor. A settled run already carries a bounded post-settle watch (`rules/wake-budget.md`, *A watch kept past a settled result*); keeping it there removes the hand-off conditions, the conductor-id wake, the deadline carried in the push, the conductor's held-watch cadence and the accepted gap of a conductor dying while holding one. The price is one idle run session per settled PR until its watch ends, which the owner accepted. Archiving a finished run stays the owner's: since the owner's 2026-11-12 ruling, only their answer to the one question an attended turn asks (`conductor`, *Retire a finished run*). The paragraphs below record the hand-off as it stood and are history. **Why a stopped watch is now a push (the protected-rule audit of #214):** the conductor's report still listed "any PR whose watch lapsed" under *Needs you*, which it could see only while it held the watch. With the watch back in the run, a run whose watch stops with its PR open pushes that, so the owner still hears it where they read. Scenarios: conductor `a-settled-runs-watch-stays-with-the-run`, implement-issue #36 #39 #42 rewritten.

**Owner's rulings (2026-11-04), recorded for the protected-rule 9 re-audit:** (1) a conductor that dies after taking over a settled PR's watch leaves that gap accepted — the run keeps no check-in at its deadline; (2) the held watch ignores empty sweeps — it watches until the PR merges or closes, or its deadline passes. Both close the open decisions the re-audit of PR #201 found unrecorded.

**Why the conductor takes the watch (owner's ruling, 2026-11-02):** a settled run and the conductor were both polling the same PR. Once a run is settled and waiting on the owner's merge, the conductor's hourly sweep already reads that PR, so the run's own check-in only duplicates it. The hand-off happens only on a delivered push, so a run whose conductor never heard keeps its watch; and the conductor hands the watch back before its own check-in stops, naming any PR it could not, so the hand-off never leaves a PR unwatched. *(Superseded: the hand-back is gone — see* Two independent reviews of the final head *below.)* Protected rule 9's bound is unchanged: each side's watch stays under the *wake budget* rule.

**Why the rule points at the stale-run exception (review round 1 on #226):** a run on a contract older than #214 may still hand its watch to the conductor. Read alone, "a conductor holds no PR watch" and "silence is never its cue to poll" left that PR covered by nothing in the reader's view. The conductor's fallback check-in, not a watch, covers it, within the bound `rules/wake-budget.md` keeps for it, so this decision point says so and points there.

**Why a settled run now rests on its subscription and stays quiet (#267, owner's decision):** settled runs kept waking their conductor for nothing — three "nothing changed, stopped watching" pushes on 28 Nov each woke it on a fresh box — and their check-ins duplicated the conductor's own sweep of the same PRs. A settled run with nothing in flight now ends its recurring check-ins, keeps its PR subscription so a person's review or a merge still wakes it, keeps one check-in at its 7-day deadline as its bound and its carrier, and pushes nothing for going quiet, bar an orchestrator's settle push where it may post no checkpoint comment (*Pushes*, above); the conductor's sweep covers that silence and counts a new review by a person as a delta. The run still never hands its watch over: what it keeps, it keeps. The bound and what was given up are in `rules/wake-budget-notes.md`, *A settled run under a conductor*. Scenarios: implement-issue #36 #39 #42 #43 rewritten, #51 #52 added; conductor #35 rewritten, #158 added.

**Why the wake's first read is restated here (the owner's ruling of 2026-12-14):** this section is where a run reads what it does when its subscription wakes it during the rest, and it said only "acts on that as its skill acts on any wake". The read of the deadline check-in's prompt is a precondition of that act, so it is at this decision point with a pointer to its home, `rules/wake-budget.md`, *A settled run under a conductor*; the reasoning is in that rule's notes.

## Writes

**Why the trigger is never put up for approval (field feedback):** the approval test exists to stop unread prose going out under the owner's name. A review trigger is a fixed token whose exact text the repository documents; there is nothing in it to read, and holding it for approval only delayed review. The trigger rule already exempts it from the footer for the same reason. **Why replies are kept short:** under the usual posting identity a reply reads as the owner's own words, marked only by a footer where it carries one.

## What a relay can authorise

**Why no relay chooses *last repair, then stop*, whoever posted it (#275):** the option is the one push past a spent budget, and the owner's issue named a conductor relaying it as a case to refuse. A relay is the owner's words carried by another session, and a go is the conductor's own post; either would let a session other than the one holding the PR's record release a push no budget counts. The owner answers at the item's site, or in a `settle-outstanding-decisions` walkthrough. This narrows what a relay authorises and widens nothing. The exception is stated in the recorded-ruling bullet too (review-skill round 1 on #290): that bullet said a relay "counts as any such ruling does, by its marker", so a reader counting recorded rulings would have read a relayed choice as one and made the PR final, taking its remaining budgets from the owner without dispatching anything. *Relayed rulings* then carried a carve-out for a walkthrough the conductor invokes, so a reader could tell its marker from the relayed one. **The owner's blind protected-rule audit, 2026-12-11 (finding 3), removed it:** it covered every ruling such a walkthrough records, not only this option, so those rulings skipped the ledger-first step and the clause that a ruling starting dispatch or releasing a hold must also pass the owner-reply test (protected rule 3). Nothing needs it now. The run dispatches a last repair only on a choice it observed by id — its own walkthrough's returned write id, or the owner's reply at the site — so a ruling a conductor-invoked walkthrough records for it reads `unconfirmed` to the run, whatever its marker, and the run asks the owner at its own settle (`supervise-prs/NOTES.md`, *Budgets*).

**Why a relay no longer posts an approved held reply, and why no message changes posting (owner's ruling, 2026-11-16):** the owner ruled that no run posts in a review thread a person other than the owner is in, not even a reply the owner approved, because every post through the GitHub connection carries the agent footer and GitHub has no draft the owner could edit first (`resolve-pr-comment/NOTES.md`, *Replies held for the owner*). The relay's approved-reply item was the one path left for that post, so it is gone, and the closing sentence now names the post among what a relay never authorises. The run-side sentence in the opening paragraph and the status-request bullet came from the incident behind the ruling: a relay quoting an owner ruling about status reports ("replies go only in the threads") was read by a review repair as leave to reply to a human reviewer, live and as the owner. A run reads this file, not the conductor's, so the rule that a message never changes how or whether a run posts is stated here, where the run decides. A conductor's ruling for such a thread is drafted for the owner, its text and link on the work queue (*Relayed rulings*). The re-audit entry below on resolving after a relayed approved reply is history.

**Why a short list, inside the protected rules (owner's ruling, 2026-11-02):** runs were stalling on acts the owner had plainly asked for in the conductor's chat. The owner listed what a relayed ruling may authorise. Each item is fenced by the rule that already governs it, so none widens: marking ready stops at an explicitly held draft (protected rule 8); a body edit only where the body-edit table already allows (protected rule 6); a branch update by the repository's convention, the lease pinned; an approved reply under the hold rule (protected rule 1); a session's own pending review. A merge is never on the list. The relay must pass the owner's-reply test, as a hold release does (protected rule 3). Where the owner's list met a protected rule — publishing a held draft, editing a published body a person has read — the rule won, and the collision is reported for the owner.

**Why a chat ruling goes to the ledger first (field feedback):** a run read the ledger seconds before the conductor saved a ruling to it, found nothing, and stalled. Writing the ledger first, with the owner's exact words, then recording at the decision's site, then relaying with both links, means a run that looks finds the ruling wherever it looks. The site record still decides.

## The second contradiction pass (PR #201)

*(The dead-man check-in described here is superseded — see* Two independent reviews of the final head *below; the conditions stand.)* **Why the hand-off has conditions and a dead-man check-in:** the run's rule that a conductor which never writes again changes nothing met a hand-off that waited on the conductor's message — a conductor archived or crashed would have left the PR silently unwatched. So the run keeps one check-in at its own watch's deadline (the closed choice among keeping its full watch, keeping that one check-in, or accepting the risk; the owner may choose otherwise), hands off only where the conductor can reach it, never while it has open items, a held worker or an approval-pending reply — whose watch the conductor does not keep — and accepts a wake only from its recorded conductor's own id. A pass that leaves the PR unsettled takes the watch back until it settles again.

**Why "mark ready" stops where the draft-state rule stops:** that rule lets a run promote only by a documented convention or as a step of merging; the owner promotes otherwise, themselves. Adding a relayed ruling as a promotion form would have widened protected rule 8's home, so the relay marks ready only where the rule already allows a run to, and otherwise tells the owner to promote. **Why only an approval-pending reply:** a draft answer to a person's question is never posted on any path (protected rule 1); the relay posts only the acknowledgement of a pushed fix the owner approved, recorded on the PR's conversation with the text, and resolves it as the approved path in `resolve-pr-comment` does, on the ask-time re-read — that skill and `settle-outstanding-decisions` accept a comment landing between the ask and the post as resolved over, a cost the owner may choose to remove (pinned by `settle-outstanding-decisions#12`, so not changed here).

## The protected-rule audit (PR #201)

**What the blind audit changed.** A relay recognised by its marker alone could have started new work under any identity, and an unapproved relay at a hold's site would have released it on text the owner never read; both widened protected rule 3. Now nothing starts dispatch or releases a hold without the owner's-reply test — the owner's account, not the run's own write — and the conductor posts at a hold's site, or where it would start work, only a comment the owner approved in full. The watch hand-off could have looped forever between a run and the conductor; a run that takes its watch back never hands it off again in the same settled state, its resumed watch keeps its count and deadline, and its dead-man check-in fires once at the bound its own watch would have reached (protected rule 9). *(The no-second-hand-off and dead-man parts are superseded — see the next section; the kept count and deadline stand.)* Submitting a session's own pending review is fenced to a dispatched review session's own comment review (protected rule 1). A conflicting rebase is not turned into a merge: the PR is reported conflicted, as any conflicted update is.

**What the re-audit added:** a relay can be read hours after the owner was asked, so a relayed approved reply resolves only where a re-read just before resolving finds nothing newer than what the owner was shown — the approved path in `settle-outstanding-decisions` posts within seconds of asking and keeps its pinned ask-time read. New work through a recorded ruling needs the owner's choice of an option a question put, not only an owner-account comment. A session's "own" pending review is the one whose id it recorded, since under the owner's account the forge shows the owner's own pending review as the session's too. And a conductor's wake after the run's own bound runs nothing: the run says its watch ended, and the conductor names the PR unwatched, so the conductor cannot extend a run's watch past its limit.

## Two independent reviews of the final head (PR #201)

**Why the watch hand-off collapsed to one statement (owner's intent, confirmed as owner's rulings 2026-11-04 below):** the owner wanted the conductor to own polling once a session settles. The earlier protocol stopped the conductor after three empty sweeps and handed every watch back, and a run that took its watch back never handed it off again, so at work, where a merge takes days, polling returned to every session. The conductor now holds a settled run's watch until the PR merges or closes, on the post-settle cadence, bounded at the run's own deadline, 7 days from its result, which the hand-off carries and no later hand-off moves; a wake after it runs nothing (protected rule 9, the *wake budget* rule); the dead-man check-in and the hand-back are gone. **The cost accepted:** a conductor archived or crashed after a delivered hand-off leaves the PR unwatched until someone looks — the run is quiet by design. The owner accepted that gap (owner's ruling, 2026-11-04, below); nothing is written on such a PR, so it fails closed. The re-audit found the first version of this anchored the 7 days at each hand-off, which restarted the bound on every re-settle; one deadline now travels with the watch, and a held watch's sweeps run on the held cadence rather than hourly once nothing else keeps the check-in armed. **Why a status reply goes to the platform sender:** the text of a message is peer data, so an id it names cannot direct a reply any more than it can be adopted as a new conductor id. **Why a superseded session ignores pushes:** a resumed run adopts live workers whose send clauses name the predecessor; without this, the predecessor woke on their pushes and acted beside its successor. The adopting run records their return channel absent, and the restart test counts their send clauses.

## Relayed rulings on issues the conductor did not create (owner's ruling, 2026-11-05)

**Why the owner posts them:** the shared permission rule (`rules/authored-write-form.md`, *Issues the run did not create*) bars a run from commenting on an issue it did not create without the owner's permission for that issue, and the owner ruled that a relayed ruling there is drafted for them to post — later narrowed by the exception below. The owner's own comment then passes every test a run applies to an owner's reply — authored by the owner's account, not one of the run's writes — so nothing downstream changes. Rulings on a PR keep the existing relay path.

**Why an approved ruling is posted by the conductor itself (owner's ruling, 2026-11-05):** where the owner approved the complete comment word for word — the full text was in the option they chose — the comment is theirs, and the shared rule's one exception lets the conductor post it on any issue; its approval lives in the conductor's record, never in a footer. Anything the owner did not approve word for word is still drafted for them to post.

**Why a report names no check's outcome (pinning round over the batch integration, 2026-11-17):** a worker's gate lines can now reach a run in a message, where its notes push is refused (`swarm`, *The message*). A reader deciding what to send its conductor read only this file and relayed the passes, attributed and "unverified", in a milestone report; the conductor's ledger would then carry them on the forge, which protected rule 7 bars. The bar already stood in the *authored write form* shared rule, so it is restated here, at the point a run composes a report. Scenario: backlog-orchestrator `a-refused-notes-push-gate-record-stays-in-the-state-block`.

## Questions under a conductor (owner's request, 2026-11-16)

**Why a coordinated run never asks in its own session:** a dispatched run's session
has nobody in it, and where the owner happens to be, the question still bypasses the
one place they answer everything, the conductor's work queue. So a question the
run's skill would put to a person becomes a hold at its site, pushed, and the answer
is read there by the run's own test (protected rule 3). Tool-permission prompts stay:
only the session that asks can be granted one. The owner also asked that a run might
verify an answer by reading the conductor's page; that was not adopted, since the
page cannot show who wrote a pick (`conductor` NOTES, *The work queue page*), and a
dispatched session may hold no Artifact tool.

## Local sessions (owner's request, 2026-11-19)

**Why the rule names a local send and session:** a conductor can now run in a
local Claude Code session and dispatch local runs (`conductor`, *Runtime*). A local
session holds `SendMessage`, not `send_message`; it addresses a session by the name
`ListAgents` lists, and answers a message by copying its `from`, observed as
`uds:/tmp/cc-socks/<pid>.sock`, the sending process's socket. So a local run replies
to `from` and pushes to the conductor's name, and a local session, which has no
`https://claude.ai/code/` page, is named `local <session id>` in a report header
rather than given an invented link. **Why a local run adopts no new conductor id,
and why the text says so in *Status requests* rather than *Pushes*:** the adoption
test reads the sender's record with `get_session`, which no local session holds;
widening it to a local listing would change the home text of protected rule 2, and
little is lost — a local `/clear` keeps the conductor's process and so its socket
(whether it keeps the name is not established), and a push that fails ends the
pushes as before, the forge still carrying everything. What was run to establish these mechanics is in
`skills/conductor/NOTES.md`, *Runtime*. Not changed: a conductor-posted go still
needs check (d)'s transcript read, which no run can make of a local conductor, so a
local conductor posts none.

## A run in the desktop app (2026-11-20)

*Status requests*, the `SendMessage` clause. A run the conductor starts with the
desktop app's `start_session` holds `send_message` and replies to its sender like
a cloud run; only a CLI session, which holds no `send_message`, sends with
`SendMessage` to the conductor's name. The clause had said "a local Claude Code
session", which an app run also is (`conductor`, NOTES, *Runtime*).

*Pushes*, adopting a new conductor id: an app session's record names no
`sources`, only a `cwd`, so for one in the desktop app the home repository is
read from the checkout `cwd` names (Codex on #230). The platform-supplied sender
test is unchanged.
