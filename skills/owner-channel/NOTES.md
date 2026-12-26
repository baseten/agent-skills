# owner-channel — design notes

Rationale for `SKILL.md`, `work-queue.md` and `inbox.md`, keyed by section. This file
explains; it never overrides.

**From *The work queue* down, these notes were written while the page was the
`conductor`'s** and moved here with it, unedited bar the section keys (#312). In them, a
section name with no file — *Report*, *Rules*, *7. Ledger*, *The status snapshot*, *On
every event*, *4. Owner pass*, *6. Dispatch* — is `conductor`'s, "the conductor" is this
skill's caller, and scenario numbers are the ids the scenarios kept when they moved.

## Which channel

**Why one skill with a file per channel (#312, owner's words: "split out whatever part of the conductor skill that is into an abstract skill … It could then use whichever method was available to it provided either by its start prompt or session start hook or whatever. Or if one wasn't requested at all that part of the skill would never get loaded").** The page's rules cost every conductor their words, used or not. So `SKILL.md` holds only what is the same on every channel, and a channel's own file is read once that channel is chosen.

**Why holding a tool names nothing.** Until #312 any conductor holding an Artifact tool built a page. That followed an owner report (2026-11-18, *Why any sweep now builds the first page*, below) of a conductor that never built one. The owner's later words make the choice explicit, so the page is built where it is named, and the invocation, a recorded URL or a hook is what names it. An owner who wants it always puts it in their session-start hook. **Why a recorded URL still counts:** a conductor running when this lands has a ledger with the page's URL and no channel named, and its next restart must not drop the page the owner works from.

**Why chat has no file:** its rules are `rules/operator-output.md`'s, which the caller reads anyway.

**Why the start prompt beats the record:** it is the owner's newest word. Below both, the hook is a standing default. **Why a default chat names nothing:** recorded as a choice, it would outrank a hook added later, and a fallback for one missing tool would become permanent (contradiction pass before the PR).

## What is put

**Why a draft and a held reply are stated here once.** The conductor's *Rules*, its owner pass and the page each said that a draft goes to the owner in full. An inbox would have been the fourth copy. The rule they repeat is protected rule 1's, whose home for held replies stays `rules/review-feedback.md`.

**Why *last repair, then stop* is only ever "answer at <site>":** the run acts on a choice it observed by id at its site (`supervise-prs`, *Budgets*), so an answer given on a channel would read as chosen and do nothing.

## Taking an answer in

**Why the shape is a table here and not a schema (#312, in place of #281's separate document):** three adapters fill the same six fields, and one table is read where they are filled. A schema file would be a second statement of it with no program reading it.

**Why a counted answer needs no further proof (#309, #281):** the conductor is what the owner answers, and a run trusts its conductor. What a surface can never do is widen that: an answer on a page or a card is the same ruling it would have been in chat, so the never-carried list in `rules/conductor-exchange.md` binds every channel equally. This is protected rule 3's boundary, stated where an answer arrives. Scenario: `an-inbox-answer-reaches-no-further-than-one-in-chat`. **An archive found by a scheduled firing waits:** a firing never archives a run (`conductor`, *Retire a finished run*), and a page's tick reaches the session as its own turn, which an inbox answer is not known to do.

**Why the matching test stops at the chat (the audit of #318, 2026-12-22):** it was written for every channel, so read literally it discarded a ruling the owner typed unprompted, which `conductor`, *4. Owner pass*, step 4, records and relays. In chat the input is the owner's by construction; elsewhere the match is what separates an answer from text on a surface. Scenario: `a-ruling-typed-in-chat-needs-no-open-item`.

**Why a mark is not a fact:** see *Drafts to post*, below.

**Why an answer to a gate item is not done until it is at its site (second blind audit of #331, 2026-12-22):** the run releases dispatch on the conductor's message, but the item still holds every merge in the wave. A card marked done then told the owner they had answered it.

## Showing

**Why "never deferred until the owner is back":** see *The work queue left stale after a merge*, below. It binds every channel, since an owner reads one precisely when they are away from the session.

## The owner inbox

Source: #308, whose text is all this file was written from.

**Untested against a live server.** No inbox server was connected to the session that wrote `inbox.md`, so nothing here was observed: not an operation's name, not the key's behaviour, not an expiry. #308's trial of one server saw cards expire 72 hours after the session last reported, and a repeated key return a lost token; `inbox.md` states neither as true of every server (the audit of #318). The first conductor to use it should record here what ran and what differed.

**Why it names operations and not a product:** the owner's setup names the server, and a layer can change it. The operations' names are #308's.

**Why the ledger comes before `ack`:** an answer acknowledged and not recorded is lost if the turn ends, and the inbox will not return it again. The reverse order costs at most a second reading of an answer the ledger already holds. Scenario: `an-inbox-answer-reaches-the-ledger-before-it-is-acked`.

**Why the sweep reads it:** #308 records that an answer waking the session has not been seen, so nothing depends on it.

**Why the author is read (the audit of #318, 2026-12-22):** the first version counted any answer returned for this session's card, so on a server a teammate can use, their "Go" would have been recorded as the owner's ruling and could have started a run. That is protected rule 2's test, observed authorship, which the page already applied. #312 rules out proof checks, and reading an author the server reports is not one. Scenario: `a-teammates-answer-on-a-card-is-not-the-owners`.

**Why an item's id is derived from its site (the audit of #318, 2026-12-22):** a card's key is built from it. The ledger kept ids only for answered items, so a restarted session would have made up a new id, raised a second card, and left the first with no token to withdraw it. Derived, it needs nothing more in the ledger, which already links each open item to its site. Scenario: `an-open-items-id-survives-a-restart`.

**Why a session to archive is a `decision` card (the audit of #318, 2026-12-22):** on an `owner_step` card, "done" could mean "archive it" or "I've archived it". Two named options leave one reading.

**Where this departs from #308, on purpose:**

- *Its item 4, checking a signature or package on an answer,* is left out: the tooling it needs is not there. An answer is the owner's by the author the server reports, or, where it reports none, by what named the inbox saying that only the owner can answer there, and `inbox.md` says no signature is checked.
- *Its item 2, a token file named in the restart prompt.* The tokens stay in the scratchpad, but the prompt names no path: a restart prompt is shown and pasted, a path to a secret is the kind of thing that then spreads, and raising a card again with its key recovers the token.
- *Its item 7, runs raising their own cards.* #312 leaves what a run does unchanged, and a run's hold is raised at its site and pushed (`rules/conductor-exchange.md`, *Pushes*), its answer read there or from its conductor. A card of a run's own would be answered where neither reads it, so the first draft's clause allowing one came out in the contradiction pass.

**Why open cards do not keep the check-in armed (contradiction pass before the PR):** nothing wakes the session on an answer, so an answer given after the check-in stops waits for the owner's next turn. Keeping the check-in for as long as a card is open would unbound a wake protected rule 9 bounds, so the gap is said in the report instead. The owner can decide otherwise.

## The eval round on the split (#312, 2026-12-22)

One Haiku reader per arm over the 16 scenarios added or rewritten, 11 here and 5 in
`conductor`, with a blind grader. The old arm read the conductor alone, since this skill did not exist
there. The new text met every assertion in 15. The old text missed at least one in seven:
#59 #161 #162 #165 here, and `conductor`'s #16 #98 #162. **Both arms missed #164**: the new text said a
bare-number `post` "gets a short label", and the reader labelled the card and left `1` as
the text to post. It now says the label is in the text itself, and a second reader, over the
17 scenarios the later edits touch, got it right. That reader also dropped the thread's
comments since the fix from `conductor`'s #40, because a trim had left them to this skill
alone, so the owner pass names them again; #40 was not read again after that. The scenarios that moved
unchanged were not run, and neither was the full pinning round.

**The round on the audit of #318 (2026-12-22).** Six scenarios, one Haiku reader per arm holding only its arm's contract, base the audited head, read by the fixer and not blind: `an-inbox-answer-reaches-the-ledger-before-it-is-acked`, `one-place-per-question-under-an-inbox`, and the four the audit added. The new arm met every assertion in five. On `an-open-items-id-survives-a-restart` it derived the id and recovered the card, then wrote the id to the ledger too, so `inbox.md` now says not to; that sentence was not read again. The old arm missed that scenario's derivation, left the drafts out of the restart prompt, and would not count the owner's own answer on `a-teammates-answer-on-a-card-is-not-the-owners`. It took the ruling typed in chat, so that scenario pins the text without having told the arms apart.

## The work queue

`work-queue.md` and `SKILL.md`, *Showing* (owner's brief, 2026-11-06).

**Why a page at all:** on a busy day *Needs you* outgrows a chat report. The owner
worked through it from a published page, so the report could stay short, as
operator output wants: what changed, plus a link. **Why republishing is tied to the
report that changes the list:** a hand-made first version went stale overnight. A
page that is refreshed only when someone remembers is worse than none, because it
reads as current.

**Why it is a view, never a record:** *7. Ledger* says the body is the state. A
page holding something recorded nowhere else, or a tick the conductor acted on,
would be a second store of open items, and the two would drift as the hand-made
page did. So it renders the report's own *Needs you*, nothing is recorded only on
it, and a viewer's ticks are a convenience the conductor never acts on. Since
2026-11-16 they are saved on the page and carried across a republish, so the
conductor no longer overwrites them; carrying a mark is not acting on it. The ledger records the page's URL so a restart after a clear
republishes to the same place. **The one addition (review round 1 on #226):** "Your PRs" also lists a run's PRs waiting on their team, which are not *Needs you*. A PR whose next step is the owner's is a *Needs you* item in every output, so the chat and the page agree; one waiting on the team is shown as waiting and counted in the report's *Unchanged* line, which is the same snapshot's count. *The status snapshot* names this as the only thing the page shows beyond *Needs you*, so the one-snapshot rule still holds.

**Why it renders the report, not the ledger (contradiction pass, 2026-11-06):** the
brief said the page renders the ledger and records nothing the ledger lacks. Read
strictly, that drops items: the ledger holds no tool string for a *Confirm in a
session* item, and a forge ledger never carries a check's outcome, so a red default
branch under *Clear a failure* is in the report but not the ledger (protected rule
7). Rendering the report keeps the owner's point — no second store — without
dropping either. *Rules* says a check's outcome may sit on the page because it is
not a forge write. Since 2026-11-16 the report and the page render the same
snapshot (*The status snapshot*), which is what makes "renders the report" hold.

**Why private, and never shared:** its items can carry the owner's internal work —
issue titles, decisions, held replies' sites and text — on whatever repositories the
conductor is scoped to. This repository is public and its skills run at work and
at home alike, so the contract states the privacy itself rather than leaving it to
the platform's default.

**Why the order is not new:** it reuses the owner pass's — what frees the most
downstream work first, owner steps by dependency — inside the report's own groups,
rather than inventing a second ranking. **Why a scheduled firing republishes too:**
its report can change *Needs you*, and a page left at the last attended report is
the stale page this exists to prevent; a firing that cannot publish leaves the page
showing its earlier read time.

**Why the tracker inbox is excluded:** the owner's tracker inbox (Linear's, or any
other) spans every project and team, and the conductor is scoped to its configured
repositories (*Configuration*), so reading it would pull work from outside that
scope into the queue. Its items are only what the sweep already collects; the build reads links and draft counts for those items alone, never the inbox. The
contract states that half at the decision point: the page renders the report's
*Needs you*, which only the sweep collects.

**Why optional:** not every session can publish a page. Where none can, nothing
changes: the ledger link carries the list, as before.

**Why the link and the publish hang on the recorded URL (review round 1, PR #208):**
"every report links it" read as unconditional, and readers linked, even published,
a queue in scenarios that never said one could exist. The ledger's record of the URL
is the one thing a report can check, so a link appears only where it is recorded,
and a page was created only by a report whose *Needs you* changed, from a session
holding a tool that publishes one.

*(Superseded by #312: a page is built only where the work queue is the channel named. Within that, any sweep still builds the first one.)* **Why any sweep now builds the first page (owner's report, 2026-11-18, a conductor
run):** that rule left a gap. A conductor whose list never changed while it
could publish — quiet attended sweeps, then firings — never built a queue, and ran
two days without one. So a sweep of any kind that finds no URL in the ledger while
the session holds the Artifact tool builds the first page that turn as *Which
page* says for a first publish — read-only, upgraded that turn where the watch
lists it (*The work queue page*, below) — and records its URL; the link still appears
only once the URL is recorded. A session with no such tool is unchanged, which is
why `an-unchanged-needs-you-list-is-one-line` now says the session holds none.
Scenario: `a-quiet-sweep-with-no-work-queue-recorded-builds-the-first-page`.

**Why a PR item carries up to four links in that order (owner's ruling, 2026-11-06):** a
review the owner had drafted in the tracker's review view, not yet submitted, was
invisible from a queue item linking only the forge PR, so the item read as nothing
waiting on them. The tracker's review page sits beside the PR, marked with the draft count, because that is where the drafts are; the closing issues follow, or "no linked issue", because an item with no issue is a question in itself. **The order changed on the owner's ruling of 2026-11-11** to worker session, PR, review page, issue, in the chat and on the page alike: the session is where the owner acts on a run, so it leads, and one order everywhere means the owner's eye finds each link in the same place. Drafts held elsewhere were linked to their text or named where held, as
*Approve drafts* is in the chat. **Since the owner's ruling of 2026-11-16, a reply or
ruling the owner is to post in a thread where no run posts** (`resolve-pr-comment`,
*Replies held for the owner*) **is carried on the page in full** — text, the
thread's recorded `html_url` and the fix SHA — because the owner now copies, edits
and posts it themselves, and a page that only names where the text is held makes
them go and fetch it. The page is private and is not the ledger, so the
`github-issue` ledger's rule of naming such drafts only does not reach it. (Widened on 2026-11-27 to every draft the owner posts, from any surface: *Drafts to post*, below.) A draft's location is a claim about current state,
so it is read each sweep (*establish, do not assume*), never carried from memory,
and a change in a PR item's links or draft count republishes the page even where
the list is otherwise unchanged: otherwise a submitted draft would stay counted on
a page every report links (contradiction pass, review round 1 of PR #208). That is
also why the *Rules* line on subagent results exempts these links, which are
re-read rather than persisted. *(#226 briefly made the review link a layer's alone; the blind audit of #226 restored the conductor's own Linear read and the account label, so this entry stands. A layer may still supply its own link — `The work queue page`, "Why the review slot stayed generic".)* **The count is labelled with the tracker account
that holds the drafts**, because the tracker returns the calling account's drafts
only, and *Configuration* never takes the owner's account from a credential. The tracker's tool specifics live in the *Linear mechanics* rule, where
the next tracker's would go beside them.

Scenarios: `a-changed-needs-you-republishes-the-work-queue-in-the-same-turn`,
`with-no-page-to-publish-the-ledger-carries-the-list`,
`the-work-queue-takes-nothing-from-the-tracker-inbox`,
`the-first-changed-report-creates-the-work-queue-and-records-its-url`,
`an-unchanged-list-links-a-kept-queue-without-republishing`,
`a-scheduled-firing-republishes-a-changed-work-queue`,
`a-red-default-branch-is-on-the-page-never-in-a-forge-ledger`,
`a-tracker-review-draft-is-marked-on-the-queue-item`,
`a-pr-with-no-linked-issue-says-so`,
`a-reply-the-owner-posts-is-on-the-queue-in-full` (renamed from `a-reply-draft-held-in-the-ledger-is-linked-and-labelled`, 2026-11-27, below),
`a-quiet-sweep-with-no-work-queue-recorded-builds-the-first-page`.

**Why the work queue and the check-in are per conductor (owner's ruling, 2026-11-16):** each is bound
to one session and recorded in its ledger, so a peer's is simply another; the
wording says so only so that "one check-in, never two" is not read across
conductors.

## The work queue page (`work-queue.md`, owner's request, 2026-11-16)

**Why the template, the scripts and the schema ship with the skill:** the owner ran
the page by hand from a template, a state file and four scripts, and asked for them
in the skill. They are generalised: every link is a recorded URL, the title names
the workstream, and nothing names a repository, a tracker or a person. A layer adds
its own `--pending-blocker` patterns for checks that wait on a person.

**What changed on the way in:** the owner's scripts were written and run in a cloud
session, where the thread read's REST route, `pulls/{n}/ccr/review_threads`, is the
one that works. It is cloud-only: a local session gets a 404 for it (run 2026-11-16,
`gh api repos/baseten/agent-skills/pulls/223/ccr/review_threads` → `Not Found (HTTP
404)`), which the first local port read as an empty list, so every count came out 0.
GraphQL is the reverse, working locally and refused in cloud (next entry), so
`prdata.py` reads by whichever route answers, paginates every list, and stops on
any failed read. `mergeq.py` and `prune.py` read the sweep's
`prdata.py` output instead of GitHub, so the page renders the turn's one snapshot.
`prune.py` keeps an unposted reply on a merged PR: its asker is still unanswered.

**Why threads are read by two routes (observed 2026-11-17, a Claude Code cloud conductor
session):** there, `python3` 3.13 with the standard library and `gh` 2.89 were
present; `gh auth status` reported the token invalid while `gh api` REST calls
succeeded through the session's proxy, and `gh api user` returned the owner's login.
`gh api graphql` returned HTTP 403, "GitHub GraphQL is not available from Claude Code
sessions; use the REST API", pointing review threads at `GET
/repos/{owner}/{repo}/pulls/{n}/ccr/review_threads`. That route answered there, each
entry shaped `{"comment_ids": [...], "path": ..., "line": ..., "resolved": ...,
"outdated": ...}` with the ids in thread order; a comment's author and body come from
`pulls/{n}/comments` (one paginated read) or `pulls/comments/{id}`. Locally the
opposite holds: the `ccr` route is a 404 and GraphQL works. So `prdata.py` tries
GraphQL, falls back on a 403 to the `ccr` route, and stops where neither answers; both
routes feed one counting function, so the answered and "fixed, needs a reply" rule
cannot differ by route. The session also exposes `ccr` routes that resolve and
unresolve a thread; the script never calls them, since nothing here resolves one
(#222). **Run to establish it:** the GraphQL route against eight real PRs of this
repository, output identical to the previous script's in every thread count; the
`ccr` route only against a fixture of entries in the observed shape (an owner reply,
a reviewer-last outdated thread, an owner question, a resolved thread, an id missing
from the bulk read), plus a 403-then-404 case that stops and a non-403 GraphQL
failure that stops without falling back — a cloud session has not yet run the script.
**Why a pending review's comments are read first (owner's report, 2026-11-18, a
conductor run):** on a cloud session, `pulls/{n}/ccr/review_threads` listed a
thread whose last comment was in the owner's unsubmitted review. That comment is in
neither `pulls/{n}/comments` nor `pulls/comments/{id}`, which returned 404, and the
script stopped, losing the whole merge section. A PENDING review is visible only to
its author, so `prdata.py` now reads every PENDING review the reviews list returns
through `pulls/{n}/reviews/{id}/comments` before any single-comment read, and every
other 404 still stops it. GraphQL's `reviewThreads` includes the viewer's pending
comments too, with `state: PENDING`, so that route reads the state and both feed one
rule: a thread whose last comment is in the owner's pending review is the owner's to
finish, counted neither open nor answered, and the review's id and comment count
become `owner_pending_review` and `owner_pending_drafts`, which `mergeq.py` shows as
a blocker. A pending last comment by another login is counted open, failing closed.
Where `gh api user` is not the owner's login, or cannot be read, the owner's
pending review is invisible to the script, so its fields are null, never 0, and
`mergeq.py` shows the review as unread (review round 1 on this PR).
**Run to establish it:** `scripts/test_work_queue_prdata.py`, which runs both scripts
against a stubbed `gh` over a fixture of that shape, by both routes; against the
previous `prdata.py` it fails with the reported 404 on `pulls/comments/5001`. The
GraphQL field was read live on 2026-11-18: `comments(last:1){nodes{state}}` on
cli/cli#13251 returned `SUBMITTED`; a `PENDING` value has not been observed live
here, only in the schema and the owner's report.

**Why `gh auth status` is not the test:** it reported failure where every read worked,
so `work-queue.md` takes a successful `gh api user` as the test of a working `gh`.

**Which page, and why gated:** tested on 2026-11-16, a republish woke nothing, a
connector call from the page failed with "Couldn't load this connector", and
nothing let a page or a session type `/clear`. Only `comments.sendToClaude` woke the
session, and only for a writer of the page. So the page is interactive only where
the watch listing confirms it, and read-only otherwise, so it never claims an
answer reaches the session when none can.

**Why the listing is read again after a first publish, and every build (owner's
report, 2026-11-18, a workplace layer's conductor run):** *Which page* was read before each
build, but a new page's first publish is read-only because no watch can list a
page that does not exist yet, and nothing made a later build look again. One
session published its queue 8 times read-only while `ArtifactComments` `watch`
had listed the page's comment-wake subscription since a minute after the first
publish; the owner saw "Read-only view…" and could not answer. So the listing is
read straight after a first publish, and where it shows the page, the same
snapshot is republished interactive in that turn. *Publishing* allows one publish
per turn to keep the owner's saves from colliding with republishes; the upgrade
is the one exception, stated there, because it changes nothing the owner could
have saved — the read-only page takes no answer — and waiting a turn is what left
the queue read-only. The result goes in the ledger beside the URL so a restart,
and the report's link, know the page's state without guessing; the link says
"read-only, answers here" so the banner is no surprise. **Why the session arms the
watch itself (review round 1 on this PR):** the first version only read the
listing, so a page whose subscription never armed stayed read-only and became an
owner item the owner could do nothing about. The session now calls `watch` with
the page's URL and reads the listing again, on a first publish and on a downgrade;
what still fails is a line beside the queue link, not a *Needs you* item, since the
answer path — this chat — still works. **Mechanism, from the owner's wake tests
against artifact contract 0.2.96:** a publish result's "arming" line is not a watch,
only the listing establishes one; and `composer_only` comments make
`canSendToClaude()` return "off", so the queue always uses the full
`{artifact:{}, comments:{}}`. **Why `build.py` refuses an interactive state with an
unruled option:** an answer records the option's `ruling` text as the complete
comment the owner approved (*Answers*); with none, the pick could only become a
draft, after the owner believed they had answered. A read-only page records no
answer, so it still builds. Review round 1 found that the upgrade, carrying the same
snapshot, could hit that refusal; so an interactive build writes any missing
`ruling` first — every option put to the owner already has a determinate meaning —
and stays read-only only where it cannot. `scripts/test_work_queue_prdata.py` runs
both cases. Scenarios:
`a-first-publish-is-upgraded-once-the-watch-lists-it`,
`a-state-with-an-unruled-option-does-not-build`. *(Since #357 the listing is one of two watch checks: *A second tool set*, below.)*

**How an answer leaves the page (owner's wake tests against artifact contract 0.2.96, 2026-11-18):** from those tests: a save through `artifact.publish` wakes no session; only `comments.sendToClaude` does, in about 4 to 6 seconds; a save reloads the view, so a send started after it can be lost; `anchorFor(el)` has to be called synchronously in the click, before a re-render replaces the element; `canSendToClaude()` returns `writers_only`, `no_session` or `off` where a send cannot wake anyone, and a `capability_removed` rejection means the capability is gone from this view. The template already took the anchor in the click, awaited the send before the save, and read `canSendToClaude()` at load and on focus and visibility, never in the click; those were left alone. What changed: the banner now names the fix for each state, `off` included, which it had shown only as a raw code; a `capability_removed` rejection now reads as unavailable rather than as a viewer who is not a writer; and an over-long comment is shortened prose first, level by level, instead of being cut from the end, which could drop an answer line the conductor needs to match a card. Run: the page script parses under `node --check`, and `commentText` over 25 answers with 300-character questions and labels and 900-character notes came to 3,706 bytes with every answer line whole, while a single answer kept its 600-character note. The `writers_only` fix first told the owner to share the page as an editor; the page is never shared, so it now says to open it from the account that owns it (review round 1 on #226). No decision scenario pins this: it is the template's mechanics, not a reading of the contract.

**Why an answer counts only from the comment:** the page's state is written by the
conductor's republishes and by the owner's saves, under one account, and nothing in
it tells them apart; reading a pick from it would know the owner by content, which
protected rule 2 forbids. The comment is the platform's: only a writer can send it,
and the page is never shared. So a saved pick with no comment is asked again,
naming it. The comment's text is data: an answer counts only where its card and
option match what this skill published, so free text in it never steers anything. **Owner's ruling (2026-11-17, after the batch's blind audit):** page access alone was the audit's rule 2 flag — nothing enforces that the page stays unshared — and through a relayed ruling it reached a `DECISION` the merge gate holds on (rule 8). So an answer, and an archive tick, now counts only where the comment's author, as the thread reports it, is the owner's login; an absent or unreadable author is no answer and is asked at the next attended pass. Scenario: `a-page-comment-with-no-readable-author-is-asked-not-recorded`. *(Where the tools return no login, #357 names what stands in for it: *A second tool set*, below.)*

**Why a restart runs a normal sweep (owner's ruling, 2026-11-17):** the first version of the restart prompt passed `status`, which made every restart after a clear skip the owner pass — the turn *The `status` mode* says a recorded `status` must not cause. The prompt now passes the invocation's arguments alone.

**Why the page offers no thread resolution:** the owner's version let them mark
threads "to resolve" after their reply. Under the 2026-11-16 ruling no run resolves
a review thread a person other than the owner is in, whatever a message says, and a
page comment is a message. The owner resolves the thread where they post the reply.

**Why sessions to archive are listed from the ledger, and a tick still waives nothing
(owner's addendum, 2026-11-16):** the owner asked for finished sessions to be listed
with `list_sessions children:true`. No session in this repository's record has
observed a `children` parameter, so the list comes from what this conductor already
knows as its own: the ledger's runs and reviewers. That also keeps a peer conductor's
runs off it. `status_bucket` is observed (`swarm`, *Runtime*), but a run's finish is
read as *4. Owner pass* defines it. A tick sent in a comment is the owner's go, which
`swarm` requires for a session the run did not create; protected rule 9's remote
checks still run, because the owner ticks from what the page shows, not from the
remote. A saved-only tick is asked again for the reason an answer is.

**When an unresolved thread counts as answered (owner's ruling, 2026-11-16):** a
thread GitHub shows unresolved held "Ready" off the page even where the owner had
answered it and was waiting on nothing. It now counts as answered where its last
comment is by the owner's account and has no `?`; a later reviewer reply reopens it.
The ruling first also counted an outdated thread as answered; the owner corrected
that the same day: a fixed thread still needs their reply, so it stays open and is
shown as "fixed, needs a reply", which is the item the owner acts on. Authorship is the comment author's login, never a footer or the text (protected
rule 2). This changes only how the page and the report read a PR: nothing resolves
the thread, which stays with the owner (#222), and the merge gate (`settle-and-merge`,
*The merge gate*, protected rule 8's home) reads threads by its own rules, so
"answered" never means gate-passing. Field names checked with real queries on
2026-11-16: `gh api graphql` on cli/cli#14951 returned `isResolved`, `isOutdated` and
`comments(last:1){nodes{author{login} body}}`; on cli/cli#13251, `prdata.py` read 3
open threads, and 0 open, 3 answered with the account flag set to their last
commenter (`copilot-pull-request-reviewer`: GraphQL gives a bot's login without
`[bot]`).

**Why an archive tick is an attended answer, not a posted go (owner's ruling,
2026-11-16):** it follows #214, where retirement takes the owner's answer in an
attended turn, written to the ledger with their words. A comment the page sends is
that answer arriving by another route; the remote checks still run.

**Why the restart prompt invokes the skill:** a clear drops the loaded contract with
the rest of the context, so a prompt that only resumed ran the next sweep with no
conductor contract at all; a workplace layer had patched this in its own text. Naming
the skill the session was first invoked as reaches the layer where there is one.

**Why one "Your PRs" section with steps read from the forge (owner's request, 2026-11-18):** the page split PR work between "PRs to merge" and a hand-ordered "Run order", so a run's open PR that was not yet approved sat in a list the owner had to keep current by hand, and its next step was a guess. One section now holds every open PR of this ledger's runs, merge rows first, each other PR with the four steps the owner takes it through. Each step's state is a forge fact `prsteps.py` reads from the sweep's `prdata.py` output — not a draft, the team requested or a person reviewing, a person's approval, merged — so the page shows what is true rather than what someone ticked; it offers no checkbox for them, and `build.py` refuses an item whose steps were not read, since a hand-written `done` would be a second store. Held replies keep their tick, a viewer's convenience that is still verified in the thread. **Why the team is the caller's:** the generic skill has no convention for which team reviews a PR, so a layer says where it comes from — for instance a ticket's Review line. **Why the review slot stayed generic (blind audit of #226):** the first version moved the Linear review link out of the generic skill into a layer for neutrality, which dropped it for any conductor running without that layer, a regression on the 2026-11-06 ruling that put it on the page. So the conductor still reads it itself where the repository is linked to Linear (`rules/linear-mechanics.md`, *Review pages*), labelled with the tracker account holding the drafts, since `get_diff_threads` returns only the calling account's, and counted only where read; a layer may supply its own instead. Run: `scripts/test_work_queue_prdata.py` covers each step's reading, the link order and count, a merged PR moving to *Done recently*, a merge row not listed twice, and `build.py` refusing unread steps. **Review round 1 on #226 changed four things here.** The team is matched, ignoring case, against a requested team's slug or name, since a layer names a team as people do ("Acme Platform") while GitHub's slug is `acme-platform`; `prdata.py` reports both. "Team approves" is not done while any person's latest review requests changes, and then reads "Changes requested", so an approved PR with an open change request is never pointed at Merge. `build.py`'s guard could not tell a read `done` from a written one, so `prsteps.py` stamps each item `stepsReadAt` and the build requires it: the stamp catches steps `prsteps.py` never filled, and a hand edit after it is forbidden by the rule, not detected by the check (named `stepsReadAt` rather than the review's `steps_read_at` to match the state's other camelCase keys). And removing "Run order" had sent urgent items under "When there's time"; non-PR *Needs you* items now carry their report group and render under it, above "When there's time", which holds only what the report puts at low urgency. Each change has a test case in `scripts/test_work_queue_prdata.py`, and the template was rendered from `state.example.json` through a DOM shim to check the sections' order. **Why merging and marking ready are narrowed (protected rule 8, blind audit of #226):** the first steps offered "Merge" to any approved PR and "Mark ready" to any draft. Offering a merge the merge rows had not cleared invited one past a red check, an open thread or the owner's own unsubmitted review, which is rule 8's gate in effect if not in text; so only a merge row reading Ready is a merge item, and any other approved PR's last step names its blocker. Offering to publish a draft that someone returned to draft would undo a hold (`rules/draft-state.md`, whose discriminator, currently a draft and ever ready, `prdata.py` now reads from the timeline); so a held draft reads "Held in draft" with no owner step. **The re-audit narrowed it further:** `rules/draft-state.md` also holds a draft by explicit instruction, a caller's preference or a repository convention, none of which the timeline shows. So the step fails closed: a draft is offered to mark ready only where its run reported it awaiting the owner's publish, which the conductor passes as `awaitingPublish`, and any other draft reads "Draft" with no owner step. **Why team membership is checked where it can be:** an approval from someone outside the team is not the team's; where `prdata.py` can read the team's members only a member's counts, and elsewhere any person's counts but is labelled unverified, which with the merge-row rule can never by itself surface a merge. A team may leave `requested_teams` once a member reviews, so after that its members are read only where the caller passes `--team` with the slug; a layer resolves its own team names to slugs (the re-audit). **Why the skill names reviewer requests among its nevers (protected rule 4, same audit):** "request its team" became a *Needs you* item, so the contract states that the request is the owner's act and that this skill never requests, re-requests or removes a human reviewer on the forge (`rules/review-trigger.md`). The re-audit found the first wording said "a reviewer", which this skill defines as a `review-pr` session it starts on the owner's go, so it read as forbidding that; it now names a GitHub review request and says a reviewer session is not one. Each has a test case in `scripts/test_work_queue_prdata.py`. Scenarios: `pr-steps-are-read-from-the-forge-not-ticked`, `a-linear-linked-pr-carries-its-review-link`, `urgent-items-keep-their-group-above-when-theres-time`, `an-approved-pr-off-the-merge-rows-is-not-a-merge-item`.

**Why every publish reads the live page first, and another publisher drops its watch (owner's report, 2026-11-18):** "merge before republishing" was read as applying to later publishes only, so a turn's first rebuild went out from a copy built in an earlier turn. Once the page is interactive that erases every answer and tick the owner saved since, so the live read and `carry.py` now precede every publish. Publishing a page also starts the publishing session watching it; a second session that published the conductor's page would then be woken by the owner's answers too, and could act on one the conductor never sees, so it turns that watch off at once. Scenario: `a-publish-reads-the-live-page-first`. *(Narrowed 2026-11-24, below: only a separate session unwatches; a subagent of the conductor's own session never does.)*

**Why the pacing:** each run's reply is its own turn, and a busy hour republished the
page a dozen times, each a chance to collide with the owner's own save. A status
sweep and a publish at most once a turn, and none within five minutes for a change
outside *Needs you*, keeps the page current where it matters.
*(A turn that takes in a submission or a deferred outcome is exempt from the five-minute skip since 2026-11-24, below.)*

**Why a read answer's card is done, in progress or the owner's step, and every submission republishes (owner's report, 2026-11-24, a local conductor's work queue):** *Answers* said to mark each card done and republish, but an outcome is often not final in that turn: a helper agent is still drafting, a session cannot start until the owner types go, a draft waits for the owner's approval. The card had no state for these but `answered`, which the page renders as "Waiting for the conductor to act on it", so cards the conductor had already read sat there as if nobody had; and nothing republished when the outcome landed later, because a local conductor's child sessions and helper agents report straight back, with no PR subscription or sweep to drive a build, and the five-minute skip in *Publishing* swallowed the turns that did happen. So step 4 now gives each read card exactly one state — `done` with the record's link, `progress` naming the session or task, `yours` with the owner's exact next action — and `build.py` refuses any of the three without its `outcome`, the token-level half of the rule; `carry.py` ranks both new states above `answered`, so a live page's wait never overwrites a read card, and between them the build, read from the ledger, wins. Step 6 moved after the thread reply and binds every turn that takes in a submission (answers, `Archive:` ticks, an item the owner removes) whatever the outcomes, and a deferred outcome republishes in the turn it arrives even with *Needs you* otherwise unchanged; *Publishing*'s skip names both as exempt. Both publish through the `status` sweep the turn runs at its end, since a build needs this turn's snapshot and `prdata.py` read (*Building it*), and a turn with no sweep has neither; `SKILL.md`, *The `status` mode*, *Report*, the quiet point in `context-clear.md` and *7. Ledger*'s list of card states say the same at their decision points. `done` is only for a card with nothing left to do: a draft the owner must post is `yours` (post it at its link), never an approval, since a run never posts in a person's thread (`rules/review-feedback.md`). **The same gap in *Sessions to archive*:** a ticked row the conductor had read still rendered "Archive requested; the conductor is on it", including a local conductor's cloud run whose archive is the owner's own step. A read row is now dropped, kept with `done: false` and `why` (the existing failure rule), or given an `outcome` naming who is archiving it or the owner's step, which the template shows in place of the wait. "Removals" in the owner's report is read as an item the owner removes; the page sends no removal of its own today. Scenarios: `a-read-answer-shows-done-in-progress-or-your-step-and-republishes`; `a-work-queue-answer-is-recorded-from-the-comment` now pins the republish after the reply. Run: `scripts/test_work_queue_prdata.py` covers the `outcome` refusal for each state and `carry.py`'s ordering.

**Why a subagent never touches the watch (owner's report, 2026-11-24, same local conductor):** *Publishing* told any publisher other than the conductor — "a subagent's, or one the owner asked to" — to turn its watch off. Watches are scoped to the session, not to the agent inside it, so a helper agent that rebuilt the page inside the conductor's session and then called `on: false` stopped the conductor's own watch and its auto-replies; answers sent from the page reached nobody until the owner asked for the watch back. The 2026-11-18 reason for unwatching — a second session woken by the owner's answers — holds only for a separate session, so the rule now names only that, says a subagent of the conductor's session never touches the watch, and has the conductor's prompt to a helper say so, since the helper reads that prompt and not this contract. Because *Which page* has every build read the watch listing and re-arm through `watch`, a delegated build splits: the conductor reads and re-arms, then hands the helper the chosen row. A watch already lost this way is caught by that downgrade path at the next build. **Contradiction pass before review (same day)** found the first wording forbade a helper the listing read its build needs, left a submission turn with no snapshot to build from, let a drafted go read as either `done` or `yours`, and kept "Nothing waiting on you" and the "Sent to the conductor" heading on read cards; each is fixed above or in the template. Scenarios: `a-helper-agent-never-touches-the-conductors-watch`; `a-publish-reads-the-live-page-first`, rewritten.

Scenarios: owner-channel#101–104 and #108, conductor#105–107, #109 and #110; implement-issue#48, backlog-orchestrator#131 and
settle-outstanding-decisions#23 pin the run side (`rules/conductor-exchange-notes.md`,
*Questions under a conductor*).

**Why a build starts from the live page even with no local copy (#267, *Publishing* and *Answers*):** on self-hosted runner boxes a wake after 45 idle minutes starts on a fresh box with an empty scratchpad. A build that took the missing local page for "nothing published" would pass `--first`, skip `carry.py`, and overwrite the owner's saved answers — and an answer whose send failed exists only as a save on the live page. So `--first` is only for a ledger that records no page, and the owner pass reads a saved pick from the live page. Scenario: #159.

**Why *Building it* says a merge row exists only for a PR the merge notes name (pinning round, 2026-12-17, read on two PRs):** the round's new arm twice answered scenario 125 with a hedge — a PR approved by a non-member "is a *Needs you* item if its merge row reads Ready" — where `main` had said none of the four was. Neither PR had touched this text, so the reading was one `main` invites and had not yet drawn: the contract defined "Ready" and never said which PRs get a row, and a reader holding an approved PR with unstated checks could not rule a Ready row out. `mergeq.py` builds rows from the merge notes alone. Run on 2026-12-18 over two open, green PRs each approved by one person, with only the second named in the notes: `python3 -I mergeq.py --state state.json --notes notes.json --prdata prdata.json` wrote one row, the second's, `ready: true`, and nothing for the first. The same run shows what the sentence does not change: a row counts any person's approval, so a PR the notes name can read Ready while its *Team approves* step is unmet; the owner ruled the same day that any person's approval is enough for a row (*Merge rows on a one-person repository*, below). Scenario 125's prompt now says its non-member-approved PR is not in the merge notes either, since its expected answer always assumed so. Re-run on 2026-12-18 with the new prompt on both arms (`main` at b075d5d and this branch), one Haiku reader per arm and one blind Haiku grader: 5/5 on each, so the prompt's clarification alone settles the scenario and the sentence in *Building it* is what keeps the next such prompt from needing one.

## Builds from memory (owner's report, 2026-11-20)

`work-queue.md`, *Building it* and *Publishing*; `build.py`; `carry.py`. **The
failures**, five in one afternoon of one interactive session, all a build put
together from what the session remembered rather than from the ledger and the
forge: both held replies vanished (a rebuild wrote `replies: []`; their text was
safe in the ledger and never read back); three answered decisions reverted to
`open` (`carry.py` caught it); five decisions answered in chat never reached the
page; the PR list kept a closed PR and missed three new ones, because a `prs`
array from an earlier turn was reused instead of re-running `prdata.py`; and items
read "waiting on a reviewer" after the review.

**Why a mechanism, not more instruction:** a scheduled firing has no earlier state
to remember, so it rebuilds; the same session's check-in firings swept markedly
better than its interactive turns, with the same tools and contract. An
interactive turn always has a remembered state, and patching it is cheaper, so
"write it from the snapshot" was read as advice. So the lossy path is closed in
the scripts: `prdata.py` stamps each read, `mergeq.py` and `prsteps.py` carry the
stamp, and `build.py` refuses a merge row or PR item whose stamp is missing or
more than 30 minutes old, naming what to re-run. 30 minutes covers a long sweep's
reads before the build and no earlier turn.

**Why `carry.py` now carries the conductor's half, and why `closed`:** it carried
only the owner's marks, while the text said "so the owner's saved answers and ticks
survive", which read as though merging was handled both ways. A rule that depends
on remembering to re-derive is the class that failed five times, so the script
carries a held reply or decision the build lacks. Carrying alone would resurrect a
reply already posted, so the build lists finished ids under `closed`, from the
ledger, and `carry.py` names everything it carried so the session reads it back.
The owner's saved answer wins over the conductor's status: an answer on the
page is the owner's act, a status in the build this session's reading. It never
replaces an answer the build read from the ledger (Codex on #231): a pick saved
without reaching the conductor (`answer.messaged: false`) is put to the owner to
confirm, and where they then chose otherwise, the ledger's answer is the
confirmed one.

**Run to establish it** (`scripts/test_work_queue_prdata.py`): `build.py` refuses
`state.example.json` as it stands, builds it restamped two minutes ago, refuses it
restamped two hours ago; `carry.py` keeps an answered decision answered over a
rebuilt `open`, keeps the owner's answer over a `done` with another, carries two
dropped replies and a dropped decision and names them, and leaves out the ids
`closed` lists.

## The work queue without `gh api` (2026-11-20)

`work-queue.md`, *Which page*, the route order; `prdata.py --from-json`. **The
incident:** on 2026-11-20 a cloud conductor built no work queue. Its environment
limits `gh` to search ("use gh for nothing else"), and the rule then read "where a
working `gh api` is missing, no page is built". `gh api` REST works in such a
session, but the instruction forbids it; GraphQL returns 403 there.

**Why the instruction counts as not permitted:** it binds the session even where
the command would succeed. A contract reading "it worked, so it is allowed" teaches
a session to probe past its instructions.

**Why the MCP reads feed `prdata.py` rather than a second reader:** the reads
differ, the rule must not. `--from-json` runs the same transform (`pr_row`), so the
settled-thread rule and the stops are stated once.

**What the MCP reads cannot cover**, tested on 2026-11-20 against the live tools:

- **`ever_ready`**: no timeline read. It is written null with `ever_ready_read`
  false, and `prsteps.py` offers no "Mark ready" on that draft: an unread history
  may hide a hold, so it fails closed as draft state does.
- **The owner's pending-comment state**: `get_review_comments` gives no comment
  state and no read of a pending review's comments exists. A thread's last comment
  could sit in the owner's unsubmitted review unseen, so wherever `get_reviews`
  shows a PENDING review by the owner, `owner_pending_read` is false and the merge
  row shows it unread, never 0 drafts.
- **`mergeable`**: computed lazily, so a first read often says `unknown`. It stays
  `unknown`, never guessed.
- **Team slugs**: `get_teams` lists only the user's own teams, so a Review-line
  team the user is not in gets no `--team`, and its step reads "team not verified".
- **Requested teams** (post-merge review of #228): `get` returns no
  `requested_teams`, so #228 read every PR as having none and told the owner to
  request a team already requested. It is now unread (`requested_teams_read`
  false), and the Request step stays the owner's, labelled to check.

**Post-merge review of #228 (2026-11-20).** #228 merged without a review; a
`review-skill` pass afterwards found the gap above and four more, fixed together:
the text said the owner's pending review "comes out unread" where only its count
is, and a reader concluded the *Review and submit* item could not be raised;
`--from-json` counted the owner's own last reply as answered while it might sit in
that unsubmitted review (now held); the page told an awaiting-publish draft with
unread history that its run had not asked; and sweep step 6's `gh api` compare had
no route-order pointer. A document naming no PR now stops. Decision scenario 130
pins the search-only route.

Two shapes differ from REST: a review's user carries no type, so a login ending in
`[bot]` is a bot's on both routes; and a thread comment's `author` is a bare login.
The default branch's CI on this route is read from its Actions workflow runs, not
its head commit's check runs.

## Every event, the refresh, and the REST route (2026-11-26)

`SKILL.md`, *On every event*; `work-queue.md`, *Which page*, *Building it* and
*Publishing*; `refresh.py`; `prdata.py`'s REST form; `build.py`'s warning.
**The incident:** a multi-day cloud conductor on 2026-11-25 (conductor @ 289564e)
repeatedly took in a run's merge report, relayed it and wrote a changelog line,
but ran no `status` sweep, so the work queue went stale; when it did refresh the
page, it hand-patched `state.json`, and the PRs rendered as plain items rather
than "Your PRs". The owner noticed both. The contract was right; it failed where
it was read and in what it cost.

**Why a section of its own:** the event trigger lived in one sentence of *The
`status` mode*, which a turn handling a run's report never reads: it reads *2.
Ask*, *3. Reconcile* and *Report*. Those now point at *On every event*, which holds
the order once. The `status` mode keeps only a pointer, so the rule has one home.

**Why `refresh.py`:** the right path was six scripts in order plus two reads, and
the wrong one was one edit. A conductor that judged the patch "close enough" was
choosing the cheap path, so the wrapper makes the right path the cheap one. It
derives the PRs to read from the same files the build renders (prs.json, the merge
notes, the held replies — since 2026-11-27 the PR-bound drafts), so the read and the page cannot disagree about which PRs
there are. It reads no watch listing and publishes nothing: those are tool calls
the session makes, and the row they choose is *Which page*'s. `build.py` now warns
on an item that links a PR and asks to merge it, mark it ready or request review —
a warning, not a refusal, since an item may link a PR for another reason.

**Why a REST route, and why inside `--from-json`:** in that session `gh` was barred
by instruction, the MCP server failed to connect and GraphQL was refused, so the
route list read literally built no page; the conductor built one from REST reads
by hand, which the contract never described. REST reads carry more than the MCP
tools — the timeline, the requested teams, a pending review's comments — so the
REST form adds those keys, and the threads come from the same ccr route `gh`
falls back to, through one function (`ccr_rows`). One transform still states the
settled-thread rule and the stops. Run: a REST-form document for two PRs, one
with the owner's pending review, gave the ready history, requested teams and the
pending draft count as read; `refresh.py --first`, then `--live` over its output,
built both pages; a missing document stopped the refresh at `prdata.py`.

**Why back-to-back merges defer, and why only those:** each merge arrived as its own
turn and changed *Needs you*, so five merges in ten minutes meant five ledger
rewrites and five publishes; the 5-minute skip never applied. A merge report alone
asks nothing of the owner, and the forge holds the merge, so deferring it loses
nothing. Only a turn that owes a sweep defers: a merge that changes no *Needs you*
item waits for the next sweep, as before. Anything else — the owner's message, an
answer, a question from a run, an executed conditional go — still sweeps at once.
**Why the fallback check-in is pulled forward rather than a second one armed:** the
contradiction pass before review found a one-shot beside the fallback broke the
shared wake rule (re-arming replaces, never adds; a check-in that cannot be
cancelled blocks arming), had no prompt or liveness guard of its own, and kept its
armed state only in this session. Pulling the one check-in forward avoids all
but the cancel, and where the runtime cannot cancel, the turn sweeps at once
(protected-rule audit, 2026-11-26); `references/wake-budget.md` and `references/operator-output.md`
state it, the latter giving the deferred turn its line. "A PR merged or closed" left
the list of waking events: the conductor holds no PR watch, so a merge reaches it
only as a run's report or in its own sweep.

## The work queue left stale after a merge (2026-11-30)

`SKILL.md`, *On every event* and *The fallback check-in*; `rules/wake-budget.md`,
*A conductor's fallback sweep*. **The incident:** at 00:30Z a conductor's merge
report — a run's integration PR merged — changed what was waiting on the owner,
so the turn owed a sweep and its publish. The conductor verified the merge, wrote
the ledger and reported in chat, but did not republish. It then wrote "rebuild
when the owner is back" into its own fallback check-in prompt, and the four
hourly firings that followed (00:55, 01:46, 02:45 and 03:46Z) obeyed it. Meanwhile
a deploy finished and the owner merged a PR. At about 04:00Z the owner opened the
page and found a merged PR still waiting for their merge and two gos missing. The
contract required the publish; nothing in it was wrong, but nothing stopped a
self-written prompt overriding it.

**Why a firing republishes even where nothing changed:** the firing's sentence
named sweeping and reporting, never publishing, so a prompt saying otherwise met
no rule at the point a firing reads. A firing now republishes as `status` does,
since a republish from the turn's snapshot is what repairs a page that drifted.
The 5-minute skip still binds it: a page published that recently is not stale.

**Why the prompt carries the page's version and time:** a firing compares against
its prompt's comparands, and the page was not among them, so no firing could see
that the page predated the merge it was comparing. With `work queue vN, published
<UTC>` beside the other comparands, a page older than the newest change is a
delta the firing sees.

**Why a publish is never deferred to the owner's return:** the page is how the
owner catches up while away, so a deferral to their return defers it past the
only time it is read. The rule names the deferral and the prompt that carried it,
because a self-written prompt is what a firing obeys. It loosens nothing: the
5-minute skip and the back-to-back-merge deferral defer to the next publishing
turn, never to the owner. Scenario: `fallback-firing-after-merge-republishes-the-queue`.

**The review round (2026-11-30).** A repository-scoped contradiction pass found
four places still reading the old way, all fixed here: `references/operator-output.md`'s
*Quiet turns* counted any publish as acting, so an empty firing could never be quiet
(the base arm's reader called the incident's firing quiet and skipped the publish
for that reason); *Report*'s publish list still had a firing publish only where
*Needs you* changed; the page's version had no source, since the snapshot is taken
before the publish and the ledger kept none, so it now comes from the turn's own
publish or the ledger's record; and a comparand that every publish changes would
have replaced the armed prompt on every publishing turn, so it is a staleness
comparand only. Two-arm comparison (`scripts/run_evals.py`, base `origin/main`,
Sonnet readers given only the contract and prompt, a blind Sonnet grader): conductor
#21 #63 #98 #100 #137 equal in both arms; #153 base 1/5, change 5/5. Nothing
ungraded. #153's change arm read this file too, which describes its incident, so
its pass is partly a reading of the rationale. Scenarios added after the round:
`an-empty-firing-republishes-and-stays-quiet`, `a-firing-within-five-minutes-of-a-publish-skips-it`.

## Drafts to post (a live conductor, 2026-11-27)

`work-queue.md`, *Drafts to post* and *Publishing*; `SKILL.md`, *Rules*, *7. Ledger*
and *Report*; `drafts.py`, `build.py`, `carry.py`, `prune.py`, `refresh.py`, the
template. **The incident:** a live conductor on 2026-11-27 had nineteen replies the
owner had to post on the comment threads of one Notion ADR page, and two Slack
messages. The page's copy control rendered only for `replies`, which were shaped
for a review thread (repo, PR, thread URL), and `refresh.py` read every reply's PR,
so a reply with no GitHub PR would have stopped the build. So all twenty-one went
on the page as plain items, their text in `why`, where `rich()` turned backticks
into `<code>`: a copy of the rendered text lost the inline-code marks. The owner
asked why they were not copy and navigate, like the review-thread replies.

**Why every draft the owner posts is one kind of entry:** what the owner does is
the same wherever the text goes — copy it, open the site, paste, post, tick — so one
model carries it, and only what the site needs differs by kind (`drafts.py`).
**Why a sibling `drafts` rather than generalising `replies`:** most kinds are not
replies, and a field named for one kind would mislead the next reader. Old pages
keep loading: a published page carries its own script and state, so it renders as
before; `carry.py`, `prune.py`, `refresh.py`, `build.py` and the template all fold a
state's `replies` into review-thread drafts, and a tick under the old `reply:` key is
read as a draft's. **Why the text sits in a `<pre>`, never through `rich()`:** what is
copied must be exactly what was drafted; the page's formatting is for its own
prose. **Why grouped by `label`:** twelve replies to one Notion page are one visit
to that page.

**Why only PR-bound drafts are read from GitHub, and still fail closed:** a Notion,
Linear, Slack or other draft has no PR, so `refresh.py` skips it rather than
stopping. A review-thread reply or a body edit is read with its PR: its PR's state
is what prunes it. **Why an unreadable draft PR no longer stops the build (owner's
ruling on #249, 2026-11-27):** the first version kept that read failing closed, and
the owner's brief had listed a build stopped by a draft's unreadable PR as part of
the problem: one draft cost the owner the whole page. So `refresh.py` reads a PR
that only a draft names on its own, and where that read fails — no `--from-json`
document for its repository, a PR the document lacks, a refused read — it stamps the
draft `prUnread` with the reason, the page shows it on the card, and the rest
builds. Failing closed still holds where it matters: `prune.py` finds no read of
that PR and treats it as unknown, never merged or closed, so the draft is never
pruned; and the PRs "Your PRs" lists, from `prs.json` and the merge notes, still
stop the refresh when unread, since a count there is never written as zero. Run:
`scripts/test_work_queue_prdata.py` builds a page with a review-thread draft in a
repository with no document and a ticked body edit on a PR the document lacks, both
kept with the warning, the merge rows built; a draft whose PR was read carries none.
The warning was rendered through the DOM shim. Scenario:
`an-unreadable-draft-pr-warns-and-the-page-builds`. **Why `prune.py` never prunes
another kind on a PR's state:** it has none to read, so a Notion draft would either
never leave or leave wrongly; it leaves only when the build omits it and `closed`
lists it. `prune.py` now also drops any draft whose id `closed` lists, since the
ledger shows it finished. **Why `prune.py` adds what it prunes to `closed` (a
reader in the eval round on #249):** `carry.py` runs after it and carries back any
draft the live page holds and the build lacks, so a ticked reply pruned on its
merged PR came straight back; this held for `replies` since `carry.py` began
carrying the conductor's half. Listing the pruned ids under `closed` stops that,
and the printed ids are read back into the ledger. `scripts/test_work_queue_prdata.py`
reproduces it: prune, then carry over a live page still holding the draft.

**Why a tick is checked only where the site can be read:** the page is a view, and
a tick a convenience the conductor never acts on (*The work queue*). A review
thread, a PR body and a Linear issue's comments can be read, so the post is
confirmed there; Notion and Slack posts are not checked, per the owner's brief.
**Why such a tick is asked, not acted on (contradiction pass before review):** the
first version closed a Notion or Slack draft on its saved tick. A draft tick is
saved with no comment and so no author, and every other carried mark is never acted
on (*The work queue*; a saved archive tick is asked for the same reason), and
closing a draft moves its text out of the ledger under the size budget. So the next
attended owner pass asks about every such tick in one question, and the owner's
answer, in the ledger with their words, counts the post, unverified at its site.
The same pass named where a body edit and a Linear comment are read (*4. Owner
pass*, step 2), which *Drafts to post* had listed with no step to read them, and
that a held reply's draft shows the comments since its fix (`rules/review-feedback.md`,
*Held replies*). **Why a `github-issue` ledger names off-forge drafts:** a `[PLAN]`
issue would otherwise hold a colleague's Notion thread or a Slack message in full,
which is the reason it already names held replies; the brief kept full text for
tracker-document ledgers. **Why not every draft is one:** text a run posts once the
owner approves it stays an *Approve drafts* item, and a reviewer's drafts stay on
their surface for the owner to submit (`reviewers.md`, which now says so at its own
decision point). **Why a PR body line is a draft:** a created PR's body is edited
only while it is a draft, still the run's own unapproved text, or under a merge
opt-in, and otherwise the
drift is reported with its replacement (protected rule 6); the replacement is now
carried in full, old line beside new, for the owner to make.

**Why cards are collapsed by id (same conductor):** its own build script copied
decisions from the live page and also wrote the cards again, and the page showed
each twice. `carry.py`, which sees the live page, keeps the copy that differs from
the live page's — the build's — and keeps a saved owner answer or tick from the
other, under its existing rule that a saved answer wins over the build's status
but never over an answer the ledger holds; `build.py` collapses any left, first copy
first, and both name them; the template shows one per id for a page published
before. **Why `drafts.py` is loaded by path:** the scripts run under `python3 -I`,
which keeps the working directory off the import path; loading the module from the
script's own directory by an explicit path keeps that guarantee.

**Protected rules.** No protected rule's text changed. The change sits beside rule
1 (a held reply is never posted by a run: still the owner's, and nothing on the
page asks this skill to post or resolve), rule 6 (the body edit is reported, never
made) and rule 7, untouched: whether a draft was posted is not a check's outcome. `rules/operator-output.md`'s *Post
yourself* widened from review threads to every draft the owner posts
(`rules/operator-output-notes.md`).

**Run:** `scripts/test_work_queue_prdata.py`, extended: `build.py` builds a whole
draft of each kind, a Slack one without a link, refuses one lacking any field its
kind needs, an `http` link or an unknown kind, builds an old state carrying only
`replies`, and collapses duplicated cards; `carry.py` carries a page's `replies` as
drafts, a Notion draft's tick and a dropped Slack draft, and collapses a decision
and an item written twice, keeping the build's wording and the owner's answer and
tick; `prune.py` drops a ticked reply and body edit on a merged PR, keeps an unposted
one, a ticked Notion draft naming that PR and a ticked Slack draft, and drops what
`closed` lists; `refresh.py` builds `state.example.json`'s six kinds reading one PR,
stops where a review-thread draft's repository has no document, and builds an old
`replies`-only state. The template, built from `state.example.json` and from a
`replies`-only state carrying a decision twice, was rendered through a DOM shim
under node: every kind showed its text verbatim, backticks intact, under its
destination; a Slack draft offered "Copy and tick", every other "Copy, open and
tick"; a ticked draft folded under *Posted*; the old state rendered its reply as a
draft and the decision once. Scenarios: `every-draft-the-owner-posts-is-on-the-queue-with-its-text`,
`a-tick-is-a-mark-read-at-the-site-where-it-can-be`,
`a-reply-the-owner-posts-is-on-the-queue-in-full` (rewritten: it had a reply no run
may post shown as an *Approve drafts* item linking the ledger, the very shape the
incident found).

**Two-arm round (`scripts/run_evals.py`, base origin/main, conductor scenarios 36,
40, 45, 51, 67, 97, 99, 101, 134, 146, 147, 148):** one Haiku reader per batch of
three per arm, each holding only its arm's contract, and one blind Sonnet grader
seeing the two answers per scenario as A and B. New 53/58, old 46/58. Gained: 40
(comments since the fix shown), 45 (grouped by action; held reply's text off the
list line), 97 (each item's full text), 134 (the owner's step names the draft at
its link), 146 (grouped by page; body edit's old and new lines), 147 (Notion and
Slack never checked; no non-PR draft pruned on a PR). Regressed: 45 (narration in
the *Unchanged* line) and 101 (carry before the republish not mentioned), neither
on text this change touches, so read as reader variance. Both arms failed 146's
copy-and-tick and verbatim assertions, because *Drafts to post* no longer named
the control; it now does. 147 was rewritten after the round, when the
contradiction pass changed a Notion or Slack tick from closing the draft to being
asked about. **A second round on 146 and 147 alone**, same method: new 9/11, old
6/11; gained 146's copy-and-tick and 147's question, pruning and no-post assertions;
regressed 146's body edit showing its old line, which only `drafts.py` stated, so
*Drafts to post* now says it. Both arms still missed grouping by page on 146.
**A third round, on scenarios 150–152** (added after a review-skill pass on #249
named three unpinned behaviours: off-forge drafts across a clear on a
`github-issue` ledger, a draft written twice, a ticked body edit): new 11/12, old
6/12; gained all four of 150, 151's owner-pass question and 152's prune on merge;
regressed 152's "no run edits either body", which the answer did not mention and
the scenario did not ask, read as reader variance. A reader in that round asked
whether `carry.py` brings back a draft `prune.py` dropped; it did (*Why `prune.py`
adds what it prunes to `closed`*, above).

## The work queue page: status-less decisions, derived archive rows, links in bold (issue #261, 2026-12-07)

**Why `build.py` refuses a decision with no valid `status` (section: *Building it*).** A conductor added nine decisions with no `status`; `build.py` and `refresh.py` accepted them, the template counts only the five statuses it knows, and the page read "0 decisions open · Nothing waiting on you" for about six hours while `refresh.py` printed the decisions as added. The page looked right and was wrong. So the token-level half is a refusal naming each decision's id, on the same footing as the unruled option and the outcome-less read card, and `refresh.py` prints `decisions open: N`, the count it rendered, so a zero beside a ledger holding open decisions is visible in the build output. **Why `sessions.py`, and a ledger file, rather than a check on the hand-written rows (section: *Sessions to archive*):** nothing built `state.sessions`; the session wrote it at each build, `build.py` did not check it, `carry.py` restored a missing decision or draft but never a session row, and a state written without the key published an empty section with no error. A check of the hand-written rows would only say a row is missing once someone already knew which; so the rows are derived from the ledger's records (written as `ledger-sessions.json`, each run's retire conditions read this turn — review round 1 below says what fills each field; required by `refresh.py` so that leaving it out is an error, `[]` where the ledger has none). `build.py --sessions` refuses a state still lacking a row the ledger implies, and `carry.py --sessions` brings back a row the build dropped unless its id is under `closed` or the ledger no longer lists it, so an archived session's row is not resurrected from the live page. **Why the finished test now includes the retire conditions:** the page's list said "finished with no PR, report, held reply or open item pending", while *Retire a finished run* in `SKILL.md` also requires the handover in the ledger, every issue accounted for, branch heads on the remote, no live worker, no uncommitted work and no outstanding recovery ref. A row passing the first and failing the second invited a tick that failed on the archive. A record carries its unmet conditions in `unmet`, and a record with any is not listed; the conditions a local conductor cannot read (a cloud run's) stay in the row's `why`, as before. **Why links in bold are fixed by recursing in `rich()`:** it split on bold, code and links in one pass and rendered a bold span as plain text, so `**at [its comment](https://…)**` showed the brackets and the URL; the bold span now renders its inner text through `rich()` again.

**Run to establish it** (`scripts/test_work_queue_prdata.py`, 76 `ok` lines at the first push, 77 after review round 1 below, all passing): `build.py` refuses a decision with a missing or unknown `status` naming its id and builds each of the five; `build.py --sessions` refuses a state with no `sessions` key listing the three archivable ids (a finished run, an adopted one, a drafted reviewer) and none of the running, unmet, archived, peer's, own or live-reviewer ones, and builds once the rows are present or the id is under `closed`; `sessions.py` adds only the missing rows and keeps a held row's tick; `carry.py --sessions` brings back a dropped row with its tick, never an archived one or one under `closed`; `refresh.py` prints `decisions open: N` and adds a ledger row the state lacked; the template's `rich()`, extracted and run under `node` with a stub element builder, renders `**[t](u)**` and `**at [its comment](u) now**` as a bold span holding a link, with no `**` or `](` left as text. Scenario: `the-archive-list-is-derived-from-the-ledger-by-the-retire-conditions`.

**Review round 1 on #261: what fills `ledger-sessions.json` (section: *Sessions to archive*).** The first version said the file was written "from the ledger", but walking each field `sessions.py` reads against what supplies it at the build step showed the ledger supplies few of them. `id` and `title` are in the live-sessions table and the reviewers list (*7. Ledger*), and `as` is what the ledger records of each: a run dispatched or adopted (*Session titles*), or a reviewer. `state` is there, but as the run's last report gave it (`merged`, `closed`, `failed`), while the script listed only the literal `finished`, which is *4. Owner pass*, step 1's predicate over those states: a table copied as written published an empty section with no error, the #261 symptom again. `unmet` is in no ledger list at all. It is this turn's read of *Retire a finished run*'s conditions — the forge's, and the ledger's for the handover — and an absent key counted as met, so the gap failed open. A reviewer's `RUNNING`, which *Sessions to archive* and `reviewers.md` both exclude, had no supplier at all: a `drafted` reviewer still running was listed. `why` had none either, though a local conductor's cloud run's row must name the conditions it cannot read. `archived`, `peer` and `self` describe sessions neither list holds. The fix takes the whole column in one pass. The section says each field's supplier: the record per live-sessions row and reviewer, its `id`, `title`, `as` and `state` as recorded, its `unmet` from this turn's read, and a cloud run's `why`. `sessions.py` lists a run at the table's own `merged`, `closed` or `failed`, and also `finished`, so a translated record still works. It refuses a record in a listed state, run or reviewer, with no `unmet` list (absent or `null`), naming its id, so an unread condition is never taken as met; a reviewer's are `reviewers.md`'s, its not `RUNNING` among them. `unmet` is required only on a record that would otherwise be listed: a running run's conditions are not read that turn. It also refuses a record whose `as` is not `dispatched`, `adopted` or `reviewer`, naming it, since one it did not know was dropped without a word. An unknown `state` is still not listed rather than refused: a run that has not reported yet has no state from the vocabulary, and refusing it would stop every build while it runs. The section's two finished tests, "no PR, report, held reply or open item pending" and "no unmet condition of *Retire a finished run*", are collapsed to one: *finished* per step 1, whose "nothing of it left open" carries the first, meeting every condition of *Retire a finished run*. The words that saved went on the supplier sentence, and the `as`, reviewer `unmet` and `why` suppliers took 12 more, so the budget is 3527, 83 over the base. The section no longer mentions `carry.py`'s session restore: under `refresh.py`, `sessions.py` has already added every row the ledger implies before `carry.py` runs, so the restore fires only on a hand-run build. A row kept after a tick with `done: false` and its `why` is the session's own write to the state; `sessions.py` only adds rows, so it stays. `sessions.py`'s docstring points to that section for the retire conditions rather than listing them, because its list had already left out the wrap-up and the every-issue-accounted-for conditions (the round's local finding). Scenario: `a-ledger-in-the-tables-own-vocabulary-lists-by-this-turns-read`. The reviewer-`RUNNING`, `as` and `why` gaps were found by the repository-wide contradiction pass this round ran before pushing, not by the review.

**Run for round 1** (`python3 -I scripts/test_work_queue_prdata.py`, 77 `ok`): `derive` lists a run record at each of `merged`, `closed`, `failed` and `finished` with `unmet: []`; `build.py --sessions` and `sessions.py` both refuse a ledger whose `merged` run has no `unmet` key, and one whose `failed` adopted run has `unmet: null`, naming that id and none of the running run, the drafted reviewer or the archived session beside it; `build.py --sessions` refuses a drafted reviewer with no `unmet`, a record with no `as`, and one with `as: Dispatched`, each naming the id; `derive` leaves off a drafted reviewer whose `unmet` is `["RUNNING"]`; the same suite against this branch's previous `sessions.py` stops at its first `merged` record, listing nothing, which is the review's demonstration; the earlier fixtures now use the table's states (`merged`, `closed`, `working`) and still list the same three ids.

**Two-arm round for round 1** (`scripts/run_evals.py prepare --ids 156,157 --batch 5 --lazy-side-files`, base `origin/main`, one Haiku reader per arm, graded by the fixer, not blind): change 8/8, base 1/8, every disagreement a gain. On 157 the base arm wrote `merged` with `unmet: []` for G unprompted, but listed H as a `done: false` row and said the contract does not say what a missing `unmet` does; on 156 it listed run B. The readers ran before the contradiction pass added the reviewer's `unmet`, the `as` vocabulary and the cloud run's `why`; those edits add to the section without changing what 156 or 157 decide, and were not re-run.

## Spike: carrying the work queue without the state line passing through the model (#271, 2026-12-07)

Keyed to `work-queue.md`, *Publishing*, the merge-before-publish rule. No rule changed; this records what was tried and what ran. The question: can `carry.py` run without the page's state line (one line, often tens of KB) being read by the model?

**Option a, fetch the live page to a file, run `carry.py` on the file.**

- *Ran, cloud session with the artifact tools.* Built a scratch page from `template.html` and `state.example.json`, padded to a 40 KB state line (90 KB page), and published it as a new private artifact made for this test. Then `Artifact` `action: "read"` with `url`, `path: "index.html"` and an `out_dir`. Result: the file was written (91077 bytes, sha256 returned) and only that one-line receipt came back; no page content reached the model. `python3 -I carry.py --live <that file> --state <state.json>` exited 0 and left a valid state. So the fetch half and the carry half both work with no model read of the page.
- *Documented, not run:* the receipt says a copy fetched with `path` "does not count as having viewed" the version for a republish, and the tool's description says a publish to an artifact the conversation has neither read nor published is refused, the refusal handing the live version to the model, which is the cost this spike wants to avoid. So the route as described is blocked at the republish after a path-only fetch. Not run: what the refusal returns after a path-only fetch, and whether a conductor that did not publish the page in the same conversation (the usual case after a restart or a firing) meets it. The test artifact was published by this session, so the guard never applied. Both are unrun, not inferred.
- *Not tried:* `WebFetch` (its description says artifact links are read with the Artifact tool, and it summarises through a model, so it cannot hand back bytes); `curl` on the artifact link (private page, no credential here).
- *Desktop app route:* not run, as this session cannot run it. Nothing here says whether the desktop app's artifact tool has `path` or `out_dir`, or a counterpart guard.
- Plain `read` with `url` (no `path`) returns the raw HTML of an owner's own page to the model; it was not run here, since returning 90 KB is what the spike avoids.

**Option b, owner actions saved only as comments (or other durable rows), so a republish cannot lose them.**

- *Comments:* `ArtifactComments` `read` returns thread text to the model, with no file output. Whether a page's own code can post a comment is not established: the tool descriptions say viewers leave comments and say nothing on what a page may do, and option b depends on it. If comments were used, the carry would still read them through the model, though they would be small and per action, not one tens-of-KB line. Not run against a page.
- *Database:* `ArtifactData` `get`/`list`/`query` take `out_dir`, which saves each document as JSON in a file and returns only a list of the files. That is the same shape as option a's fetch, for owner ticks and answers kept as rows (the `db` capability). It was not run: the scratch page declares no capability, and moving the page's saves to rows changes `template.html` and `carry.py`, which is the follow-up's work. Expected from the documentation, and unrun: that a page keeping owner state in rows needs no carry for it, since a republish does not touch rows.

**Conclusion.** What ran: the fetch to a file with only a receipt returned, and `carry.py` on that file, with no model read of the page. What the documentation says and nothing here ran: that a republish after a path-only fetch is refused (so option a is not shown workable end to end), that a conductor which did not publish the page hits that refusal, that a page can save owner marks as rows, that a republish leaves rows untouched, and that `out_dir` reads of rows keep them off the model. If those hold, rows for the owner's marks would take that half of the carry out of the publish path, and a file-only carry could serve the conductor's own drafts and decisions, which live in the page. That combination is a hypothesis for the follow-up to test.

**Proposed follow-up** (not filed here): title "Carry the work queue's state without reading the state line". Body: fetch the live page with the Artifact tool's `read` using `path` and `out_dir`, run `carry.py` on the file, and publish; first establish in a throwaway artifact, from a session that did not publish it, whether the publish is refused after a path-only fetch and what the refusal returns. Then decide whether the owner's marks move to `db` rows read with `out_dir`, which changes `template.html`, `carry.py` and `build.py`. Needs a desktop-app check for both tools.

## One card for an answer the owner also posts (#263, 2026-12-22)

One question became two cards, the decision and its draft, and answering one never closed the other. The inbox already had the one card; the work queue now has it too, through `site` and `post`. **Fewer holds need it than when it was asked for**: a run now takes most releases from its conductor's message, so what is left is what `rules/conductor-exchange.md`, *A conductor's word*, keeps for the owner's own reply. That is also why there is one button, for the site the item has, and not a second for the run's session. The text stays on a card that is answered
and not yet read, since sending the pick posts nothing at the site (review of #324, round 1).

**The draft conventions** are the owner's rulings: markdown links (30 November), single asterisks for bold in Slack (1 December), and a link to the exact comment (4 December). **A PR body change is a decision where the conductor may apply it** (#264), so the `pr-body` draft is left for a body it may not touch.

**Why *Answers*, step 4, names a run's `DECISION`, and step 6 the live marks (#337):** `SKILL.md` has both halves of the first, but a reader of step 4 gave `done` as the usual state for an answered `DECISION` the merge gate still reads. Step 6 is where the turn publishes, and *Publishing*, which has the marks carried first, is a section away. Neither rule changed.

## Merge rows on a one-person repository (#343, 2026-12-23)

`work-queue.md`, *Building it*; `mergeq.py`, `prsteps.py`, `refresh.py`; `conductor`, *The status snapshot*.

**Why `owner_merges`:** the forge lets nobody approve their own PR, so on a one-person repository no PR is ever approved by a person and no row was ever listed. One conductor noted eleven PRs and none appeared, and the script said nothing. The flag waives the approval and leaves every other condition, since those are what the owner wants told before merging. Only a literal `true` counts.

**Why once per repository, from the owner's words (owner's ruling, on #343):** asked per PR, the owner would answer the same question for every dependency bump. It is a statement of who merges, kept in the ledger, so a build never infers it from a repository having one contributor. It is no merge authority: protected rule 8's gate never reads it.

**Owner's ruling, 2026-12-18:** any person's approval is enough for a row, team member or not. *Team approves* on a PR item stays stricter, and a row does not wait for it.

**Why a draft, a conflict and an unread mergeable state block:** `prdata.py` read all three and `mergeq.py` looked at none, so an approved draft and an approved PR with a conflict both read Ready. Unread blocks because the forge computes the state lazily: a first `unknown` says nothing either way. A clean PR would then sit unready until some later build, so the script names each such row and the session builds once more, every output of the turn taking the later run's facts (second and third reviews of the branch). The live page is read again first because `--out` may have overwritten the copy the first run compared with, and the re-run would then report no change.

**Why a withheld PR is named, and still holds the order:** dropped in silence, it was then called "Not in the merge notes" by `prsteps.py`, which was false. A PR noted `after` a dropped one also read Ready, because only listed rows were checked. That third fault was found while reproducing the first two. The review of the branch then found the same fault for a predecessor outside the notes, so `refresh.py` reads every PR an `after` names, and one still open, or unread, blocks its row; it never stops the page, which would lose every other row over one mistyped number. A row's draft blocker carries the "mark ready" step because a PR with a row has no item to show it.

**Why the entry carries `owner_merges` too (#379):** the flag sat only on a note, and `prsteps.py` read it only off a PR `mergeq.py` had withheld. So a run's new PR on such a repository, not noted yet, still asked the owner to request a review. `prs.json` now carries the same setting, written from the same ledger record. It is not inferred from a sibling's note: a note without the flag is still withheld as unapproved, and guessing would make one output contradict the other.

**Why unmet branch protection blocks (#379):** GitHub answers `blocked` when protection stops the merge, and `behind` when the branch must first be up to date; both read Ready. `unstable` and `has_hooks` let it merge, so neither blocks. GitHub gives no reason with `blocked`, so the row can't either. **On an `owner_merges` repository whose protection requires an approval, every PR reads `blocked`, and so none is Ready**: merging there means overriding the protection, which the page never calls ready.

**Run to establish both (2026-12-24):** over fake PRs, the previous scripts gave an unnoted PR of a flagged repository the next step "Request review", and marked an approved PR `ready: true` at `blocked` and at `behind`. `merge_rows` holds each.

**Run to establish it:** over five fake PRs, the previous scripts listed the draft, the conflicting PR and the one after an unapproved PR as `ready: true`, printed nothing for the unapproved one, and gave it the last step "Not in the merge notes". The same input now gives three named blockers and one withheld line. `scripts/test_work_queue_prdata.py`, `merge_rows`, holds each case. Scenarios: #170 to #172, one Haiku reader per arm: the previous text failed three assertions of #170 and three of #171 and passed #172 in full, and the new text passed all three. So the draft and conflict fault was in the script, which nothing but its test pins.

## A context clear, as one standing item (#394, 2026-12-25)

`SKILL.md`, *What is put*; `work-queue.md`, *After a clear*; `inbox.md`, *Raising a card*.

**Why it is a kind of its own, stated once for every channel (owner's ruling):** the page already had a refresh card, and the inbox had nothing, so an owner answering there never saw a proposal. The ruling asked for it through this skill rather than for the work queue alone. The caller keeps the conditions, since they are about its runs.

**Why a mark is not the clear:** only `/clear` typed in the session clears it, and a card ticked done from a phone would otherwise be recorded as a clear while the context stayed as it was. Such a mark declines the item, so it is not put straight back: the caller raises it again only once the context has grown. **Why the inbox key carries the item's recorded time:** the session keeps its id through a clear, so a key without the time would bring back the last clear's card. Untested against a live server, as all of `inbox.md` is.

## A second tool set (#357, 2026-12-23)

`work-queue.md`, *Which page*, *Publishing* and *Answers*; protected rule 2.

**Why:** a session holding only the `mcp__claude-artifacts__*` tools has no watch listing, and its comment threads carry no login. By the old text its page stayed read-only for good and every answer from it was discarded, though the tools could do all of it. The acts are one table so that each rule below it is stated once, for both sets.

**Why `watch`'s answer is enough here:** on the first set `watch` returns no verdict, so the listing is read. On this one the call itself answers `armed` or `not_armed`. A publish result's `wake` still does not count: it reports what that publish did, not what holds at this build.

**Why `author_access: owner` stands in for the login (owner's decision, on #357):** the platform reports it, not the text, and on a page whose `read` is `owner` nobody else can open the page to comment. `to_claude_at` keeps out a reply Claude posted under the owner's name, which was never sent to Claude, and `author_role: assistant` rules one out by name, since its author id and name are the owner's. `by_user` is not required: it marks a comment the person typed, and an answer the page sends does not carry it, so requiring it would refuse every answer. The display name is chosen by the person, so it is content, which rule 2 never reads as identity.

**Why one set per build, the first held whole:** each set names versions and watches its own way, and a session with `Artifact` but no `ArtifactComments` can publish and never check its watch. Such a session, with no other set whole, still builds the read-only page, as it did before the table (pre-PR review, round 1: the first wording gave it no set to publish with). It has to be able to read the live page too, or its publish would drop the owner's saved answers, so without that it takes the first row (round 2). One that can do both but not declare leaves the old capabilities on a read-only page; the template takes no answer there whatever the page declares.

**Ran, 2026-12-23, a cloud session with these tools, on a throwaway private page of made-up content that another session had created:**

- `read_file` with `paths: ["index.html"]` saved the 47,937-byte page to a file, byte-identical to the build; only a summary came back, with the `version` the next call needs. `carry.py --live` on that file brought back a draft the new build lacked, and named it.
- `watch` answered `{"state":"armed"}`, on a page that declared no capabilities yet. For a page that does not exist it answered `not_armed`, reason `refused`. In the session that created the page, `unwatch` answered `not_armed`, reason `off`.
- `declare_capabilities` with both capabilities made a new version. `publish_files` naming the version before it was refused (409), saying no file differed and giving the live version; naming the declaration's version, it went through.
- Downgrade: the read-only page published, then `{}` declared, cleared both capabilities. The order follows the tool's own guidance: declare first for a page gaining a capability, publish first for one losing it.
- `publish_files` with a stale `base_version` after the page itself had changed was refused (409), marking `index.html` as one it would overwrite. Unlike the first set's refusal it hands over no page, only the live version, so *Publishing* says to read again.
- `publish_files` refused a file outside the folders the session may read; the scratchpad works.
- `watch` and `read_file` accept the page's link as well as its slug, and return the slug, so the URL the ledger records is enough for a restarted session.
- **An answer sent from the page (2026-12-25)**, by the owner with the page's button: it woke the session as a webhook naming the page and the thread, with no text, not as a turn headed `[Artifact comment sent to Claude]`. *Answers* knew only that turn, so it now takes either; who sent the comment is read from the thread in both. The owner's comment, this session's reply and the thread carried the same fields as the conductor's reading below. `reply_comment` went through without `asked_in`. The page had then saved the pick itself, as a new version, both capabilities still declared; `carry.py` brought the pick back with its time and thread.
- **Publishing over a page that saved itself:** `publish_files`, naming that live version, was refused (409): it would undo lines saved "from the page". Those lines were the state, which any build that moves the card on changes, and the wrapper and heading the page's own save writes, which every build changes. Reading the page again and sending the same call was refused the same way. With `!` after the version it went through. With `!` after a version no longer live it was refused, so the mark skips only that one check and a save made since the read is still safe. The tool said a change after a wake may wait for the user; the call returned without a refusal, and nothing in its answer said it had waited.

**Read, 2026-12-23, by a live conductor on its own work queue, not on the throwaway page:** `read_comments` on a thread whose answer the owner had sent with the page's button.

- The owner's comment: `author_access: owner`, `source: page`, `to_claude_at` equal to `created_at`, an `author_id` and an `author_name`; no `by_user`, no `author_role`.
- The conductor's reply below it: `author_role: assistant`, the same `author_id` and `author_name`; no `author_access`, no `to_claude_at`.
- The thread: `sent_by_user: false`, though the page had sent it and it woke the session.

**Why this set never resolves an answer's thread:** `resolve_comment` takes a thread with `sent_by_user: false` only with `asked_in`, the caller's word that the person asked in chat, and its description says a message sent from the page is never that. So the reply goes in and the thread stays open, with no call made. Whether the server would refuse one is unobserved.

**Why the ledger says interactive only once the live page is (pre-PR review, rounds 1 to 3):** on this set the check itself arms the watch, so a restart that only checked and recorded wrote `interactive since` over a page still published read-only, and nothing republished it. So a check that changes the row makes that turn publish, the 5-minute skip included. The two directions differ: `interactive` waits for the page, while a lost watch is recorded at once, because a turn that can publish nothing (no route to GitHub, an unread PR) would otherwise leave the ledger saying answers reach the session. The restart line makes the check and leaves the publish to its sweep: a build needs that turn's snapshot, and a turn gets one publish. That build reads and carries the page like any other, so the restart's own rule about reading the page is for what a build does not read.

**Why a refused or armed call is not the end of it (same rounds):** a page can go read-only with its watch armed, where an option lacks a ruling, so `{}` follows any read-only publish over an interactive page and not a downgrade alone. `declare_capabilities` comes before the publish, so it is the call a stale version is refused on: retried on the live version without carrying again, the publish after it would succeed and drop the owner's saved answer. The retry repeats the row's calls from the first, whichever was refused: publishing straight after a refused declaration puts up an interactive page with no capabilities, and so does repeating only a refused publish where another session declared `{}` in between; a refused `{}` repeated alone clears a page another session has since made interactive. It first said to repeat from the refused call, which covered the first of these alone (review of the PR, 2026-12-25).

**Why the `!` (the owner's test answer, 2026-12-25):** without it, the rule for a refused publish, carry and repeat, never ends on this set: every answer makes the page save itself, so every publish that takes one in is refused, and refused again. The refusal protects the owner's saved marks, and the `!` turns that protection off, so each saved answer and tick is checked against the build first: `carry.py` brings them across, and the check is what shows it did.

**Reasons cut from the contract to pay for this (2026-12-25), each condition kept:** the owner's saved answers live on the page alone, which is why a build starts from it; no publish is a delta, which is why the check-in's version is a staleness comparand only; a sent comment arrives within seconds; ending the conductor's own watch leaves answers reaching nobody, which is why a helper never ends it and a separate session ends its own; and the REST route is for a session whose instructions bar `gh`, with no MCP server or GraphQL.

**The fresh read (2026-12-25), one reader, on `CLAUDE.md`'s *How a rule change is checked*.** It listed 59 differences and 20 contradictions. Two lost clauses of protected rules were restored: only a writer of the page can send a comment, and the page offers no thread resolution. So was the ban on a value that exists only in the conversation. Corrected with them:

- a session that can publish a page but not read it had two rows; it now has the first, since every publish after the first starts from the live page, and `SKILL.md`'s table asks for both;
- `base_version` was "the version that read returned", which a declaration has already replaced on the interactive path; it is the live version;
- the check before the `!` would have failed after a correct carry where the ledger overrides a saved pick or closes its card, so those are excepted;
- a page whose `read` is not `owner` had no route for its answer; it takes the one an unreadable author does, and the question again names both the answer and its pick;
- `conductor` says the owner's account is never read from a comment, which a reader could hold against an answer with no login, so it points here;
- the banner names a fix for three states, not for every one, so the contract says only that it says where it cannot send.

**Left as they were**, each already so in the old text: a separate session's first publish is upgraded on its own watch and then ends it; the template's `no_session` line and its clear card speak of the page's watch in terms no contract states; a conductor on another channel is told to end a stray watch without the method. The template's other lost lines (its anchor, its size limit, each state's fix) are code, as said above.

**The re-read (2026-12-25), one reader,** over those corrections and the rebase onto #396 together, so that neither was read twice. Two things the corrections had broken were put back, and by the same check these fixes are not read again:

- `conductor` said an answer from the page "needs no login", which is true of the MCP tools alone; it now says it may need none, and *Answers* says when;
- `closed` had lost what may go in it, a draft posted or a decision acted on, which only `carry.py`'s header still said.

Left as they are: that no owner opens the page by sharing it is covered by the page never being shared; `base_version` is the live version though `carry.py` ran on the one read, since a save in between is refused and carried again; a changed row publishes by this file's own pace, which no caller's list of showings names; `carry.py` brings back answers, drafts and session ticks and not an item's, so the check before the `!` is what covers that one.

**Eval rounds, 2026-12-23, both arms, Haiku.** The first ran the six rechecked scenarios with the four new ones. The old text kept #173's page read-only and discarded #175's answer. The new text reached the expected verdict on all ten, but lost one assertion the old text held on #111 and #176: the owner question named the comment and not its pick, since "naming it" could mean either. It now says "naming its pick", and a rerun of the new arm named it. The last ran #104, #116, #150, #173, #174 and #177 on the text after review: the new arm held every assertion, and the old one lost #173, the order in #174 and the publish in #177. The rerun's reader could see this file's account of the first round; for the last, that paragraph was taken out of its copy.

**Eval round, 2026-12-25, both arms, Haiku,** on the text after the fresh read and the PR review: #59, #101, #104, #111, #116, #121, #135, #173 to #176, #178 and #179, one reader per batch, graded blind. The new text held 56 of 58 assertions, the old 41. The old one kept #173's page read-only, discarded the owner's answer in #175, sent #178's refused call again with no `!`, and in #179 refused to declare again. The new text's two misses:

- #178 repeated the declaration and put the `!` on the version that made, where the scenario wanted `V5!`. The contract says to repeat the row's calls from the first, so the scenario was behind it and now takes either; it has not been run since.
- #101 told the run of the ruling without saying what the message holds, which the old text's reader did say. The step it reads, *Relayed rulings*, is the same in both texts. It was read once, not twice, so whether that is the reader or the text is not settled.

**What was cut to make room, with no rule lost:** how the template saves and sends (its anchor, when it reads `canSendToClaude()`, the 4 KiB comment, the banner's text for each state) is code a build never alters and is described above, *How an answer leaves the page*; that the page's script regenerates the document from its state and never serialises the DOM, likewise; and a few reasons and repetitions. The budget did not move.

**This settles part of the spike of #271:** on this set, a page can be read to a file, carried and published by a session that did not create it, with no page text reaching the model.

Scenarios: `an-armed-watch-with-no-listing-goes-interactive`, `a-not-armed-watch-stays-read-only`, `an-answer-with-owner-access-counts`, `a-matching-display-name-is-not-the-owner`, `the-ledger-says-interactive-only-once-the-page-is`, `a-page-that-saved-itself-is-published-over-once-carried`, `a-refused-publish-repeats-the-declaration-too`.

## A card that takes several answers (#358, 2026-12-25)

**Why (owner's words, 2026-12-23): "decision cards in work queues like this should allow multi select answers like ask user question tool does".** With one option a card, "which of these should go?" became several cards, or options that bundled the combinations.

**Why a second field, `choices`, and not a list in `choice`:** every page in use holds `choice` as one id, and the page, `carry.py` and the ledger read it so. A separate field leaves each of those as it was, and an answer in the wrong form for its card is visible as one.

**Why one bad id voids the card's whole answer:** the valid half alone may not be what the owner meant. "Remove XML and CSV", with no CSV on the card, says they were looking at something else. Asking once more costs a click; half a ruling acted on may not be undone. A single-choice card answered with two ids fails for the same reason: nothing says which one was meant.

**Why the ids share one pair of parentheses at the line's end:** a label can hold parentheses of its own, so an id after each label could be misread. Labels are what shortens when the comment nears its limit, to nothing at the last level; the ids never do.

**Why `build.py` does not check a single choice against its options, though #358 lists an unknown option among the refusals:** it never did, and an answer already saved on a page in use, or one the owner gave in their own words, can name none. Refusing it would stop the page's next build. A list is new, so it is checked from the start.

**Why a changed question is a new card:** `carry.py` brings a saved answer across by the card's id, so a card rebuilt in the other form, or without an option already chosen, would carry an answer to a question nobody asked. `build.py` refuses it. Under a new id both stand: the old card with its answer, the new one open. Where the owner answers from a view opened before a rebuild changed the options, the build refuses that saved answer too, and the same new id settles it. The rule briefly counted from the publish instead; the re-check found that left the replaced card with no way to be closed, so it was put back.

**Why option ids are checked before anyone answers (pre-PR review, round 1):** an open card with two options sharing an id, or a number for one, built, and the owner's answer to it then stopped every later build.

**Why the page drops an unsent pick that no longer fits, and says so:** it sits in the browser between rebuilds, which may change the options or whether the card takes several (round 3 found the second went without a word). Dropping only the unknown one would change what the owner chose, so all of the card's go, and the note stays.

**Why an item a run holds never takes several (the fresh read and pre-PR review, round 1):** `backlog-orchestrator` releases a hold on a reply choosing one of the options its item put, and `conductor` records an answer to one the same way. Two chosen options with a text each would be two posts, and the first could release the run before the second was there. The page still shows each chosen option's text on a card with a `site`, as #358 asked, for a site no run waits on. Letting a hold take several would mean changing what the runs read, which is the owner's to ask for.

**Why the rule is in `SKILL.md`, and the page only says how (same round):** it was first written in `work-queue.md` alone, so a chat or inbox session, told never to read that file, met "where the item takes several" with nothing saying when. An option that stands alone was tested only in a page comment, though the same card is asked in chat, where the question tool does not know the rule.

**Why not the inbox:** whether an inbox server's card can take several answers has not been observed, so an inbox card is raised as it was before. Sending such an item to chat instead was tried and dropped at the re-check: with nobody present it reached the owner on no surface.

**Why a several-answer card with a `site` drops "the run acts only on your reply" (review, round 2):** no run waits on one. It still offers every chosen text after one is posted; its `outcome` says which.

**Left as it was:** `carry.py` takes the live page's answer over the build's where the live card is further along, `done` over `yours`, though its header says a ledger answer is never replaced. It did so before this change. *(Settled by #359, below: the ledger's answer and state stand.)*

**Ran, 2026-12-25, Chromium, on made-up data, with the platform's `claude.use` calls stubbed:** a page built from the previous template, one single-choice card answered and saved from it and another picked but unsent, then rebuilt through `carry.py` with this one. The saved answer and the unsent pick both survived. On the new card: two ticks, the exclusive one (which cleared them), another option (which cleared it), none (no answer to send), a tick by keyboard, a reload, then two ticks sent. The comment read `(m1): Alpha; Beta (a, b)`, and a rebuild over the page it saved kept both. A single-choice line and saved answer kept their form. Run again on round 3's text, with a card rebuilt from several answers to one and back under an unsent pick: each time the pick went and the card said so.

**Why *Answers*, step 1, asks again only for a card still open (round 3):** a comment delivered twice names a card already ruled, which fails the same test, and asking again would reopen it. Step 5 replies to that one. It says "unless already ruled", not "where still open", because the page marks a card `answered` as it sends, before anyone has ruled on it (the re-read of round 3's push).

**Eval rounds, 2026-12-25, both arms, Haiku, graded blind,** one reader per arm each time. The first ran #101, #163, #175 and #210 to #213: the new text held 27 of 28 assertions, the old 22. The old one took #210's two ids as two answers, recorded the valid half of #211, did not ask #213 as a multi-select, asked #175 for a field an answer from a page doesn't carry, and on #101 neither told the run nor resolved the thread. The new one's miss, #101's text to post on the card, was one the old arm held, so #101 was read again on both: this time the new arm held it and the old one did not, and neither gave the run's message in full, so it is the reader and not the text. The second round also ran #211 to #214 on the new text, which held all 13 assertions, and #214 on the old, which held all three, so #214 guards the rule and does not tell the two texts apart. Round 3's edits came after both rounds: #210's prompt now has the ruling recorded before its run is told, and its assertion on that order is gone, since the prompt had already told the run.

Scenarios: `two-ids-on-a-multi-answer-card-record-two-rulings`, `one-unknown-id-among-two-is-asked-again`, `two-ids-on-a-single-choice-card-are-not-recorded`, `none-of-these-with-another-in-chat-is-asked-again`, `two-picks-with-a-site-are-the-owners-to-post`.

## One snapshot file and one command (#359, 2026-12-26)

`work-queue.md`, *Which page*, *Building it*, *Drafts to post*, *Publishing* and *Sessions to archive*; `refresh.py`, `snapshot.py`, `checks.py`, `prdata.py`, `carry.py`, `sessions.py`.

**Why:** a build took four hand-written files and about eight flags, and without a signed-in `gh` a document of GitHub reads per repository. Bad input was refused one fault at a time, so a helper went round again for each. One page went ten hours stale while that went on. The steps stay as they were, since their rules are tested and merging them buys the caller nothing; what changed is what the caller writes.

**On a conductor's first build after this update,** nothing on the live page needs converting. Write `snapshot.json` from the ledger and this turn's sweep, as on every later build, and pass the live page with `--live`: its saved answers, ticks, and the drafts and decisions the ledger lacks come across, as before. Leave any `state.json`, `prs.json`, notes, sessions or reads file from an earlier turn where it is: none is read. What went in them now goes here:

- the PR list, the merge notes, the sessions and the reads: `prs`, `mergeNotes`, `sessions` and `reads`;
- `owner_merges` on each note and PR: the repository once, in the top-level `owner_merges`. Written on a PR it is refused, by name;
- the owner, team, pending-blocker and reads flags: `owner`, `teams`, `pendingBlockers` and `reads`. A layer that names the flags says the keys instead;
- the page's title, session, row, next check-in and clear item: `page`. `updated` is no longer written, being `readAt`;
- a hand-written session row whose tick was read: its `done`, `why` or `outcome`, on the session's own record.

Entries above this one name the earlier files and flags, as the record of their day.

**Why every key is written, and an unknown one refused:** a field left out was the usual cause of a wrong step on the page, and it said nothing. An empty list says the ledger has none; a missing key says nobody looked. Only `reads` may be absent, since its absence is what says the session reads through `gh`.

**Why the reads are cut, and a missing field stops the build:** `pr_row` uses about fifteen of the fields a PR's reads return, and a model copying the rest is most of the work. A copy makes a new fault, though: a completed check with its conclusion left out counted as passing, and a review state in lower case as no review. So `gaps` names each field a row needs, `--needs` prints the same list before anything is fetched, and what a route has no way to read stays unread as it was. A thread's last comment is asked for only where the owner wrote it, since only there does its text decide anything.

**Why `readAt` is checked, and not only the PR stamps:** `build.py` refused an old PR list, and a page listing no PR had nothing to refuse. The reads' own stamps are made as the script runs, so for a document they never showed when GitHub was read.

**Why `prune.py` keeps its place before `carry.py`:** a later order was written, tried and dropped. Run after it, `prune.py` acted on ticks only the live page held, and each of two review rounds and the re-read found another way it lost a held reply's text, which a `github-issue` ledger may only name: a draft just carried back, one the snapshot held, one never posted. A guard and then printing the draft whole each left the next. So the tick that drops a draft is the snapshot's own, and one only the page holds is carried as any mark is, until its site or the owner says it was posted and the ledger closes it. The build names each one it drops, and says a tick is no proof of a post.

**Why the ledger's answer and state both stand in `carry.py`:** its header said a ledger answer is never replaced, and the code replaced it where the live card was further along. *Publishing* gives a saved answer no such power, *Answers*, step 4, gives each card its state in the ledger, and `SKILL.md` lets the record win where the two disagree. So a card moved from `done` back to `yours` stays the owner's. The live page's state still wins over a build that has no answer. An exception for a build that has the answer and left the card `answered` was written, faulted twice in review for what it left unsaid, and dropped: such a card is the snapshot's to put right (*Answers*, step 4). A card the ledger reopened, its answer kept, stays open. A saved pick the ledger's answer stands over is printed, since the next publish removes it and an unsent pick is still the next owner pass's to ask about. The other reading, that `done` is final, would leave no way to reopen a card marked done too soon.

**What the blind read and the first review round of this change found (2026-12-26),** beside clauses it had lost and now holds again:

- a check run ending `startup_failure`, or in a word GitHub never writes, was green. The failing words are now named, and any word outside GitHub's is refused, as is a mergeable state;
- two deleted accounts shared one name, so one's approval cleared the other's change request, whether the route gives no user or the login `ghost`. Theirs now approves nothing, and a change request of one stands;
- a draft whose `repo` or `pr` was malformed was never read and said nothing;
- a misspelt card key passed, so a card that takes several became one that takes one. Card keys are now checked as the rest are, on the snapshot alone: a live page's cards are carried as they are;
- `done: null` cleared the owner's tick, and a ticked session whose run was no longer finished lost its row with the reason on it;
- `owner_merges` matches a repository in any letter case, as GitHub does;
- through `gh` too, a completed run counts as passing only on `success`, `neutral` or `skipped`, and a deleted account's review completes no step;
- shapes the check let through stopped a step with a traceback, or failed after the page was written: a blocker that is no text, a null head, a team's members pasted whole. Every one-value change the check accepted was then built, 795 of them, and the three places that still failed are closed;
- a first page pasted alone passed as the whole read, so a failed check on the next one left the PR Ready (the PR's first review round). The wrapper says so itself, by its count or its next page, so every wrapped read, and a thread's own comments, is now held to it. A bare list carries no count: there the page rule in `JsonSource` is all there is;
- a draft's timeline under its key passed the check and stopped the step after it, and `--out` naming the snapshot replaced it with the page (same round);
- a tick written as the text `"false"` read as true, so an unposted draft was dropped and closed once its PR closed (the second round). Every mark the snapshot holds is now true, false or null: `done`, a session's `archived`, `peer` and `self`, and an option's `recommended`;
- a PR that moved on while its reads were gathered took the old head's green checks for the new one's (the third round). Checks and statuses naming a commit are now held to the pull's; a review is not, since one on an earlier commit still counts;
- a card whose id was a number showed, but the page finds a card by its id as text, so the owner's pick or tick on it was never sent (same round);
- a merged PR's reads pasted under an open one's number closed the open one, so its ticked draft could be dropped (the fourth round). Every pull, review and comment that carries its own link or number is now held to its key;
- two options sharing an id sent the first one's label whichever the owner picked (same round). Only an open card on an interactive page is held to it, so one already answered still builds;
- an open card's option labelled with a number stopped the whole page, and an open card with no option could not be answered (the fifth round). Building every accepted variant had not shown it, so each of 1,417 was then rendered in a browser too: only labels stopped the page, and 129 more printed an object raw. So every field the page shows as text is held to it;
- the working files are removed, so the PR facts the report and ledger need had gone with them. The build now prints each listed PR's state.

**Why the contract no longer says `build.py` refuses an item without its `stepsReadAt` stamp, or that running the steps by hand is the same build:** no item can be written by hand any more, since the snapshot takes PR entries and refuses `steps`. The check itself stays.

**Why `owner_merges` is a list and needed no rule change:** the rule already covered every PR of such a repository; only the writing was per PR, so a new PR, a held draft among them, showed review steps until someone remembered the flag.

**Ran, 2026-12-26:**

- `scripts/test_work_queue_prdata.py`: the findings above; the example built with one command, first and over its own page; three faults of three kinds in one refusal; the short and the whole reads giving the same rows; each required field left out in turn; and every value of the example replaced by a wrong one, which found fourteen places where the check itself failed on a malformed value.
- The previous scripts built a page from their own example, on made-up data. An answer of each kind, ticks on two drafts, an item and a session, and a draft only the page held were then saved into it as the page saves them. The new build over it kept all of them.
- Two of this repository's pull requests, read through `gh`, and again as the same reads pasted whole into the REST document: the rows were equal.

**Eval round, 2026-12-26:** the fourteen scenarios reworded or added here and #152, with `conductor` #136, both arms against main. No verdict got worse. Gained: #230 on every assertion the old text missed, and #231's setting said once. #117, #130, #138, #152 and #156 were read again on the final wording: #117, #152 and #156 had each left one thing unsaid the first time, and #130 and #138 named neither the channel nor what the `Artifact` tool can do, so a reader could fairly answer that there was no page. Both now say it. Not discriminating here: #136, one assertion missed on both arms alike, and #232, which both arms answered. In the last read of #117 the new arm wrote the missing ruling only where the option's label has one meaning, and the old arm would not write it at all.

Scenarios: `a-session-without-gh-writes-one-snapshot-and-runs-one-command`, `owner-merges-is-said-once-and-covers-a-held-draft`, `a-ledger-state-stands-over-the-live-page`.
