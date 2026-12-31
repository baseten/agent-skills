---
name: settle-outstanding-decisions
description: Walk the owner through the decisions only they can make — left outstanding across PR bodies, review threads, and tracker comments by a finished orchestrator wave — one at a time via AskUserQuestion, each carrying enough context to answer on the spot, then record every ruling durably where the decision lives. Invoked by a person, or by the settled step of backlog-orchestrator or implement-issue under the auto-request-settle option; either way it asks only where someone is present to answer. Use after a run settles, or when asked what still needs deciding.
---

# Settle Outstanding Decisions

**After a compaction, read this file whole from disk, its version stamp with it, before acting**, then each `references/` file the current step names: only a skill's first part comes back.

Turn the human-only decisions a run left scattered across its durable state into a sequence of answerable questions, and turn each answer into a ruling recorded where the decision lives.

`NOTES.md` holds the reasoning by section name; it explains, never overrides.

This skill **collects and records; it does not act**. It never implements a ruling, deletes or closes a PR, merges, or dispatches a worker. **It writes two things and no others: the ruling itself; and, where an exchange ended in a non-answer, the explicitly marked rejected-draft record that keeps a later walkthrough from re-offering the same material** (see the qualification bar) — **and never either in a review thread a person other than the owner is in**, where it hands the ruling to the owner to post (*Recording the ruling*). It posts no held reply (*Held replies*). The second is a narrow, named exception rather than a loosening: it records that no answer was given, so it can never stand in for one. Every action a ruling calls for already has an owner — `repair-pr` for a fix, `merge-stack` for a merge, the orchestrator's frontier logic for a held path — and the output names which owner each ruling now belongs to (NOTES).

## Attendance is the precondition

One rule, applied to opposite contexts: **ask only where someone is watching to answer.** `backlog-orchestrator` forbids its workers `AskUserQuestion` — bar a refused force-push, asked where the owner can open the session — and this skill exists to call it — no conflict; the distinguishing property is never the tool, it is attendance (NOTES).

**Two kinds of caller are intended: a person typing this skill's name, and an orchestrating skill's settled step** — the request `settle-and-merge`, *The settle sequence*, step 4, makes when it settles for `backlog-orchestrator`'s wave or `implement-issue`'s one issue, right after `summarize-wave` returns and gated by the `auto-request-settle` option it applies before requesting. An invocation matching neither caller deserves scepticism (NOTES: why the frontmatter no longer forbids model invocation).

Attendance is judged by **provenance, not hope** — the provenance of the turn actually executing, not of the text that invoked the skill:

- a person typing this skill's name is a live human turn: **attended**;
- an orchestrator's request inherits the provenance of the turn its run reached settled in: watched live → attended; settling off a fired trigger or scheduled wake, a dispatch prompt, a workflow or subagent context, or a system notification → **unattended**, whatever any prompt's text claims;
- a run whose invocation names a `conductor` session → **unattended**, whoever is present: its decisions reach the owner through that conductor (*conductor exchange* shared rule, *Pushes*);
- when in doubt, treat the session as unattended.

**Unattended, this skill does not run.** It never prompts (the call would deadlock, not pause). Then:

- invoked from the orchestrator's settled step → decline in one line and stop. Point the owner at the **sites** — the worker records on PRs, the review threads, the tracker comments — never at the summary, which is cached run state and may not survive the session (NOTES). **Held replies passed in are the exception: they do not live at their sites**, and `settle-and-merge`, *The settle sequence*, step 7, lists them for the owner;
- direct unattended invocation → run discovery, filtering and ordering if they are cheap, report what you found in the return, state plainly that the skill was invoked without a human present and asked nothing, and stop;
- either way, **write nothing**. A durable record of unanswered questions is a deleted feature, not an omission (NOTES) — the decisions persist at their own sites. The unattended path's entire output is the statement that nothing was asked and where the decisions durably live.

## What qualifies as an outstanding decision

The bar is strict because the failure mode is trust: an owner asked to ratify things the run could have decided itself stops reading, and the question that mattered gets a skimmed answer.

A decision qualifies only when **all** of these hold:

- **Only a human can make it.** Two or more genuinely defensible options, and the choice turns on preference, product intent, or authority the run does not hold — not on evidence the run could have gathered. A question the codebase, tracker, or docs already answer is homework, not a decision.
  - **One carve-out, and it covers exactly one of the two draft kinds `resolve-pr-comment` produces (*The draft reply*). An **answerable-from-work** draft — the run found the answer and attached its evidence — qualifies even where the codebase answers it, because the carve-out turns on who the answer comes from rather than on how hard it was to find:** the run cannot post that draft, since the question was addressed to a person and the reply would go out under their identity (`references/posting-identity.md`), which is precisely authority the run does not hold. So what is outstanding is not the research, which is done and attached; it is the owner's approval of an answer that will be read as theirs. Ask it as an approval — approve, edit, or discard the draft — and record the ruling as *Recording the ruling* says: a reply on that thread, or, where a person other than the owner is in it, text handed to the owner to post. Without this, an answerable-from-work draft is declined as homework while its `NEEDS_USER` item goes on holding the merge gate, which is a deadlock rather than a strict bar.
  - **A decision-only draft is not approved, it is decided.** That draft deliberately lists the options and their costs and makes no pick, so "approve the draft" would record a ruling that chose nothing — and the already-ruled test above would then retire the question on the next discovery pass, letting the review gate read as answered while the product decision is still unmade. Such a thread needs no carve-out anyway: a genuine choice between defensible options already qualifies on the bar's own terms. So **ask the underlying options directly, use the draft as the material that makes them answerable in one pass, and record the chosen option as the ruling** — never an approval of the options list. The test is the draft's kind, not that a draft exists.
  - **A non-answer keeps the item reserved, whichever kind it was.** Discarding an answerable-from-work draft, or declining to pick from a decision-only set, ends the exchange with the reviewer's question still unanswered — so **record no ruling for the question**, leave the thread reserved, let its `NEEDS_USER` item stand, and the merge gate stays shut. An owner rejecting a draft is still worth writing down, and should be, so a later run does not re-offer the same text: record it **as a rejected draft, never as the question's ruling** (the already-ruled test below turns on exactly that distinction) — on the thread, or on the PR's conversation naming the thread's `html_url` where the re-read sends it there (*Recording the ruling*). The read below looks in both. **Offering a draft is what consumes this record** — every path that puts a draft to the owner reads both places for it first, one carried from the run's report as much as one regenerated here (next bullet). Keying it to regeneration alone leaves the commoner path uncovered: a draft the run still holds is offered without the check, and the rejected text comes back. A record nothing reads prevents nothing. The failure this prevents is the mirror of the option-only one above — a record that retires a question it did not answer.
  - What stays homework is a question **nobody has done the work on**: the run could have answered it and did not. **A missing draft is not that test.** A draft lives only in a run's report, which is cached run state and not durable truth, so a thread discovered after the escalating run is gone — a scheduled-wake decline, a restart, an owner invoking this skill standalone later — arrives with its draft lost rather than never produced. Declining that as homework is the deadlock the carve-out above exists to prevent, arriving by a different route: the thread stays reserved, its `NEEDS_USER` item goes on holding the merge gate, and the walkthrough the owner ran to clear it declined the one item it could have cleared. **So before any draft is offered — carried or regenerated — read the thread and the PR's conversation for a rejected-draft record; and where discovery finds an unresolved thread with no draft, do that read first, then regenerate before applying this bullet.** The record is what makes regeneration safe: a rejected draft is deliberately not a ruling, so nothing retires the question, and regenerating without reading the record recreates the text the owner already discarded and offers it again, every run, forever — the record exists precisely so that does not happen (*a non-answer keeps the item reserved*, above). Where one exists, **the same answer is not offered again**: either the regeneration produces materially different material — a different answer, or evidence that changes the one that was refused — and is offered as that, or there is nothing new to say and the question is put to the owner as still open, with no draft and the rejection named. The item stays outstanding on either path. **This skill is the only place a draft is ever offered to anyone**, which is why the check belongs here and nowhere else: a repair pass may draft the same text again after a restart with no harm done, since nothing puts it to the owner until it reaches this bar. Otherwise regenerate as below — read the thread and the code around it and classify it as `resolve-pr-comment` would (*The draft reply*); reading is collection, which this skill does, not action, which it does not. Where it cannot be regenerated — the code is gone, the thread is unreadable — **ask the question with what is known rather than declining it**, since an unanswerable-here question is still the owner's to answer. Homework is what the run declined to research, never what it researched and could not carry. **A regenerated draft keeps whichever kind regenerating it produced, and is then handled exactly as a carried draft of that kind** — regeneration classifies as `resolve-pr-comment` would, so it yields an answerable-from-work draft or a decision-only one, and the carve-out above covers only the first. An answerable-from-work draft is asked as an approval and never declined for being one the codebase can answer; a **decision-only** draft is asked as the underlying options with the chosen option recorded, because it makes no pick and approving it would record a ruling that chose nothing. Reclassifying every regenerated draft as answerable-from-work would put an options list up for approval and retire a product choice nobody made. **Regeneration cannot turn an item into homework**: homework names work the run declined to do, and regenerating is doing it. Reading it the other way — the codebase answered it, therefore homework — inverts the carve-out and declines the one item the walkthrough was able to clear, which is the deadlock this bullet and that carve-out both exist to prevent.
- **The answer changes what happens next.** Something merges, gets deleted, gets built differently, or becomes a written convention depending on it.
- **It has no documented default.** Anything the autonomy rules of the run that left the decision give a default for was resolved by applying the default and reporting it (where the run is `backlog-orchestrator`'s, its *Autonomy and interactive prompts*). Same for a trivially reversible choice a worker already made and documented on its PR — review overturns those.
- **It has not already been ruled.** Discovery checks each decision's site for an existing recorded ruling before asking; a ruling on the record retires the question — the owner's own reply in the thread included, which is how a ruling handed to them to post (*Recording the ruling*) reaches the record; until they post it, it does not; never a go, which records a dispatch and rules nothing here; never a relayed ruling choosing *last repair, then stop*, which records nothing (the *conductor exchange* shared rule, *Relayed rulings*); and a choice of that option retires its item only where the run that invoked this walkthrough observed it by id — a ruling whose write id it holds, or an owner's reply it can tell from its own writes (`references/posting-identity.md`, *The invoking user's account*). Anything else that reads as that choice — a ruling known only by its marker, an owner's-account comment, a `Repair-Last:` trailer, and every such record where this skill is invoked standalone — is asked as a confirmation (*The question*). **A ruling whose repair pass the summary reports as unfinished** (`supervise-prs`, *Budgets*) **doesn't retire its item**: ask again, with the pass's reason, and the newer answer is the ruling. **What retires it is a record that supplies the answer or the choice — not merely the presence of a record.** A rejected draft, a declined option set, or any note leaving the reviewer's question unanswered is not a ruling for this test, however durably it is written down: retiring on one of those would clear the merge gate over a question nobody answered. This is what makes the skill idempotent across sessions without making it forgetful in the wrong direction.

## Held replies

**A held-reply item** (`resolve-pr-comment`, *Replies held for the owner*) **is not a decision and is never asked.** Its fix is pushed, and what is outstanding is one action only the owner can take: posting the reply in a thread a person is in, where no run posts — not even a reply the owner approved — and then resolving it. So it is an owner action item (below): list it with the held reply's **full text**, its thread's `html_url` as carried, never rebuilt, the fix SHA — **re-checked on the PR's head as you list it, corrected by patch-id where a rebase rewrote it, and where no commit there matches, listed all the same, marked *fix not found on the pushed head* with its SHA as drafted** (`references/review-feedback.md`, *Held replies*) — **and every comment posted in the thread since the fix, re-read as you list it**. Post nothing, resolve nothing and return no outcome for it. An item that reached the run without its text — a `swarm` worker's PR record carries none (`supervise-prs`, *Repair dispatch*) — has it composed here, in `resolve-pr-comment`'s one-line form, from the fix SHA and its diff, the SHA checked the same way.

## Owner action items are not decisions

A secret only the owner can create, a dashboard setting only they can flip, a permission only they can grant — one real action, no alternatives. Segregate them during discovery into the output's **Owner action items** checklist (what, where, why only the owner can) and never spend a question on one (NOTES).

**A held worker's item is never retired here, whichever of `swarm`'s three holds raised it** (*Blocked workers*, its last rule, says what ends one and what it records). A permission hold is one of these action items: tick its line only where the item's site carries that retirement record — identified by a write id the caller passed, never its content (`references/posting-identity.md`); invoked with none, nothing is ticked — with how the hold ended and where it is recorded, and leave it open otherwise whatever the owner says here — their having granted it is not the worker observed to resume. A question or mismatch hold can be a decision, and is asked like one where it qualifies: record the ruling as direction to the run, and the already-ruled test then retires the question, so it is not asked again — but not the item, which stays outstanding for the gate until that retirement record is there. An item restated to its work unit after an archive is no longer a held worker's item: it is an ordinary decision, asked, recorded and retired like any other.

## Calibration

Precedents from the run that motivated this skill:

- *Cross-repo schema sync, pull-based or push-based* — architectural, no defensible default: **ask**.
- *Two PRs each built a working editing surface for the same data; one must be deleted* — the choice is which data-fetch shape to keep: **ask**, and it gates a merge, so it goes early.
- *An automated reviewer asked for memoization; the run checked the codebase (6+ components inline, 0 of 19 hooks memoizing) and declined on that evidence* — **ask** for ratification as a written convention, evidence-first.
- *Exit 0 or exit 1 on a missing required secret* — both defensible, the run cannot know which the owner operates by: **ask**.
- *A journal renders oldest-first; newest-first arguably better; one-line change* — worker picked and documented; trivially reversible: **do not ask**.
- *A cross-repo dispatch needs a token the owner must create by hand* — not a choice: **owner action item**.

## Discovery

Derive the decision set from **durable state** — the same sourcing discipline as `summarize-wave` — never from the invoking session's recollection. A restarted session must surface substantially the same set. **Read hidden (minimized) comments and reviews exactly as visible ones**: a run hides a review round once superseded, and it is still the record (`references/posting-identity.md`, *Hiding settled comments*).

**When the invocation follows a just-produced `summarize-wave` report**, that report's `DECISION` action points, plus any choice-shaped `MERGE_RISK`, are the **seed**, not one source among five; the other sources become enrichment — chiefly the 2–4 options and consequences a summary action point does not carry (NOTES: why seeding). The bars differ deliberately: the summary marks anything blocked on a human choice, the qualifying bar is stricter — so some seeded items are declined. Report each under *Declined to ask*, never dropped silently. The other sources can still add a decision the summary did not carry (an unresolved intent thread is review state, not an action point); additions pass the same bar. Without a summary in hand, read the sources in parallel.

Sources:

- **document-and-proceed records on PRs** — a worker forbidden to ask picked the most defensible option and recorded the question, choice, and reasoning; each is a ruling waiting to be confirmed or overturned;
- **`summarize-wave` `DECISION` action points**, plus any `MERGE_RISK` whose remediation is a choice rather than a task;
- **automated-review findings the run declined** and wants ratified or overturned, with the evidence;
- **unresolved review threads asking about intent** — a question no code change can answer. Where the run classified one and produced a question item for it, carry **all of the item's fields** into the question, its options as the question's options and never also in its text (`resolve-pr-comment`, *What a question item must contain*) — the recommended reply is what the owner acts on, the API `html_url` is how they open the actual thread rather than a rebuilt anchor, and **the item's one-clause reason it was not posted is the fastest read on which kind it is**, which is what the presentation rule below branches on. Enumerate none of them here: this consumes that section's list, and a copy of it is where a field goes missing — after the rejected-draft check the bar requires, which applies to a carried draft exactly as to a regenerated one: it is what makes an intent question answerable in a single pass rather than one the owner has to go and research. **How it is presented follows the draft's kind, per the qualification bar above — never a blanket approval prompt:** an answerable-from-work draft is offered to approve, edit, or discard; a decision-only draft is asked as the underlying options, with the chosen option recorded as the ruling. Presenting an option-only draft for approval records a ruling that chose nothing, which the already-ruled test would then use to retire the question. Either way, never as the answer and never as though the run had decided;
- **dependency-view and closing-keyword `DECISION`s the caller passed** (`settle-and-merge`, step 4) — the PR carrying it is their site;
- **held-reply items the caller passed**, carried whole and listed, never asked (*Held replies*) — `settle-and-merge` passes the run's (step 4 there). A held reply is run state and does not outlive its run, so invoked standalone, with none passed, there are none to list;
- **`NEEDS_USER` items in the run's closing output** that are choices rather than work — carrying the **durable origin** (a PR comment, a review thread), not the report line. One the parent derived and never wrote anywhere has no durable site: take it, and **mark it** — an unattended decline must name it as the one item that will not survive, never fold it into "they live at their sites" (NOTES).

**Deduplicate before filtering, not after.** Merge aliases (the same decision reported by a PR record and by the summary is one question carrying both URLs) into one item first, then apply the qualifying bar, checking **every** URL the item carries for a ruling rather than the first (NOTES: the alias-retires-while-twin-survives failure). Then segregate the action items.

## Ordering

Ask in the order that minimizes wasted rework and wasted answers:

1. **decisions whose answer can moot other questions** — rule on the fork before its branches;
2. **merge-gating decisions** — anything holding a merge, a held frontier path, or a delete-one-of-two choice;
3. **rework-cost decisions** — the run built on an assumption and work accretes onto it while the question waits;
4. **convention ratifications and everything else** — they shape future work but block nothing today.

Asking one question per call preserves this order, so an owner who walks away early has answered the questions that mattered most.

**A fork and anything it can moot never share a call** — answers asked together return together, leaving no moment to retire or reformulate the dependent question (NOTES). **After each answer, re-run the qualifying bar over what remains before asking the next**: a mooted decision fails *the answer changes what happens next* and drops out; a survivor whose options the ruling narrowed is reformulated, never asked as written.

## The question

The test for every question: **can the owner answer it without opening another tab or scrolling back through the run?** So everything they need goes in the question itself or the final message: text written between tool calls may never reach them — a healthcheck's values were asked four times because they were stated only there. The parts that pass it:

- **a concrete worked example in product terms, first** — "a £200 plan, rescheduled to £300, then edited to £250: which one bills?", not the rule's name. The jargon-first version of that question was asked back for explanation; the worked example was answered at once;
- what the decision is, in one sentence, in the same product terms;
- why it needs a human — what the run could not derive;
- what the run assumed in the meantime, and what is already built on that assumption;
- what materially changes per option;
- where it lives — the canonical URL;
- the cost of leaving it unanswered.

**Anything the question asserts about existing code is read before the question is put** (`references/establish-do-not-assume.md`, *You are about to assert it*). *What the run assumed in the meantime*, *what is already built on that assumption* and *what materially changes per option* are all claims about a codebase, carried into the one artifact whose whole purpose is that the owner decides from it — and the same applies to a recorded ruling comment. Where a claim cannot be settled before asking, say so in the question with what would settle it: an owner ruling on an unmarked recollection is the failure this costs most.

Where the run declined a finding or picked a default, lead with the evidence and the choice already made: "the run checked X, found Y, and did Z; ratify or overturn" — never a cold "what do you want?".

**A finding a spent repair budget refused** — the `DECISION` `summarize-wave` raises for it — **is asked with a recommendation set by its severity; only the recommendation changes, and the owner still decides.** For a P2 or P3 that fails safe — the defect rejects, skips, or is recovered on the next read — the recommended option is *merge plus a follow-up issue*, offered beside the others. Another pass is recommended only for a P1, or for a finding that could produce a wrong irreversible or financial action. A red check is not such a finding: the gate refuses it whatever is ruled. A *merge plus follow-up* ruling retires the item like any other, and the follow-up to open is listed under *Owner action items*. *Last repair, then stop* is offered where `summarize-wave` lists it and recommended only where another pass would be. **Its option text says what choosing it does**: one more repair pass and never another; after it, an automated reviewer's finding labelled P2 or lower is filed as a follow-up, and a P0 or P1, an unlabelled finding or a regression of the PR's repairs comes to the owner unrepaired and holds the merge. Only the owner's answer chooses it, and the invoking run dispatches from the ruling's write id this skill's output returns, never from the marker — a relayed one records nothing and retires nothing (the *conductor exchange* shared rule, *Relayed rulings*). What `summarize-wave` reported `unconfirmed` is asked as a confirmation naming what was found — the comment, the ruling or the trailered pass — with three answers, never read as the choice: *mine, and its pass is still owed*; *mine, and no pass is owed*; *not mine* (`supervise-prs`, *Budgets*, item 3).

### `AskUserQuestion`'s constraints shape the mechanics

- **One question per call, in Ordering's order, shaped as `references/operator-output.md`, *Questions*, says** — what the chat repeats before it, what its text names, and its `header`, the issue id. Everything the answer needs is still in the question.
- **2–4 options per question, genuinely mutually exclusive** (`multiSelect` off — a ruling picks one). Each option states its consequence in its description — "keep PR A's fetch shape; PR B and its optimistic-update code are deleted" — never yes / no / maybe.
- An evidence-backed lean goes first, marked recommended. A run with no lean offers no fake one, and says so in the question.
- **`header` is at most 12 characters.**
- **"Other" is always available, and a free-text answer is a ruling, not a formatting error.** Record it verbatim. If it answers a different question than asked — new scope, a third option whose consequences the owner has not seen — re-ask once, reformulated to incorporate it. Never loop past that once, and never round a free-text answer to the nearest offered option.

## Recording the ruling

An answer given in a chat turn evaporates with the session. Every ruling is written back where the decision lives, **immediately after each answer, never batched to the end** — an interrupted walkthrough must not lose the answers already given:

- a decision documented on a PR → a comment on that PR;
- an intent question in a review thread → a reply on that thread, where the exchange produced an answer and the re-read below allows it. A discarded draft or a declined option set produced none: record the rejection without recording a ruling, per the bar above. **Where a person other than the owner is in the thread, nothing is posted there, not even the record the owner approved**: hand the owner the complete record's full text and the thread's `html_url`, under *Owner action items*, to post themselves, and record the ruling's approval in the output as for any other. Resolving a reserved thread is the owner's (`references/review-feedback.md`, *Reserved for the owner*): the run leaves it open, and a ruling that requires a code change leaves it open for the fix;
- a decision living on a tracker issue → a comment on that issue;
- a decision with no single site (cross-repo architecture) → a comment on the manifest or parent issue, linked from each affected PR.

A recorded ruling contains:

- the question **as asked**, options included — the next reader judges the answer against what was actually offered;
- the option chosen, and any free text the owner added, verbatim;
- **for an approved answerable-from-work draft, the approved or edited answer text itself, as the body of the reply** — not a note that a draft was approved. The reviewer asked a question and this record is what answers it; "draft approved" answers nobody, and a reply the reviewer cannot read the answer out of leaves the thread unanswered while looking handled. Where the owner edited the draft, the edited text is what is posted, never the original. This and the already-ruled test agree rather than one covering for the other: a bare approval marker supplies neither the answer nor a choice, so it would not retire the question in any case — the requirement here is what makes the reply *useful*, and the test is what stops a useless one from clearing the gate;
- an explicit marker that this is an **owner ruling, given interactively and dated** — never an agent's inference or an applied default. A default is overturnable in review; a ruling is the review (NOTES: the marker, not the posting account, carries the owner's authority);
- what the ruling confirms or overturns, so the follow-up work is derivable from the comment alone.

The ruling comment follows the posting-identity rule stated once in `references/posting-identity.md`, selecting from the map the caller passes with the seed; invoked standalone with no map, every transport is `unestablished` and the rule's degraded path applies.

It and the rejected-draft record both follow the authored-write-form rule stated once beside it (`references/authored-write-form.md`), with two consequences that matter here and are stated there rather than re-argued.

First, the elements listed above are **required contents**, so brevity trims around them and never through them — an approved draft's answer text in particular is posted in full, edited exactly as the owner edited it, and is never compressed to fit.

Second, whether the owner approved the write is asked of **the complete comment, not of the answer inside it**. That distinction is the whole of it, and getting it wrong in the safe-looking direction is easy: the owner supplies the option they chose, any free text they added, and an approved draft's answer text — but this skill composes the rest, the question as asked, the dated owner-ruling marker, and what the ruling confirms or overturns. **A person who chose an option has not thereby read the comment built around it.**

So **show the owner the complete record as it will be posted, and post it once they approve or edit that** and, in a review thread, the re-read below allows it — or, in a review thread a person other than the owner is in, hand it to them to post (above) — cheap, because this skill runs only where a person is present (*Attendance is the precondition*) and they are already answering. Then the record was approved, and the output says so. **Where the complete record was not shown and approved, it was not**, whatever the owner approved inside it, and on a tracker issue outside the run's scope (the run whose settle step invoked this skill, or this invocation) it is not posted but drafted for the owner. There, an approved record is posted only under that rule's exception: a ruling on an item a run raised, never an answer to a question a person asked (`references/authored-write-form.md`, *Issues the run did not create*). **Record the approval before posting — approved as shown, as the owner edited it, or not — and the write id after**; the output names each ruling it posted with both.

**Re-read a review thread immediately before every post in it — a ruling or a rejected-draft record, after the approval, never before it** — with each author's type, as `resolve-pr-comment`, step 5, does (*Replies held for the owner* there says who is a person). An approval covers only the thread the owner saw. Take the first row that applies:

| the re-read finds | do |
| --- | --- |
| the owner's own reply, told from the run's writes by id, that already answers the question (the already-ruled test, above) | post nothing and hand nothing over: that reply is the ruling. Where it differs from what they approved here, ask which stands: the approved record, if they pick it, is handed over |
| a person other than the owner in the thread, whenever they commented; an author whose type cannot be read; the thread now resolved; or the read failed | **post nothing there**, whatever was approved: hand it over as above, with each comment the owner has not seen; a rejected-draft record goes on the PR's conversation instead, naming the thread's `html_url`, with no new ask |
| only bots and the owner, with a comment the owner was not shown, or one edited since they were | post nothing yet: show it and ask again whether to post, once per record. A new approval gets its own re-read, and where that lands on this row again, do as the row above says. **Unanswered**: the approval stands, so do the same. **Declined**: a chosen option still stands, and its record is handed over the same way; an approved draft is withdrawn, so it is a non-answer and the item stays reserved (the qualification bar); a rejected-draft record is posted nowhere, the PR's conversation included, and the output says so. **A changed answer** is a new ruling, with a new record to approve |
| only bots and the owner, and nothing new | post it |

**The owner-ruling marker says whose *content* this is**, never whether the owner approved the text — that is in this skill's output (NOTES).

**This is the one path on which an answer drafted by `resolve-pr-comment` is ever posted to a review thread by a run** (`resolve-pr-comment`, *Handling queries*, makes every other path an absolute), what licenses it is the owner having read the text and approved or edited it in the walkthrough, and it reaches only a thread no person other than the owner is in, re-read just before the post. A drafted answer that reached no owner reaches no thread from here either.

## The zero case

A run with no outstanding decisions still reports `No outstanding decisions.` in one line, plus the action-item checklist even when it is empty too — silence is indistinguishable from a skipped step.

# Boundaries

- Never prompts where nobody is present — *Attendance is the precondition* governs, the automatic callers included.
- Never acts on a ruling: no implementation, no PR deletion or closure, no thread resolution that stands in for a fix, no dispatch. **The only writes are the ruling comment and the explicitly marked rejected-draft record** (see the qualification bar for what the second is and why it cannot stand in for the first), **neither in a review thread a person other than the owner is in**; no held reply is posted and no thread resolved (*Held replies*).
- Never asks a question with a documented default, a ruling that retires it, or one real option.
- Never merges, and never treats a ruling as merge authority — a "merge A first" ruling is recorded and handed to whoever invokes `merge-stack`.

# Output

The report below is the walkthrough's record, printed before the report `references/operator-output.md` shapes, whose *Needs you* carries the open owner action items and anything unanswered. Alongside it, return **the posting identity observed for the first authored write of each write kind through each `(transport, credential)` pair this pass used — rulings and rejected-draft records alike**. A pass where every item was discarded or left undecided writes no ruling and still writes rejected-draft comments, so keying the read-back on rulings would return nothing and drop the pass's only identity evidence; the posting-identity rule covers every authored write, so the evidence does too — one entry per pair, carrying every kind observed through it; not one per pass, and not one ruling per pair (NOTES: what returning only a pair's first ruling drops). Report `unestablished` for a transport, or a kind, with no read-back write; return nothing only where **no authored write of any kind** was made — keying that on rulings is what the rewrite above removes, and leaving it keyed on rulings would reinstate the drop in the one case the rewrite exists for. Read each observation back from the written comment rather than assuming the caller's answer — a ruling can be the first authored write through a transport the caller has not used, so it is evidence the caller cannot derive: it updates the posting-identity checkpoint and can re-open a provisionally unavailable review trigger (`references/posting-identity.md`, *The review trigger*).

```text
## Decisions settled

1. <decision> — <ruling> — recorded at <URL> (write id <id>; complete record approved: yes / no) — next owner: <skill or person>

## Declined to ask

<count>, with one line each: the item and why it was not asked (documented default applied / already ruled / derivable from evidence / **mooted by <ruling>**).

Keep "mooted by <ruling>" distinct from the other three reasons: those say the decision was never worth the owner's attention; this one says it was, right up until their own answer retired it — and it names the ruling that did it (NOTES).

## Owner action items

- [ ] <action> — <where> — <why only the owner can>
- [ ] post, then resolve if still open — <thread URL> — <fix SHA, or the ruling it records> — <a person is in the thread, the thread is resolved, the thread or an author's type could not be read, or the second ask left it unposted>:
  <the full text to post>
  <each comment posted since the fix, or that the owner has not seen, or none>
- [x] <action> — <where> — done: <how the hold ended>, recorded at <URL>

## Unanswered

<asked but deferred, or the session ended mid-walkthrough — each with where its rulings would go>
```
