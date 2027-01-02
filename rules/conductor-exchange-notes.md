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
*Session titles*), and a planner is a session the owner talks to directly, started by them
or, since the owner's ruling of 28 November (#272), by a conductor on their go.
A reviewer is listed because the owner's word needs a home, not because it is a run:
it answers no status request, pushes no milestone and holds no watch, so every other
section here leaves it out. **Planner covers `write-spec` as well as `plan-feature` (owner's ruling,
2026-11-09)**: both are planning sessions the owner answers directly, and the *operator
output* rule already treats both as planners.

## The handover

**Why it names what an unfinished repair pass bars (#378):** a replacement run counts the handover's usage, and a pass that pushed nothing spent none, so it would have repeated the same failed repair. It names the work only, since the handover is written to a ledger or a comment, where no check's outcome goes.

**Why it names each PR's `last repair` (#426, 2027-01-02):** a last repair that pushed nothing leaves no trailer, so only the run's record shows it. The handover carried the usage and the barred work and not this, so a replacement run could have repaired a PR the owner made final. It wasn't known to have happened. The state and its id are named and the pass's result isn't, for the reason below. *Pushes* lost two clauses that *The handover* or these notes already hold: that the handover has no word cap, and what a lost session takes with it.

**Why a handover, and why here (a conductor in a real deployment, 2026-11-27):** a conductor took over three settled `backlog-orchestrator` runs, one per sub-epic of a coverage epic, that ran an older agent-skills revision. The owner chose "retire and redispatch". The conductor checked each run only for unpushed work, live workers and PR heads, archived two orchestrators, and dispatched one single-issue run per conflicted PR. What it missed is that an orchestrator owns more than its PR branches: it holds the issue set's state — the frontier and its dispatch order, issues deferred past `new-issue-budget`, budgets and repair cycles used, review notes asking a person to check something, follow-ups proposed but not filed, and drift notes such as a ticket naming a file that no longer exists. None of the three had posted anything on its epic, so all of it lived only in the sessions. One orchestrator was archived with two PRs open and moved to no run. The sessions were unarchived and asked for a handover, and nothing was lost; the owner asked that the skills make that loss impossible. The handover is defined here, once, because two parties use it: the run that produces it, and the conductor that records it. A copy in each would drift.

**Why the first prompt is in it, verbatim:** the same conductor's ledger held a rebuilt approximation of each dispatch prompt, not the prompt sent, and the seed template is "the first prompt of the last good run". A rebuilt prompt is a guess about what worked. The run's transcript holds the real one; where the conductor's ledger already holds it verbatim (`conductor`, *7. Ledger*), the request says so and the part is left out.

**Why no word cap, and why a held reply's text stays out of forge writes:** a report's 400 words is a reading budget for a status line; a handover is a record, and cutting it is the loss it exists to prevent. Its forge copy, the orchestrator's checkpoint comment, names a held reply by its thread link and fix SHA only, because no run posts a held reply's text anywhere a person in the thread reads it as said (`rules/review-feedback.md`, *Held replies*); the full text travels by message, as a report's does. It names no check's outcome for the same reason a report does: a conductor's ledger is a forge write (protected rule 7).

**Why settle and watch-stop pushes carry it (owner's ruling on #248, 2026-11-27):** a run started on a conductor's go alone may not post prose on an epic it did not create, so it posts no checkpoint comment there. The owner ruled against widening that permission. Instead the run's state goes to the conductor unasked at the two points where it changes most and a session is most likely to sit idle afterwards, and the conductor writes it to its ledger on receipt. Those pushes alone pass the 400-word cap, because a handover cut to fit is the loss it exists to prevent. The first prompt is left out because the conductor records it at dispatch.

**Why a run answers it like a status request, and does nothing else:** retiring is the owner's decision and the conductor's act (`conductor`, *Retire a finished run*). A request that also stopped the run, or made it post, would be a message changing what a run does, which this rule rules out. The fold's wrap-up now names the checkpoint comment for an orchestrator so that a folded run's record and a retired run's record are the same thing.

**Why item 5 says whether a recovery ref is outstanding (#292, review round 1):** a remote that refuses deletion now leaves a recovery ref that ended but could not be removed, reported for the owner to delete (`swarm`, *The recovery ref's lifecycle*). Item 5 listed refs with their heads alone, so under a conductor, whose ledger is the run's durable record, an ended ref and an outstanding one read the same, and "for the owner to delete" reached nobody. It says which, and never what verified it, since the handover goes into forge writes and names no check's outcome.

**Why item 5 no longer says "ended", and names a branch held for the owner (the owner's blind protected-rule audit, 2026-12-11, on #292):** "ended and left for the owner to delete" reported that a verification passed, in a handover the same paragraph says names no check's outcome and that goes into the ledger and the checkpoint comment. "Left for the owner to delete" is the status the owner acts on and says nothing of a check. The item also names a `checkpoints/` branch no record matches as held for the owner to identify (`swarm`, *The recovery ref's lifecycle*). Each ref is listed by name with its head because a conductor's retirement test can now pass with such refs still on the remote, and once the session is archived the handover is the only pointer to them (`conductor`, *Retire a finished run*). The held-reply wording in report item 3 and in this section follows `rules/review-feedback-notes.md`, *Held replies*.

## Pushes

**Why the paragraph on asking nothing here is a list (#355):** one paragraph held where a question goes, what a refused call does, how an answer arrives and what a failed send does. It was split with every condition kept, and what the state carries became its own paragraph.

**Why a PR opened, and a merge nothing waits for, are no longer pushed (the owner's ruling of 2026-12-25, #394):** each push re-reads the conductor's whole context, and neither changed what it did next: the next sweep reads both on the forge. A merge something waits for still goes, because a conductor stops sweeping after three empty sweeps and could otherwise hold a conditional go until an unrelated event. The run cannot know what waits, so its conductor says so, in the dispatch or in one later message, and that is state the run has to carry through a compaction as it carries the conductor's id. The owner passed over pushing every merge, and a bounded four-hourly sweep beside the named ones. **What it costs:** a merge nobody named, with the check-in stopped, is found only at the conductor's next wake. The entries below that call opened and merged PRs milestones describe the earlier list.

**Why check-in stops, watch stops and the first settle stay:** each is the run finishing, and each carries the handover that protected rule 9's retirement test needs. The every-settle push of an orchestrator that may post no checkpoint comment stays too, on the same ruling, which settles the question left open below.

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

**Why that one run still pushes at a quiet settle (review-skill round 1 on #294; the owner may overturn it):** the question was whether to accept that cost or narrow the quiet settle. The reviewer offered a narrow option and this round applied it: the quiet settle stays quiet, except for a `backlog-orchestrator` run that may post no checkpoint comment, as when started on a conductor's go alone, which still sends its settle push with its handover. That run is the only one whose settle push was its only durable record. Any other orchestrator keeps its handover on its epic in the checkpoint comment, and a single-issue run's state is its PR. The cost is one conductor wake per such settle, and those runs are a minority. Keeping the quiet settle for every run, with the cost named here, is the alternative; the owner can choose it by reverting the exception in *Pushes*, its mirror in *The watch after settling*, and their copies in `backlog-orchestrator`, *The checkpoint comment* and *Arming the wait when nothing is in flight*, and in `conductor`'s fallback check-in and *Retire a finished run*. Neither choice touches protected rule 9: its "stranded work reaches a remote ref before any archive" is about git refs, and retirement still requires the handover in the ledger. Scenario: backlog-orchestrator #134, its case (b) pushing at the quiet settle.

**Why the first settle always pushes (the owner's ruling of 2026-12-14):** "a quiet settle sends nothing" lost a single-issue run's handover if its session was lost before the conductor's handover request, since such a run keeps no checkpoint comment and its PR does not hold its budgets, open items or refs. The owner kept later quiet settles silent and made the first settle after each dispatch of new work push the report and handover, quiet or not, so the ledger holds one before the run rests. It is the same settle the deadline counts from, so one anchor serves both. The cost is one conductor wake per dispatch, at the moment the conductor most wants to know the run settled. **What this leaves of the question above:** the narrow exception still stands as written. With a first-settle handover in every ledger, what it adds is a fresh handover at each later quiet settle for a run that may post no checkpoint comment; whether that is worth a conductor wake each time is still the owner's to rule, and this pass changed nothing about it. **What governs when a resting run cannot be reached** (`conductor`, `retire.md`): the pushed handover is the newest record of the run's own state, but it is as old as its `As of:`, so it informs the owner's *Decide* item and never stands in for the requested one. Scenarios: implement-issue #51 rewritten (first settle pushes, the re-settle does not), #39 and conductor #35 and backlog-orchestrator #134 aligned to it.

**Why *never asked here* points at its exception (the re-read on PR #415):** splitting the paragraph into a list left the refused force-push, the one question this session may ask, two paragraphs below the absolute it qualifies.

**Why a check-in stop carries the handover (blind audit of #335):** once a spent budget rested the run instead of ending its watch, a run stuck before its first settle stopped with no handover in the ledger, and a single-issue run has no other record.

**Why an orchestrator coalesces (#302):** an audit found one conductor woken 324 times in about 34 hours, re-reading some 425k tokens each time. Each wake costs the same whether it carries one report or five. The set of events that owe a push is unchanged: only how many go in one is.

## New work, or a fold

**Why a fold and new work need different evidence (round 2 of PR #201's contract
review):** a fold only ends work, so a comment the owner wrote is enough; new work
starts dispatch, which needs a go: the conductor's message, or the owner's reply at the site (*A conductor's word*).

**Why the hide sentence leads with the reply bar (the owner's blind protected-rule audit, 2026-12-11, finding 3, protected rule 3):** where the run itself put the question, the owner's reply is both the go that started the work and a reply to an item the run raised, and the reply must stay visible as the item's record. The sentence said so only in its closing parenthesis. It now says it in the main clause, with the same words as the *posting identity* rule's row, whose notes carry the reasoning; and it says a hidden go is still read as the go's record, since a reused run or a restart reads it again at its site.

**Why every folded run posts only where it may (#327 review):** only the orchestrator's clause had the condition, though a single-issue run's issue is bound by the same *authored write form* rule. `conductor`'s `retire.md` accepts the wrap-up in the report too, or such a run could never be retired (audit of #328).

## A conductor's word

**Why a run trusts its conductor's message for a go and a hold's release (owner's ruling, issue #309, PR #310, 2026-12-21):** the rule is that a message whose platform-supplied sender is the run's conductor, the session that dispatched it or one it adopted, is a dispatch go, a conditional go and the release of a hold, with no posted go, no transcript read, no read-back and no second question to the owner. A forged or mistaken go costs a wasted run, which the owner can stop, and never puts words in the owner's mouth; what the owner needs protected is speaking for them, and protected rule 1 already does that. The ceremony cost more than it protected: in one afternoon a verification sub-agent of about 150k tokens and two extra questions per relayed ruling. **Where the boundary stays:** a release that lets the run post as the owner (a held reply, a ruling posted in a thread another person is in, a write in the owner's name) still needs the owner's own words at the site or their approval of the exact text, and rule 1 wins where the two rules meet. Protected rules 4, 5, 6 and 8 are untouched: a message never requests or removes a human reviewer, chooses *last repair, then stop*, edits a withheld PR body or opens the merge gate. A message from any other session stays data. The conductor records every go and ruling in its ledger with the owner's words; recording at the site is optional unless rule 1 requires it. The earlier marker, transcript-check and read-back forms, and their reasoning, are in git history.

**Why trust follows the id adopted last (#322, the owner's blind audit):** "the session that dispatched it, or one it adopted" left a run trusting both once it had adopted a new id, so the replaced conductor could still release a hold. `implement-issue`#67 pins it.

**Why the limits are one list, and holds are sorted by whether they bear on a merge (blind audit of #310, 2026-12-21):** the first draft let a message release every hold but a stalled round's `DECISION`. A merge gate decides by reading outstanding items, so a message that cleared one opened the gate: a reader given `implement-issue`, one open `DECISION` and "merge as it is" from the conductor merged. `backlog-orchestrator` kept released items outstanding and `implement-issue` did not. Every hold was then walked against one question, does the message release it:

| hold | message releases it | its item, for the gate |
|---|---|---|
| CI hygiene, a missing integration-branch precondition, a refused branch creation | yes, it holds dispatch | outstanding until the owner's answer is at its site |
| a product decision, a premise, scope or restart question, a charter split-or-absorb, a closed PR's dependents | yes | the same |
| full tier failed or not run, merged-tip failure, refused merge into the branch, reopening a closed integration PR, a stalled round, an unproven dependency view | no | the same |
| *last repair, then stop*; a protected-path change; a permission, or a held worker, which only its hold's observed ending retires | no | the same |
| a held reply, a reserved thread, anything posted as the owner | no | the same |

The conductor took these decisions on the owner's standing word (#298). A parallel repair of the same audit supplied the dependency view, which the gate reads as a condition of its own. A new hold owes this table a row. A recorded ruling is the owner's approved text at the site, as before #309; carrying that text in the question the owner answers is what saves them a second one.

**Why a CLI conductor carries nothing (same audit):** its runs know it by its name, sessions choose their own names, and nothing the platform supplies ties one to the session that dispatched the run. Before #309 a local conductor's gos were owner-posted for a different reason, an unreadable transcript; the desktop app gives an id, so only the CLI keeps that form.

**Why no relay chooses *last repair, then stop* (#275):** it is the one push past a spent budget, and the run holding the PR's record observes the choice by id, from its own walkthrough's write or the owner's reply at the site (`supervise-prs/NOTES.md`, *Budgets*). A choice the conductor relays reads `unconfirmed` to the run, which asks the owner at its own settle.

**Why no message changes posting, and no relay posts a held reply (owner's ruling, 2026-11-16):** no run posts in a review thread a person other than the owner is in, not even a reply the owner approved, because every post through the GitHub connection carries the agent footer and GitHub has no draft the owner could edit first (`resolve-pr-comment/NOTES.md`, *Replies held for the owner*). A relay quoting an owner ruling about status reports ("replies go only in the threads") was once read by a review repair as leave to reply to a human reviewer, live and as the owner. A run reads this file, not the conductor's, so the rule that a message never changes how or whether a run posts is stated here, where the run decides.

**Why a chat ruling goes to the ledger first (field feedback):** a run read the ledger seconds before the conductor saved a ruling to it, found nothing, and stalled. Writing the ledger first, with the owner's exact words, and then relaying, means a run that looks finds the ruling.

**Why the owner's answer at the site clears its item under a conductor (owner's ruling, 2026-12-22, #329):** the walkthrough that retires an item declines there, so #328 left an answered item outstanding, and one answer held every PR in the wave until the owner merged each by hand. `settle-and-merge`, step 4, now reads the site itself. A message still clears nothing, because only the site shows who wrote the answer. The conductor sends its record's comment id because the run otherwise knows the record only by its wording, which proves nothing (second blind audit of #331); the id says which comment to read, and the comment is still tested at the site. `implement-issue`#70, `settle-and-merge`#56 #57.

## Relayed rulings

**Why the owner's own reply ends the relay (#378):** the walkthrough's table hands nothing over there, while this section said to give the owner the text, so they would have been asked to post what they had already said. The run still needs an answer it can read, so it gets that reply's id. **The reply is told from the runs' writes by id**, since runs post under the owner's account; where a conductor can't tell, that row doesn't apply and the ones after it do.

**Why relayed rulings are recorded as they are (PR #201, owner's audit item 7; recognition by marker removed by #310):** the owner often rules in the conductor's chat, and the conductor records a relay as `settle-outstanding-decisions` records any ruling, the owner shown the complete comment. Since #310 a run no longer recognises a relay by a marker at all; it trusts the conductor's message itself (*A conductor's word*), and the record is the conductor's choice.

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

**Why a ruling that needs a code change is recorded (#327 review):** a run repairs from a recorded ruling's URL, so a relay alone was taken as delivered and the PR never moved. `backlog-orchestrator`#157, `conductor`#177. `conductor`, *Rules*, and `owner-channel` had kept saying only the owner posts it, which would have handed back a text they had already approved (audit of #328).

**Why the message carries the option's text and the note (#260 eval round):** the rule named only the ledger's copy, so a reader could send the run a bare choice, and a run without the question's text cannot tell what "option a" settled. The note goes as a quotation because it is data (`owner-channel`, *Taking an answer in*).

**Why *each* chosen option's text (#358):** a question can take several answers, and a relay worded for one would send the run half of what the owner chose.

**Why the re-read is named here too (#345):** an answer on the owner's channel can be hours old when the conductor posts it, which is time enough for a person to comment in the thread. "As *Recording the ruling* records one" could be read as covering only the record's form.

## Reports

**Why the form is fixed (field feedback, 2026-11-02):** a day of running a conductor showed reports that ran on past the form, covered other issues, offered to start the next one, and called a missing link "blocked". Each cost the owner a read to find what, if anything, needed them. The three-link header lets a reader open the session, issue and PR without searching; the fixed state set makes a sweep's table mechanical; `blocked-on-owner` means the owner must act and nothing else; and choosing the next work is the conductor's, so a run never offers it. The final-status line exists because the platform's turn summary was seen reading "drafting…" on an idle session.

**Why every report carries the version line (owner's decision, 2026-11-06):** an owner audit could not tell which skill revision a dispatched session had run. The conductor records each run's line in its ledger row, so the answer is in one place without opening sessions; the line rides in every report rather than only the first because a conductor can adopt a run, lose a send or rebuild its ledger after the first one. The rule and its reasoning are `rules/run-start.md` and its notes. *(#394: the plugin's hook has a run read its skill again from disk after a compaction, and an install updated since its start gives it the newer text. Reporting the line from its start would then call it stale while it follows the current version, so the stamp is read again with the file.)*

**Why `blocked: permission` is its own state, with the line to type (#268, 2026-12-22):** a conductor read a permission hold as waiting on a ruling, and nothing it or the owner's go said could lift it. An orchestrator sat on an in-session question from one afternoon to the next day, and a worker for about two hours, until the owner happened to open the session. So a run under a conductor reports the block and asks nothing in its own session, and the owner gets one line to paste there. Auto mode refused some lease pushes and allowed others the same day, so a refusal is reported when it happens and never predicted. It also refused an allow rule written into the session's own settings, with the owner's go in hand: a run that can widen its own permissions has none. **Why other blocks quote their error:** a worker reported an install "blocked by permissions" that was a filesystem error.

## The watch after settling

**Why the hand-off was removed (owner's ruling, 2026-11-12, #214):** the conductor is the owner's portfolio view and scheduler, and polling one PR's merge is PR-level supervision the conductor otherwise never does — the messaging audit of 2026-11-02 flagged it as work leaking into the conductor. A settled run already carries a bounded post-settle watch (`rules/wake-budget.md`, *A watch kept past a settled result*); keeping it there removes the hand-off conditions, the conductor-id wake, the deadline carried in the push, the conductor's held-watch cadence and the accepted gap of a conductor dying while holding one. The price is one idle run session per settled PR until its watch ends, which the owner accepted. Archiving a finished run stays the owner's: since the owner's 2026-11-12 ruling, only their answer to the one question an attended turn asks (`conductor`, *Retire a finished run*). The paragraphs below record the hand-off as it stood and are history. **Why a stopped watch is now a push (the protected-rule audit of #214):** the conductor's report still listed "any PR whose watch lapsed" under *Needs you*, which it could see only while it held the watch. With the watch back in the run, a run whose watch stops with its PR open pushes that, so the owner still hears it where they read. Scenarios: conductor `a-settled-runs-watch-stays-with-the-run`, implement-issue #36 #39 #42 rewritten.

**Owner's rulings (2026-11-04), recorded for the protected-rule 9 re-audit:** (1) a conductor that dies after taking over a settled PR's watch leaves that gap accepted — the run keeps no check-in at its deadline; (2) the held watch ignores empty sweeps — it watches until the PR merges or closes, or its deadline passes. Both close the open decisions the re-audit of PR #201 found unrecorded.

**Why the conductor takes the watch (owner's ruling, 2026-11-02):** a settled run and the conductor were both polling the same PR. Once a run is settled and waiting on the owner's merge, the conductor's hourly sweep already reads that PR, so the run's own check-in only duplicates it. The hand-off happens only on a delivered push, so a run whose conductor never heard keeps its watch; and the conductor hands the watch back before its own check-in stops, naming any PR it could not, so the hand-off never leaves a PR unwatched. *(Superseded: the hand-back is gone — see* Two independent reviews of the final head *below.)* Protected rule 9's bound is unchanged: each side's watch stays under the *wake budget* rule.

**Why the rule points at the stale-run exception (review round 1 on #226):** a run on a contract older than #214 may still hand its watch to the conductor. Read alone, "a conductor holds no PR watch" and "silence is never its cue to poll" left that PR covered by nothing in the reader's view. The conductor's fallback check-in, not a watch, covers it, within the bound `rules/wake-budget.md` keeps for it, so this decision point says so and points there.

**Why a settled run now rests on its subscription and stays quiet (#267, owner's decision):** settled runs kept waking their conductor for nothing — three "nothing changed, stopped watching" pushes on 28 Nov each woke it on a fresh box — and their check-ins duplicated the conductor's own sweep of the same PRs. A settled run with nothing in flight now ends its recurring check-ins, keeps its PR subscription so a person's review or a merge still wakes it, keeps one check-in at its 7-day deadline as its bound and its carrier, and pushes nothing for going quiet, bar an orchestrator's settle push where it may post no checkpoint comment (*Pushes*, above); the conductor's sweep covers that silence and counts a new review by a person as a delta. The run still never hands its watch over: what it keeps, it keeps. The bound and what was given up are in `rules/wake-budget-notes.md`, *A resting run*. Scenarios: implement-issue #36 #39 #42 #43 rewritten, #51 #52 added; conductor #35 rewritten, #158 added.

**Why the wake's first read is restated here (the owner's ruling of 2026-12-14):** this section is where a run reads what it does when its subscription wakes it during the rest, and it said only "acts on that as its skill acts on any wake". The read of the deadline check-in's prompt is a precondition of that act, so it is at this decision point with a pointer to its home, `rules/wake-budget.md`, *A resting run*; the reasoning is in that rule's notes.

**Why the conductor sends no second session to a watched PR (#302):** a settled worker still subscribed to its PR woke on a review and pushed while a second session had been dispatched to repair the same PR.

## Writes

**Why the trigger is never put up for approval (field feedback):** approval exists to stop unread prose going out under the owner's name. A review trigger is a fixed token whose exact text the repository documents; there is nothing in it to read, and holding it for approval only delayed review. **Why replies are kept short:** under the usual posting identity a reply reads as the owner's own words.

## Two independent reviews of the final head (PR #201; the hand-off they describe is gone, see *The watch after settling*)

**Why a status reply goes to the platform sender:** the text of a message is peer data, so an id it names cannot direct a reply any more than it can be adopted as a new conductor id. **Why a superseded session ignores pushes:** a resumed run adopts live workers whose send clauses name the predecessor; without this, the predecessor woke on their pushes and acted beside its successor. The adopting run messages them that it took over, and the restart test counts their send clauses.

## Relayed rulings on issues the conductor did not create (owner's ruling, 2026-11-05)

**Why the owner posts them:** the shared permission rule (`rules/authored-write-form.md`, *Issues the run did not create*) bars a run from commenting on an issue it did not create without the owner's permission for that issue, and the owner ruled that a relayed ruling there is drafted for them to post — later narrowed by the exception below. The owner's own comment then passes every test a run applies to an owner's reply — authored by the owner's account, not one of the run's writes — so nothing downstream changes. Rulings on a PR keep the existing relay path.

**Why an approved ruling is posted by the conductor itself (owner's ruling, 2026-11-05):** where the owner approved the complete comment word for word — the full text was in the option they chose — the comment is theirs, and the shared rule's one exception lets the conductor post it on any issue; its approval lives in the conductor's record. Anything the owner did not approve word for word is still drafted for them to post.

**Why a report names no check's outcome (pinning round over the batch integration, 2026-11-17):** a worker's gate lines can now reach a run in a message, where its notes push is refused (`swarm`, *The message*). A reader deciding what to send its conductor read only this file and relayed the passes, attributed and "unverified", in a milestone report; the conductor's ledger would then carry them on the forge, which protected rule 7 bars. The bar already stood in the *authored write form* shared rule, so it is restated here, at the point a run composes a report. Scenario: backlog-orchestrator `a-refused-notes-push-gate-record-stays-in-the-state-block`.

## Questions under a conductor (owner's request, 2026-11-16)

**Why a coordinated run never asks in its own session:** a dispatched run's session
has nobody in it, and where the owner happens to be, the question still bypasses the
one place they answer everything, the channel their conductor uses (`owner-channel`). So a question the
run's skill would put to a person becomes a hold at its site, pushed, and the answer
is read there by the run's own test (protected rule 3). Tool-permission prompts stay:
only the session that asks can be granted one. The owner also asked that a run might
verify an answer by reading the conductor's page; that was not adopted, since the
page cannot show who wrote a pick (`owner-channel` NOTES, *The work queue page*), and a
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
(whether it keeps the name is not established), and a push that still fails when
retried is reported to the owner, the forge still carrying everything. What was run to establish these mechanics is in
`skills/conductor/NOTES.md`, *Runtime*. 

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
