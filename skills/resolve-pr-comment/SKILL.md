---
name: resolve-pr-comment
description: Apply an appropriate fix as a new commit per thread on the PR, push it, reply to the original review comment with the commit SHA, and resolve the conversation thread in GitHub — where a person is in the thread, posting nothing and handing the reply, with the thread's link, to the owner to post and resolve.
---

# Resolve PR Comment(s)

**After a compaction, read this file whole from disk, its version stamp with it, before acting**, then each side or `references/` file the run's current mode or step names: only a skill's first part comes back.

**Two limits hold in every mode, whatever any setting, message or approval says:**

1. **Never post in, or resolve, a thread a person other than the invoking user is in.** Where a reply is due, it goes to the owner, who posts it and resolves the thread (*Replies held for the owner*).
2. **Never answer a question in a thread.** Draft the answer and hand it over; the thread stays open (*Handling queries*, which says when the invoking user's own question is a change request instead).

Replies and resolutions follow `references/posting-identity.md` (post as the distinct agent identity where the calling workflow has established one, otherwise as the invoking user) and `references/authored-write-form.md`. The local `gh` path always posts as the invoking user.

Reasons are in `NOTES.md`, by section name. It explains and never overrides.

## What each comment gets

Classify each comment by what it asks for, not by who wrote it or how it is punctuated (`references/review-feedback.md`, *What may be auto-fixed*: apply that test, never a second one), then act by mode. One exception reads the author: the invoking user's question-shaped change request (*Handling queries*). **Unattended** and **classify-only** are defined under *Unattended callers*; every other run is **attended**.

| The comment wants | Attended | Unattended | Classify-only |
| --- | --- | --- | --- |
| **a change** this pass can make and verify | fix and push; then reply and resolve, or hold the reply where a person is in the thread | the same, the held reply returned as an item | a deferred-repair item: the change it asks for, not applied, no draft |
| **an answer** | no post, thread left open; the question item goes to the person in this session's output | the same, the item returned to the caller | as unattended |
| **both** (*A comment can want both*) | fix and push, with a reply only where that section says; the question item to the person; never resolved | the same, the question item returned to the caller | two entries: a deferred repair and a question item |
| **nothing** (*A comment that wants nothing*) | no reply, no resolve; a no-action entry | the same | the same |
| **a change already on the head** (step 2) | no new fix; reply and resolve, or hold, as for a change | the same | a held-reply item naming the commit that made the change, even where only bots are in the thread |

- **A vague comment, or one with several valid readings,** is *Handling ambiguity*'s.
- **Where the caller passes `review-defer-severity` at a level other than `off`, or marks the PR `final`, read `deferred-findings.md` before classifying, in every mode**: some findings are filed as follow-ups instead of getting the row above (*Findings deferred to a follow-up*).
- **A thread back on a newer comment has that comment classified**, whoever but this workflow wrote it — alongside any open reserved question, never instead of it (`references/review-feedback.md`, *Held replies*). So the last row applies only where nothing is newer than the fix but the request itself, or where the newest comment asks for a change already made. In classify-only, a thread on that row that also carries a question returns only its question item.

## Task

Resolve PR comment(s): $ARGUMENTS

The argument should be a PR number/URL, one or more review comment URLs, or a combination. If only a PR number/URL is given with no specific comments called out, ask which comment(s) to target before proceeding.

Determine `owner/repo` from the current git remote (`git remote get-url origin`) rather than assuming a fixed repo.

## Workflow

### 1. Gather context

In a remote/web session (no `gh` CLI access), use the GitHub MCP tools:

- `mcp__github__pull_request_read` (method `get`) for PR metadata
- `mcp__github__pull_request_read` (method `get_review_comments`) for review threads — returns thread IDs (for resolving) and comment bodies/paths/lines. Where it gives only a bare login, read each author's type as *Replies held for the owner* requires.

In a local session with `gh` CLI available:

```bash
gh pr view <PR> --repo <owner>/<repo> --json number,title,headRefName,url,comments
gh api --paginate repos/<owner>/<repo>/pulls/<PR>/comments

# Review threads are GraphQL-only: `gh pr view` has no such field. This is the
# only source of the thread id step 6 needs. `--paginate` needs `$endCursor`
# and `pageInfo`, and does not page the nested `comments`.
gh api graphql --paginate -f query='
query($endCursor: String) {
  repository(owner: "<owner>", name: "<repo>") {
    pullRequest(number: <PR>) {
      reviewThreads(first: 50, after: $endCursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          id isResolved isOutdated path line
          comments(first: 100) {
            totalCount
            pageInfo { hasNextPage }
            nodes { databaseId author { login __typename } body url }
          }
        }
      }
    }
  }
}'
```

**Read a targeted thread to its last comment before deciding who is in it.** Where its comments report `hasNextPage`, or fewer came back than the thread's total, page that thread on its own. Where a targeted comment is on no thread's first page, page the threads not yet read to their end the same way, newest first, until it is found:

```bash
gh api graphql --paginate -f query='
query($endCursor: String) {
  node(id: "<THREAD_NODE_ID>") {
    ... on PullRequestReviewThread {
      comments(first: 100, after: $endCursor) {
        pageInfo { hasNextPage endCursor }
        nodes { databaseId author { login __typename } body url }
      }
    }
  }
}'
```

The same holds for any other read of a thread, step 5's re-reads included. A thread whose remaining comments cannot be read is treated as one a person is in.

If specific comment IDs or URLs were provided, fetch those directly. Read the referenced files at the relevant lines to understand what each comment is asking for.

### 2. One commit per thread

**Each thread's fix is its own commit, whatever its size**, so each reply names a SHA that holds that thread's change and nothing else. Three typo threads are three commits. A user's explicit instruction ("one commit", "separate commits") wins over this default.

**A thread whose requested change is already on the head is not fixed again**, in any mode and whatever the budget. It gets no commit, and is never a deferred repair or a `NEEDS_USER` item for that change. Its reply names the commit that made the change, posted or held as *Replies held for the owner* decides, or in classify-only as the last row of *What each comment gets* says.

State the commit plan before touching any files.

### 3. Apply the fix(es)

**Classify-only skips steps 3-6.** A thread deferred to a follow-up is not fixed here either: *Findings deferred to a follow-up* is its whole handling, step 6 included.

- Make the minimal change needed to address each comment. Do not refactor, clean up, or change anything not mentioned in it.
- **Where the comment is about what a value means or when it becomes true** — not about how one surface presents it — **the other readers whose behaviour that changes count as mentioned.** Follow the value through its call sites and anything derived from it (a prop, a memo, a cache) to where it is rendered or gates an action, fix at the definition where you can, and ask what a user can still do that the value was meant to prevent. Only readers the fix changes; other findings stay out.
- **Where the requested change is a test, or adds one, run the checklist in `references/a-passing-test-is-not-a-verified-fix.md` against it, the time rule included.**
- Check this repo's contribution doc (`CLAUDE.md`/`AGENTS.md`) for pre-commit checks (typecheck, lint, format, test, or equivalent) and run/fix them before committing.
- **Where lint rejects the same fix twice, redesign the fix rather than suppress the rule.** Where the requested behaviour cannot be had without the suppression, revert what you tried for that comment, leave it unfixed, and treat it as a query needing the owner's choice (*Handling queries*): keep the behaviour and suppress the named rule, or drop the behaviour. A suppression the reviewer asked for is the one exception.

### 4. Commit and push

Commit per thread (`git add <files>`, `git commit -m "<concise description of what was fixed>"`), then push once, `git push -u origin <branch>`, after every thread's commit is made and step 3's checks have run. **No reply naming a SHA is posted before that push.**

Commit messages describe the fix, not the review comment ("Fix off-by-one in pagination", not "Address PR comment"), and follow *Closing keywords* (`references/authored-write-form.md`). **One that asserts something about existing code needs a read behind it** (`references/establish-do-not-assume.md`, *You are about to assert it*).

**Under a repair pass** (`repair-pr`, *Recovery / checkpointing*):

- **Trailers.** Every commit this skill makes carries the repair trailers the pass supplied, unchanged, and the `[skip ci]` token where it supplied one, beside any the repository requires — a single commit the user asked for included.
- **A base refresh the pass supplied** is made just before the one push, by the PR's `branch-update` the pass passes, as `repair-pr`, *Recovery / checkpointing*, says, which also names when it is returned unmade:
  - a rebase of the pass's head, with `--onto` on a stacked PR, pushed with `--force-with-lease=<branch>:<the head the pass started from>`, the replies naming the rebased SHAs. One that would drop a commit the pass made is not made; one whose force-push is refused is undone, asking nothing. Either way the refresh goes back unmade;
  - a merge where the value passed is `merge`, and always on the integration PR's head;
  - before that push, step 3's checks run again on the result. Where the refresh alone turns them red, it is undone and handed back unmade.
- **Checks still red at the end:** the push still happens, no reply or resolution follows (steps 5-6), and the pass returns `FAILED`.

After pushing, capture each commit's SHA (`git rev-parse --short HEAD`, `HEAD~1`, …).

### 5. Reply to each comment

**A reply reports work done and never answers a query**: in no mode does a reply of any kind carry the answer (*Handling queries*). Where the comment asked for both, it says what changed and stops there, and the question is escalated with its draft.

**Whether a run posts it at all is decided first**, by *Replies held for the owner* below. **Re-read the whole thread immediately before posting any reply in it, a `Deferred to` one included, and again before resolving it** (step 6): a comment by anyone but this workflow that the deciding read did not see re-decides the thread from that read, and a person found there holds the resolution and any reply but a `Deferred to` one, which is dropped (`deferred-findings.md`).

**Every SHA of this repository a reply names is on the pushed head, read from the remote after the push**, checked before the reply is posted and before a held reply is handed over: `git fetch origin <branch>`, then `git merge-base --is-ancestor <sha> origin/<branch>` for each. Another repository's commit, written *owner/repo@sha*, is not checked here. One that fails is corrected before anything goes out, to the commit on `origin/<branch>` carrying the same change: the one whose `git show <commit> | git patch-id --stable` matches the old SHA's. Where none does, no reply is posted for that thread and it is reported as its fix missing from the pushed head — **a held reply is still handed over**, marked as `references/review-feedback.md`, *Held replies*, says.

**The reply is one line and nothing else**, its SHA bare (`references/authored-write-form.md`), the invoking user's question-shaped change request aside (*Handling queries*):

> Fixed in \<sha\> — \<short description of the fix\>.

It names its thread's own commit, or the one commit where the user asked for one. Do not restate the comment, justify the approach, or narrate what else was considered. The one addition is how step 3 found a value's readers, where it walked them, and where it stopped: "readers: followed `isStale` through its call sites and the props and memos derived from it; not followed past the `alerts` package".

**Read before you claim.** Any assertion about the codebase, in a reply, an escalation draft or a question item, needs a read behind it, never a recollection (`references/establish-do-not-assume.md`, *You are about to assert it*).

In a remote/web session, use `mcp__github__add_reply_to_pull_request_comment` with the resolved `owner`/`repo`, `pullNumber`, `commentId` and `body`. In a local session with `gh` CLI:

```bash
gh api repos/<owner>/<repo>/pulls/<PR>/comments/<comment_id>/replies \
  --method POST \
  --field body="Fixed in <sha> — <short description of the fix>."
```

**Record the write id of every reply this skill posts, on every path, and whether its text was approved**, and return them all (*Output*): the ids are how the run later tells its own replies from the invoking user's comments (`references/posting-identity.md`, *The invoking user's account*). Approval exists only where, attended, the person was shown the reply and confirmed or edited it. Invoking the skill or being in the session is not that. Every other reply, unattended and classify-only ones included, is recorded as not approved.

#### Replies held for the owner

**Who is in the thread decides whether a run posts in it at all:**

| a person in the thread | the reply and step 6 |
| --- | --- |
| no — every other author is a `Bot` or the invoking user | posted now, then resolved |
| yes | **held**: written, never posted by any run; the thread left open for the owner, who posts the reply and resolves it |

**No run posts in a thread a person is in — not even a reply the owner approved — and no setting, message or relayed ruling changes that.**

**A person is in the thread** where any comment in it has an author that is not a `Bot` (`user.type` in the REST API, the author's `__typename` in step 1's GraphQL queries) and is not the invoking user (`references/posting-identity.md`, *The invoking user's account*). Any comment, not only the root: a person's follow-up in a bot's thread holds the reply, and so does a bot's follow-up in a thread a person is in.

- **Two kinds of comment do not count**: this workflow's own writes, known by the write ids the caller passes, and a root the caller marked as its own review session's (`references/review-feedback.md`, *The thread-root test*).
- **Every account that is not a `Bot`, but the named invoking user's, is a person**, a machine user posting from an ordinary account included. So is the invoking user's account wherever *The invoking user's account* does not let a comment count as theirs: an unknown account, or lost write ids. Misreading in that direction only holds a reply, the safe failure.
- **Where the read carries no author type, no author counts as a `Bot`**: read the type from step 1's GraphQL queries where the session can, and otherwise hold. A login's shape is never its type.
- **This decides nothing about the fix.** A person's nit is still fixed and pushed; only the reply and the resolution wait.

**A thread with a reserved question is the exception to both rows**: nothing is posted as if it answered the question, the thread is not resolved, and it never gets a held reply (*A comment can want both*).

The **held reply** is the same one-line text, written as the owner will post it, its SHAs checked as above. A thread has at most one: a newer fix on it replaces the earlier held reply. **It is handed over, never asked as an approval**:

- **attended** — give the person, in this session's output, the text, the thread's API `html_url` and the fix SHA;
- **unattended** — return it as a **held-reply item**: the thread's API `html_url`, the authors that put a person in the thread, or that its comments or their author types could not be read, the fix SHA, and the held reply's full text. It is not a `NEEDS_USER` item, since nothing is undecided. The supervising run reports it, carries its text to the owner and holds the merge gate on it; it does not outlive the run (`references/review-feedback.md`, *Held replies*).

**Wherever it is shown, every comment posted in the thread since the fix is shown with it**, re-read at that moment. The owner posts it as written, edited, or not at all, and resolves the thread; no run does either, and none records it as approved.

**The owner's own post of the held text is a new comment that wants nothing**, as an acknowledgement is: a no-action entry, the thread left open for the owner.

### 6. Resolve the conversation thread

**Resolve a thread only where its reply was posted by step 5 with its fix on the pushed head, or its finding was filed or linked as a follow-up and the `Deferred to` reply posted** (*Findings deferred to a follow-up*). A reply alone is never enough, and a thread whose reply is held, or that carries a reserved question, is never resolved by a run: that is the owner's. If the session died between the reply and the resolve, the thread stays open for the owner.

In a remote/web session, use `mcp__github__resolve_review_thread` with the resolved `owner`/`repo` and the `threadId` (node ID) from step 1. In a local session with `gh` CLI:

```bash
gh api graphql -f query='
  mutation {
    resolveReviewThread(input: { threadId: "<THREAD_NODE_ID>" }) {
      thread { isResolved }
    }
  }
'
```

The `threadId` is the thread's `id` from step 1's query, a node id like `PRRT_kwDO…`. **A thread has no `databaseId`**; asking for one fails the whole query. Match on the nested `comments.nodes[].databaseId`, the numeric id of the comment you replied to.

If no thread matches, step 1's search of the longer threads included, **do not resolve anything** (`references/absence-is-not-a-verdict.md`): say the thread id could not be resolved for that comment and stop.

## Unattended callers

`repair-pr` and the orchestrators invoke this skill with nobody watching. A caller states that by passing an unattended context; treat a caller that supplies a thread set it selected itself, rather than a human naming comments, as unattended.

Unattended reaches the same verdicts as attended. Only where the result goes differs: every `NEEDS_USER` item and held reply is returned to the caller, carrying every field its section requires, and the thread is left open.

### Classify-only invocations

A caller may invoke this skill to **classify and draft only**, by passing a classify-only context. `repair-pr` passes one whenever its remaining repair budget is zero. **The mode has to be explicit**: without it the default workflow commits and pushes, whatever steps the caller skips on its own side.

In that mode **steps 3-6 do not run**: make no correction, run no verification, commit nothing, push nothing, reply to nothing and resolve nothing — a deferred finding aside. Check the head for changes already made, then return every supplied thread as its classification and nothing else: the classify-only column of *What each comment gets*, or what the bullets under it say for a vague comment or a deferred finding. A held-reply item carries what *Replies held for the owner* lists, its SHA checked as step 5 says; where no person is in the thread, it says so in place of the authors. A deferred-repair item is a kind of `NEEDS_USER` item, not an alternative to one. A thread that wants both is handled only once the caller has recorded both entries.

### Findings deferred to a follow-up

**Read `deferred-findings.md` beside this file before classifying, and follow it, where the caller passes `review-defer-severity` at a level other than `off`, or marks the PR `final`.** It holds the whole test: which of an automated reviewer's findings are filed as follow-up issues instead of repaired, which never are, and their whole handling: file or link, reply, resolve. Otherwise nothing is deferred. Bar on a `final` PR, a level other than `off` counts only where its source is the repository's file (`references/agent-policy.md`, *Precedence*).

### What a question item must contain

The item exists so that a person can post the reply without hunting. Every `NEEDS_USER` **question item** carries exactly these five things, in this order:

| # | field | rule |
| --- | --- | --- |
| 1 | **the thread's `html_url`** | **as returned by the API, verbatim, never a hand-built anchor**: comment kinds use different fragment forms, so a rebuilt link lands in the wrong place and still looks fine. Take the comment's `html_url`, or `url` from step 1's GraphQL queries. Not sure a URL came from the API → re-read the thread |
| 2 | **the ask, quoted** | the reviewer's own words, **at most 2 lines**, trimmed with an ellipsis rather than paraphrased |
| 3 | **the recommended reply** | by draft kind (*The draft reply*). **An answerable-from-work draft is paste-ready**: one line where the answer fits in one, written as the person would post it, with no preamble or commentary. **A decision-only draft is not**, and is never presented as if it were: label it **`decision — not for posting`** and say the person's next step — decide, then answer in their own words, or route it to `settle-outstanding-decisions` |
| 4 | **the SHA of any code change made for this thread, or `none`** | explicitly `none` where nothing was pushed; where the thread already has a fix on the head from an earlier pass, that fix's SHA; on a thread that wants both, the pushed fix |
| 5 | **why it was not posted** | one clause saying which case this thread is — *needs your intent*, *product decision*, *only you can confirm the constraint* — not a restatement of the rule |

**Row 1 governs every thread URL in this skill's output**, not only a question item's.

### The draft reply

The draft is material for a person, **never posted by this skill, on any path**. What it contains depends on the kind of question:

| Question | Draft |
| --- | --- |
| **Answerable from the work** — "why this approach", "does this handle X", "where is this covered" | The actual answer, with the evidence: the file and line, the constraint that forced the choice, the test that covers the case. State it as a claim the owner can check, not as a hedge |
| **A decision only the owner can make** — which behaviour is wanted, whether to accept a tradeoff, product intent | The options and what each costs, and **no pick** |

- Mark every assumption inline, where the claim sits: `[assumes the retry budget is per-request, not per-batch]`. Where the thread cannot be answered without information the pass does not have, say what is missing instead of writing around it.
- Keep it to what the thread asks.
- **What the person can do with it depends on the kind.** An answerable-from-work draft they send as themselves, edit first, or throw away. A decision-only draft is not theirs to send, because it answers nothing: they decide first, and approving it as it stands would record a ruling that chose nothing.
- **The person who posts the draft authors it** (`references/authored-write-form.md`). That does not carry over to a later write that contains the answer: `settle-outstanding-decisions` posts a **ruling comment**, and whether that was approved is decided there, of the complete comment (*Recording the ruling*).

## Handling ambiguity

- If a comment is vague or has multiple valid interpretations, ask before making any code changes.
- If the fix requires understanding broader context (e.g., a refactor or design decision), summarize the options and let the user decide.
- **With nobody there to ask — unattended or classify-only — change nothing for either kind**, and return the comment as a `NEEDS_USER` question item, its decision-only draft listing the readings or options.
- A bounded refactor the comment itself specifies is neither kind: it is a change like any other.

## Handling queries

If a comment's correct response is prose rather than a diff — clarification, rationale, intent, design, or an objection needing a decision — **it is `NEEDS_USER` in every mode, and this skill posts no answer to it.** The reviewer asked a person, and nobody authorised this pass to answer for them; a person being in the session does not change that. Classify it, write the draft (*The draft reply*), leave the thread open and unresolved, and hand the question item to whoever is waiting on this pass: the person who invoked it, or the caller. **A thread that ends without a code change is never closed out by prose from this skill.**

**One path posts an answer this skill drafted, and it is not this skill**: `settle-outstanding-decisions` posts the text after the owner has read it and approved or edited it, marked as their ruling, and only in a thread no person is in. Where one is, it hands the ruling to the owner to post.

**Judge by what the comment asks for, not by its punctuation.** "Could you add a null check here?" is a change request, and reserving it would hold the merge gate over a trivial fix. "I don't follow why this needs a second pass" wants prose.

**The invoking user's question-shaped change request is not a query** (`references/review-feedback.md`, *What may be auto-fixed*, owns the test): it is repaired, and its reply says what was done and anything learned, the one reply longer than step 5's line. It answers only the invoking user, who asked: a held one, in a thread a third party is in, says only what changed.

### A comment can want both

One comment can ask for a diff **and** for prose: *"add the null guard, and say why the shared helper is unsuitable here."* It gets both classifications and both treatments, each half handled exactly as it is on its own:

| Mode | The change | The question |
| --- | --- | --- |
| Attended | fixed and pushed, with the reply below | not answered in the thread; the question item goes to the person, in this session's output |
| Unattended | fixed and pushed, with the reply below | not answered in the thread; returned as a `NEEDS_USER` item |
| Classify-only | not made: a deferred-repair item | a question item, the second of two entries for the one thread; nothing is posted at all |

**No mode resolves the thread**, and the pushed fix never stands in for the answer. Read as a change only, the thread would be resolved and the merge gate would call the review clean over an unanswered question; read as a question only, a fix the pass could make would be left undone.

Where the fix was pushed:

- **Only bots in the thread**: the work-done reply is posted (step 5). It reports what changed and is never written as though it answered the question.
- **A person in the thread**: no reply is posted, composed or handed over. Return an entry *fix pushed — thread left for you (it also asks a question)* with the thread URL and fix SHA, beside the question item; the supervising run records it and its final report lists it.

### A comment that wants nothing

"Thanks, this looks good", "nice catch", "agreed": an acknowledgement asks for neither a diff nor an answer. It is **no-action**: not repairable, and **not `NEEDS_USER`**. Reply to nothing, resolve nothing, escalate nothing. Escalated, it would hold the merge gate with nothing able to clear it, since `settle-outstanding-decisions` cannot qualify it.

**So is a comment addressed to someone else that asks nothing of this PR's code**: "@colleague do you know whether…?", directed by mention to an account other than the run and the invoking user. A mention that also asks for a change ("@sam FYI this should use X") is a change request, classified as any other.

**Return no-action threads explicitly, one entry each**, with no draft. The entry is what marks the thread handled: omitted, it comes back on every supervision cycle without bound.

## Output

After completing all steps, report every supplied thread, none silently dropped, each item as its own entry:

- which comments were resolved, and the commit SHA(s) applied;
- every reply posted, with its write id and whether its text was approved, and whether its thread was resolved;
- **every held-reply item** (*Replies held for the owner*); attended, this output is the hand-over;
- every *fix pushed — thread left for you (it also asks a question)* entry (*A comment can want both*);
- **every `NEEDS_USER` item, one entry each — items, not threads**, in every mode, attended included, since attended this output is the delivery:
  - a **question item**: every field of *What a question item must contain*, in order and labelled as it says, with the root author. A count, a summary, or four of the five is not this entry;
  - a **deferred-repair item**: the thread's `html_url`, the change it asks for, and **no draft**. Never omitted: an unrecorded one is dispatched again on every cycle;
- every follow-up filed or linked for a deferred finding;
- **every no-action thread**, one entry each: its `html_url` and why it wants nothing;
- every thread whose fix is missing from the pushed head (step 5), or whose thread id could not be resolved (step 6);
- **for each claim about existing code carried in a reply, a draft or a commit message, the artifact read to settle it**, or that it went out marked unverified, with what would settle it. The reply never carries that trail, so this is its only record.
