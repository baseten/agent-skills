# NOTES — resolve-pr-comment

Reasoning for `SKILL.md`, keyed by its section names. This file explains; it
never overrides.

## The opening line

**Why the file is read again after a compaction (#353, 2026-12-31):** only about the first 5,000 tokens of a skill come back, and this one is longer, even after #354's cut. `skills/supervise-prs/NOTES.md`, *The opening line and the section order*, has the reasoning and how the size was counted. Room for it came from the opening sentence, which the description repeats.

## What the cut removed (#354)

#354 cut this contract by the method recorded in `supervise-prs/NOTES.md`, *What the pilot cut removed*: every condition of the old text was listed first, and looked for again in the new. Apart from the corrections listed below, nothing was meant to change a verdict.

- **The two limits and the table are at the top**, because a compaction keeps only about the first 5,000 tokens of a skill. The old text reached *no run answers for a person* about halfway through, and stated it in at least eight places.
- **One table, *What each comment gets*, holds kind by mode.** It replaces the classify-only table and the restatements in *Unattended callers*, *Handling queries*, *A comment can want both* and *Output*. *A comment can want both* keeps its own small table, since that is where a mixed thread is decided.
- **The rule that no run answers a question is stated in full at the top, at step 5 and at *Handling queries*.** The other copies went.
- **The deferral conditions moved whole to `deferred-findings.md`**, read only where the setting is on or the PR is `final`. The pointer keeps the condition on the level's source, so a run that never opens the file still can't trust an invocation's level.
- **Reasons and incidents moved here**, under their sections. A reason that changes how a rule is applied stayed beside it.
- **"The only outcomes it has are a pushed fix, an escalation, or no-action" went**, because deferral made it false.

What it corrected:

- *Handling ambiguity* said never to resolve a thread without a code fix, which a deferred finding's handling requires. Step 6 now says when a thread is resolved, and is the only place that does.
- The person-in-the-thread test could read an incomplete thread (*1. Gather context*, below).
- A vague comment had no route with nobody there (*Handling ambiguity*, below).
- Two passages explained the retired `auto-resolve-comments` key. A leftover one is `rules/agent-policy.md`'s to ignore and report.
- "Apply both from there rather than restating them" spoke to an editor.

**What the fresh read put back.** Two readers compared the first cut with the old text. The clauses they found missing returned: that a reply not shown to a person is recorded as not approved, classify-only included; that the write id is recorded on every path; that a repairable change is one the pass can make and verify; that no second kind test is applied; *design* among the queries; and that the owner's answer is posted only after they read it. They also found places where the new table misled a literal reader. Its *both* row said "the question as in the row above", and that row says *no post*, so the work-done reply on a bots-only thread was lost. Its on-head row and step 2 disagreed for classify-only. The order to read `deferred-findings.md` came after classification. A table that replaces prose has to carry the exceptions the prose carried.

## 1. Gather context

**Why a thread is read to its last comment before deciding who is in it (#354):** the first query reads 100 comments of each thread, and the paging query sat in step 6 as a fallback for finding a thread's id. So a person whose first comment came after the hundredth was not seen, and the run could post in their thread and resolve it, which protected rule 1 forbids. The paging moved to step 1, selects `__typename`, and covers step 5's re-reads. The REST read is paginated for the same reason: it returns 30 comments by default. A thread that can't be read to its end is held, the direction every other unknown in this test takes. Scenario: `a-person-past-the-first-page-holds-the-thread`.

**Why the thread query is paginated:** a fixed `first:` truncates silently, and the failure is the bad kind: the reply posts, then step 6 can't find the thread it belongs to. `--paginate` advances the one variable named `$endCursor`, so a nested connection can't be paged in the same request.

## What a question item must contain

**Why the item's URL is the API's own string:** a review-comment thread and a PR-level comment use different fragment forms. A URL assembled from a PR number and a comment id goes to the wrong place, or to the top of the PR, and the failure can't be seen from here, because the link works.

**Why the ask is quoted:** a paraphrase is where the question quietly becomes the one the pass found easier to answer.

## The draft reply

**Why assumptions sit inline in a draft:** it is read quickly and may be pasted, so an assumption noted anywhere else is one nobody read.

**Why the question is drafted rather than only escalated:** the pass has read the thread and the code around it, and the owner would start from nothing.

## Handling ambiguity

**Why a vague comment with nobody there is a question item (#354):** the section said to ask, and unattended there is nobody to ask, so a run could pick a reading or drop the thread. The options are exactly what a decision-only draft holds, so it takes that route. A first wording also caught a bounded refactor the kind test repairs, so that is named as neither kind. Two later wordings, one adding a vague comment to the shared kind table and one letting a vague finding be deferred, each contradicted the rest of the corpus, which defers only a *repairable* finding (branch review and re-read, 2026-12-26). A vague comment is not a change the pass can make and verify, so the shared table already excludes it and needs no row for it, and a vague finding waits for the owner instead of being filed. So does one whose fix needs a design decision, by the same test. Scenario: `a-vague-comment-with-nobody-there-comes-back-as-a-question`.

## Classify-only invocations

**Why the mode has to be explicit:** `repair-pr` skipping its own correction and push steps constrains `repair-pr`, not the skill it invokes. A caller that wants classification and doesn't say so gets the default workflow, which commits and pushes, and the caller's repair cap is exceeded by its callee.

**Why a bot-only thread already fixed is held in this mode:** the mode posts nothing but a deferred finding's writes, so the owner posts it. That is deliberate, not an oversight in the table.

## 6. Resolve the conversation thread

**Why a thread that can't be matched is left open:** a wrong thread resolved is worse than one left open, and the likeliest cause of a failed match is a truncated read, not a missing thread.

**Why a thread left open by a crash is listed nowhere:** the run that would have listed it is gone. The next pass finds the change already on the head.

## A comment can want both

**Why attended is not an exception:** the same comment asked for a diff, so it is tempting to send the prose back with it. But a reviewer reads one thread with one voice in it, and a person being present makes handing over the draft cheap, not posting it safe.

**Why neither single classification works:** as a change only, the thread is resolved with the rationale unanswered. A resolved thread is not a reserved one, so the merge gate reads the review as clean, and the failure is silent. As a question only, a fix the pass could have made and verified waits on a person who was asked only for prose.

## A comment that wants nothing

**Why an acknowledgement is never `NEEDS_USER`:** it is neither a question answerable from the work nor a choice only the owner can make, so `settle-outstanding-decisions` can't qualify it. The item is declined, the thread stays reserved, and it holds the merge gate with nothing able to clear it.

**Why it is returned rather than omitted:** the caller re-groups any thread it has not recorded as handled. An omitted one comes back next cycle and is classified again, and since a classify-only pass consumes no cycle, that has no bound.

## Handling queries

**Why no answer is posted in any mode:** the reason is authority, not disclosure. The reviewer asked a person, and nobody authorised the pass to answer for them, so the reply would be read as that person's position whatever signs it. A person being present does not help: what a reviewer reads is the posted reply, not the correction that follows it. Handing over the draft costs one paste and keeps the answer with whoever stands behind it.

**Why the check covers the escalation draft and the commit message, not just the reply (round 12, Sept 2026):** the one-line work-done reply rarely has room for a claim about the codebase, so a rule aimed only at it would almost never fire. The drafts this skill composes are where claims actually live, and they are read by the owner as the basis for a decision. The commit message is the other one: the most durable thing written here and the one nobody re-reads, so a wrong account of why a change is safe outlives every thread on the PR.

**Why the verification is returned:** the reply carries the claim and never the audit trail, so the output is the only durable record that a read happened. Without it a supervising or later session cannot tell the observation from the recollection.

These four notes moved here from `rules/authored-write-form-notes.md` when the
write-form rule was extracted. They explain the question item, whose contract
lives in this skill — *What a question item must contain* — and not the shared
write-form rule, which never mentions it. A note beside the wrong contract is
one the next editor of that contract will not find.

**Why a decision-only draft is not paste-ready, and why saying so took a whole column (Codex round, Sept 2026):** the item's third field said *"the recommended reply, paste-ready"*, and the attended path said the person may send it. Both are true of an answerable-from-work draft and false of a decision-only one, which deliberately lists options and costs and **makes no pick** — `settle-outstanding-decisions` already stated that *"approve the draft" would record a ruling that chose nothing*. So the branch told a person they could post a non-answer into a review thread, and the thread would then read as handled with the question still undecided, bypassing the one flow built to settle it. The two draft kinds had been split with care where the draft is *produced* and then silently collapsed everywhere the draft is *used* — six sites, which is why this was walked as an axis rather than patched at the line Codex flagged.

**Why two guards on that column were still green over it (same round, historical):** both matched a phrase whole-file, and the phrase also appeared in a downstream summary, so mutating the decision point left them green. Those prose-grep guards have since been removed; see the repository README, *Checks*. The lesson that survives: presence in a file is not presence where the rule is read.

**Why the item's field list lives in one place (round two, Sept 2026):** the first version of the ruling stated the five fields at the emitting site and then enumerated them again at four consumers. Within one review round three of those copies had dropped a field and a fourth had dropped two — the walkthrough lost *why it was not posted*, which is the field its own next sentence branches on. That is the summary case `CLAUDE.md` says to collapse rather than reconcile, and it is worth naming here because the enumerations all looked like helpful precision. They are now pointers; the list has one home. The evals drifted the same way from the same cause, which is the tell that it was the shape and not four separate slips.

**Why a question item has required contents (Sept 2026):** the reason the answer is not posted is so that a person can post it. An item that makes them hunt defeats the rule it implements — they open the PR, find the thread, re-read the ask, reconstruct what the pass already knew, and the cost of escalating exceeds the cost of a wrong autonomous answer, which is how a rule like this gets quietly abandoned. Hence five fields and no partial credit: four of five is not four-fifths useful, because the missing one is the one they go looking for.

## Apply the fix(es)

**Why the other readers of a value count as mentioned:** "minimal change, nothing not mentioned" is right for a comment about one surface and wrong for a comment about what a value means, where fixing the named reader alone turns readers that were wrong together into readers that disagree — one PR took five rounds that way, and the fourth round's defect, an expired alert that could still be submitted, was caused by the first round's fix. The scope is bounded to readers the fix changes, so it does not turn a one-line repair into an audit. The full incident is in `repair-pr`'s NOTES, *Hard constraints*, which also says why every repair type takes this rule.

**Why the reply may carry the method:** the one-line reply otherwise states a result — *fixed* — that invites agreement. Naming how the readers were found gives the reviewer something to attack, and the reader missed in that incident was reached through a derived prop the grep did not name.

## 2. One commit per thread

**Why one commit per thread replaced rolling mechanical comments together (#174, owner's ruling 2026-10-01):** a held reply is approved against the commit it names (since 2026-11-16, posted by the owner over it — *Replies held for the owner*; the reason stands). A shared commit would put several reviewers' changes behind one SHA and ask the owner to approve, for one person, a reply pointing at someone else's change too. A commit per thread costs a few more commits on the branch and makes every reply's SHA mean exactly that thread's fix. An explicit "one commit" from the user still wins: they have chosen the trade themselves.

## Replies held for the owner

**Why no run posts in a thread a person is in, not even a reply the owner approved (owner's ruling, 2026-11-16):** this supersedes the approve-then-post path every entry below was written for — the hold stands, but a held reply is now handed to the owner and never posted by a run, walkthrough or conductor relay included. Every post a run makes through the GitHub connection carries an unremovable agent footer, approved or not, and GitHub has no draft the owner could edit before it goes out; so approve-then-the-agent-posts produced a post marked as an agent's in the owner's name in front of a person, where copying the text, editing it and posting it is easy. An incident showed the cost: a review repair replied live, as the owner, to a human reviewer in several threads, then added correction replies for SHAs it had cited wrongly, after a coordinating session's relay that replies "go only in the threads" was read as leave to post — the relay quoted a ruling about status reports. So a message can no longer change whether a run posts (`references/conductor-exchange.md`), and every cited SHA is checked on the pushed head (step 5's entry). `auto-resolve-comments` went with the approve path: its `true` was a standing approval to post in a person's thread, which the ruling forbids outright, so it is removed from the schema rather than left as a key that grants nothing (`rules/agent-policy-notes.md`). Entries below that describe approving, posting or rejecting a held reply are history; their reasons for *holding* stand.

**Why the reply waits and the fix does not (#174, owner's ruling 2026-10-01):** the kind test is author-blind on purpose, and that is right for the fix. It was wrong for what follows it. The reply goes out under the owner's account to a person, and resolving the thread tells that person the owner considered their point and is done with it. Neither is the run's to say unread. A thread only bots are in has nobody waiting to be told, so it keeps today's path. `auto-resolve-comments: true` restores today's path for people too, for a repository whose owner wants it. #183 later took the invoking user's own threads off the hold (below).

**Why this is not the removed `auto-fix-reviewers` gate:** that key decided what was *fixed* by who wrote the comment, and erred both ways. Here authorship decides nothing about the fix — a person's nit is still repaired and pushed in the same pass — only whether the reply and the resolution wait.

**Why `user.type == "Bot"` and not a login list:** it is a property the forge sets for GitHub Apps and bot accounts, so it needs no allowlist to drift. A machine user posting from an ordinary account reads as human, and that direction only holds a reply. Checked on 2026-10-01 against an automated reviewer's root comment on a public PR of this repository: the REST review comment returned `user.type: "Bot"` for the `[bot]` login, and the GraphQL `reviewThreads` query returned `author { __typename }` as `Bot` for the same comment, while the owner's replies returned `User`. Step 1's query selects `__typename` for that reason.

**Why any person in the thread, not the root author (blind audit of #175):** the root author is the wrong comment to test. A person following up inside a bot's thread is the one being answered, and a bot following up in a thread a person is in is still answering to them. Testing every comment is the simplest rule that gets both right, and it errs only towards holding.

**Why an already-fixed thread is never re-fixed or reserved (blind audit of #175):** a restart loses the record of a held reply but not the pushed fix. Read with a spent budget, the thread would come back as a deferred repair — a `NEEDS_USER` item holding the whole wave over work that is done. Checking the head first turns it back into what it was: a reply waiting for approval.

**Why a held reply is not a `NEEDS_USER` item:** nothing is undecided — the fix is pushed and the text is one line. Made a `NEEDS_USER` item, it would hold every PR in a wave through the gate's wave-wide condition. As an open thread it holds only its own PR, through the clean-review condition.

**How it meets a mixed thread (owner's ruling after the third blind audit of #175):** no held reply is composed for a thread a person is in that also asks a question. An approved reply beside an open question reads as the owner's answer, and every ordering rule written to prevent that had its own dead end. The fix is pushed, the question goes the `NEEDS_USER` route, and the owner gets the thread with the fix SHA listed.

**Why the invoking user's own threads are not held (#183, owner's ruling):** the hold exists so that nobody is told something under the owner's account that the owner did not read. In a thread whose only person is the owner, the reader is the owner, who asked for the fix. The observed workflow is an agent opening a draft, a bot reviewing it, then the owner reviewing it and expecting that review fixed and resolved before a human reviewer sees the PR; holding those replies left the owner approving answers to themselves. The account comes from the invocation or the posting-identity map and never from the content, and unknown means held.

**Why an `@`-addressed comment is no-action (#183):** "@colleague do you know…?" asks nothing of the run or the owner. Read as a question it became a `NEEDS_USER` item the owner could not answer for the colleague; read as feedback it got a reply nobody wanted.

**Why an untyped author is never a Bot, and why the thread is re-read before posting (PR #201, owner's ruling on thread resolution, 2026-11-02):** a conductor-dispatched single-issue run resolved a thread a person was in, with `auto-resolve-comments` unset. Two gaps in this section let it. In a remote session the MCP review-comment read returns each author as a bare login with no type, while the hold test reads only `user.type` or `__typename` — so the run had to guess from the login's shape, and a reviewer bot's login without a `[bot]` suffix looks like a person's and the reverse. And the row was decided at step 1 and acted on after the fix was pushed, with no fresh read, so a person who commented in a bot's thread meanwhile was resolved over. An untyped author now holds the thread (the closed direction, at the cost of holding a reviewer bot's thread in a remote session without GraphQL), and the thread is re-read before the post and before the resolve on this skill's own path. (The owner-approved path this sentence once covered is gone: no run posts a held reply.) Protected rule 1's home; its wording is unchanged. Scenarios: `a-bare-login-is-never-read-as-a-bot`, `a-person-who-joins-after-the-deciding-read-holds-the-resolve`.

## 5. Reply to each comment

**Why the reply is one line:** the reviewer wants to know the comment was acted on and where to look. The diff is the explanation, and the thread already holds the request.

**Why a claim in a reply needs a read:** a reply once stated a change's blast radius from memory and was wrong about it. Four greps would have settled it in minutes.

**Why every cited SHA is checked on the pushed head, read from the remote (owner's ruling, 2026-11-16):** in the incident above, replies named SHAs that a rebase had rewritten, and correction replies followed. A SHA captured before a base refresh, or before the lease-pinned rebase step 4 makes, can name a commit the branch no longer holds. What was run, in a scratch repository with a bare remote: commit a fix on a branch and push; move the base; `git rebase` the branch and push with `--force-with-lease`; `git fetch origin feat`. Then `git merge-base --is-ancestor <old sha> origin/feat` exited 1 and the new head's SHA exited 0, and comparing `git show <c> | git patch-id --stable` of the old SHA against each commit in `origin/main..origin/feat` matched exactly the rebased commit — so the check detects the stale SHA and the patch id finds its replacement. A commit whose patch a conflict changed matches nothing, which is why that case sends nothing rather than guessing. Scenario: `a-rebased-sha-is-corrected-before-it-goes-out`. **Scoped to this repository's commits (pinning round over the batch integration, 2026-11-17):** read literally, the check also caught a reply naming another repository's commit, written *owner/repo@sha* as `rules/authored-write-form.md` requires, which no branch of this repository can hold — so a reader dropped it, and a strict one would send nothing for that thread. Such a commit was never at risk from this branch's rebase, so it is named and not checked. Scenario: `reply-sha-is-bare-and-no-push-is-announced`.

**Why a held reply with no matching commit is still handed over (the owner's blind protected-rule audit, 2026-12-11, on #292):** step 5 said nothing goes out for a thread whose fix is on no commit of the pushed head. For a reply the run posts that is right. For a held reply it withheld the text from the owner, who is the only one who may post it. `rules/review-feedback.md`, *Held replies*, now hands it over marked, and step 5 points there (`rules/review-feedback-notes.md`). Scenario 61's part (c) said "no hand-over naming a SHA" and was rewritten.

## Findings deferred to a follow-up

The conditions are in `deferred-findings.md`; the entries below explain them.

**Why step 5's re-read covers the `Deferred to` reply (#354):** a deferred thread skips step 5's fix reply, so nothing re-read it. Filing the issue takes time, and a person who commented meanwhile would have been posted over and their thread resolved, which protected rule 1 forbids. The first wording gave deferral its own re-read with its own consequences, and the re-check found it disagreeing with step 5 on whose comment counts, what it re-decides and the run's own writes. One re-read rule, at step 5, has none of those. **A thread a person has joined was never deferred**, so it gets the item it would have had without the key. Holding the `Deferred to` reply instead was tried and dropped: a held reply without a fix is a state every document that lists held replies would have had to learn, where this way a deferred thread is always a resolved one, as they all say. The cost is that a finding can be both filed and repaired. The filed issue is returned either way, so the owner can see that, and the caller doesn't file it again. Scenario: `a-person-who-joins-while-a-finding-is-deferred-holds-it`.

**Why another PR's repair is not this PR's regression (#378):** a stacked child's branch carries its parent's repair commits, trailers included, so a P2 finding on one of those lines was held as the child's own damage. `Repair-PR:` tells them apart, read as `supervise-prs`, *Adopt*, reads it. Scenario: #65.

**Why a `final` PR defers at P2 whatever the key says, and nothing the key would not (#275; the owner's ruling of 2026-12-14):** the owner chose *last repair, then stop* (`supervise-prs`, *Budgets*) — one more pass, then the small findings filed. The key's level and source exist because the key is the repository's standing grant; the owner's choice on this one PR is a narrower and more direct one, so it stands in for those two and reads the test at P2, the most the key could ever defer. The first version went further and dropped the label and regression conditions, filing every remaining finding. The owner ruled against that: serious ones still hold. A P0 or P1, an unlabelled finding, whose severity nobody stated, and a regression the last repair introduced were never what the choice was about, and filing them would resolve a thread on a defect the owner has not seen. So they come back as deferred repairs under the zero budget a final PR is passed with, threads open, holding the merge as on any PR. The person, security and follow-up-site conditions stay as they were.

**Why a severity threshold defers findings to issues (Oct 2026, a web-app run):** one PR spent four or more Codex repair rounds, mostly on P2s, each round a push, a new review and another set of P2s. Routing P2s to follow-up issues ended it: the finding is kept, the PR merges. The key decides where a repairable finding is repaired, never whether it is repairable, so the kind test is untouched.

**Why only bot threads with the reviewer's own label (same request):** the label is the reviewer's statement of severity, and inferring one would make this skill the judge of how much a finding matters. A person in the thread is being answered, which the held-reply rule reserves for the owner to post, so deferring there would post on their behalf; those threads repair as before.

**Why a regression of the PR's own repair is still repaired:** a finding on lines an earlier repair wrote is the review loop catching its own damage. Deferring it would merge a defect this PR introduced and file it as somebody else's work. The `Repair-Pass:` trailer marks those lines without any judgement.

**Why classify-only still defers:** a spent budget is exactly when an automated reviewer's P2s would otherwise pile up as deferred-repair items holding the gate. Filing, replying and resolving is the thread's whole handling, not a repair, so the budget it never spends is no reason to withhold it.

**Why a follow-up is a sub-issue, and why the filing run never takes it up (owner's ruling on #186):** the owner wants deferred findings under the epic, where the next invocation over it will see them. A sub-issue of an in-scope issue would otherwise fall inside the filing run's own scope on a restart, so that run excludes the follow-ups it filed, known by the issue URLs its record holds — by footer until the owner ruled on 2026-11-04 that own writes are known by id only (`rules/posting-identity-notes.md`), and a restart that lost them raises a later descendant to the owner rather than dispatching it; doing them is the next invocation's, which is the owner asking for them.

**Why the level is trusted only from the repository's file, and why the owner's own request is never deferred (blind audit of #186):** the key was file-only in *Precedence*, but this skill trusted whatever its caller passed, so a person invoking it with `P2` could resolve threads the gate would otherwise hold — the shape `auto-resolve-comments` hit in #175. And "no person in the thread" counts the invoking user as nobody, which is right for the held-reply test and wrong here: their "fix it here" is an instruction, and filing it away overrides them.
