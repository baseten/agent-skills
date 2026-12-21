---
name: resolve-pr-comment
description: Apply an appropriate fix as a new commit per thread on the PR, push it, reply to the original review comment with the commit SHA, and resolve the conversation thread in GitHub — where a person is in the thread, posting nothing and handing the reply, with the thread's link, to the owner to post and resolve.
---

# Resolve PR Comment(s)

You're helping resolve one or more GitHub PR review comments by applying the
appropriate fix, committing and pushing it, replying to each comment with the
commit SHA, and resolving each conversation thread — or, where a person is in
the thread, posting nothing there and handing that reply to the owner to post
and resolve (*Replies held for the owner*).

Determine `owner/repo` from the current git remote (`git remote get-url
origin`) rather than assuming a fixed repo.

Replies and thread resolutions are authored writes, so they follow the
posting-identity rule stated once in `references/posting-identity.md`: post as the distinct agent identity where the calling workflow
has established one, and as the invoking user where it has not — the common
case, and what the local `gh` path below always does, since it runs on the
user's own credential.

They follow the **authored write form** rule stated once beside it
(`references/authored-write-form.md`) for the same reason: every
reply is short, and one this run did not get the invoking person's approval of,
word for word, adds the attribution footer where its transport does not.
Apply both from there rather than restating them; step 5 carries only what they
mean for a reply.

## Task

Resolve PR comment(s): $ARGUMENTS

The argument should be a PR number/URL, one or more review comment URLs, or a
combination. If only a PR number/URL is given with no specific comments
called out, ask which comment(s) to target before proceeding.

## Workflow

### 1. Gather context

In a remote/web session (no `gh` CLI access), use the GitHub MCP tools — and
read each author's type as *Replies held for the owner* requires, which a bare
login from them does not supply:

- `mcp__github__pull_request_read` (method `get`) for PR metadata
- `mcp__github__pull_request_read` (method `get_review_comments`) for review
  threads — returns thread IDs (for resolving) and comment bodies/paths/lines

In a local session with `gh` CLI available:

```bash
gh pr view <PR> --repo <owner>/<repo> --json number,title,headRefName,url,comments
gh api repos/<owner>/<repo>/pulls/<PR>/comments

# Review threads are GraphQL-only - `reviewThreads` is not a `gh pr view`
# field, and asking for it fails the whole command. This is also the only
# source of a thread's resolvable id, which step 6 needs.
#
# Paginate it. A fixed `first:` silently truncates, and the failure is the bad
# kind: the reply in step 5 posts, then step 6 cannot find the thread it
# belongs to. `--paginate` needs both an `$endCursor` variable and a
# `pageInfo` selection to walk the connection. It advances that one variable by
# name and nothing else, so a nested connection cannot be paged in the same
# request - `comments` is capped at its first page here, and the follow-up
# below is what covers a thread longer than that.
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

If specific comment IDs or URLs were provided, fetch those directly. Read the
referenced files at the relevant lines to understand what each comment is
asking for.

### 2. One commit per thread

**Each thread's fix is its own commit, whatever its size**, so each reply names
a SHA that holds that thread's change and nothing else — a reply held for the
owner (*Replies held for the owner*) is posted by them over the commit it names,
and a shared commit would have them post a reply over someone else's change. Three typo threads are three commits. A user's explicit instruction
("one commit", "separate commits") wins over this default.

**A thread whose requested change is already on the head is not fixed again**,
in any mode and whatever the budget — a re-dispatch after a restart lost the
run's record is the usual case. It gets no commit, and it is never a deferred
repair or a `NEEDS_USER` item for that change: the work is done. Step 5 decides
its reply, naming the commit that made the change. A thread back on a newer
comment has that comment classified (*Replies held for the owner*) — alongside
any open reserved question, never instead of it, whoever wrote it
(`references/review-feedback.md`, *Held replies*).

State the commit plan before touching any files.

### 3. Apply the fix(es)

**Where the requested change is a test, or adds one, run the checklist in `references/a-passing-test-is-not-a-verified-fix.md` against it, the time rule included**. A reviewer asking for a regression test is asking for one that would have caught the defect, and a test written in the same pass as its fix satisfies fail-first trivially.

**Skipped entirely on a classify-only invocation** (below), along with steps 4-6. **A thread deferred under `review-defer-severity` is not fixed here** — *Findings deferred to a follow-up* (below) is its whole handling, step 6 included.

- Make the minimal change needed to address each comment.
- **Where the comment is about what a value means or when it becomes true** —
  not about how one surface presents it — **the other readers whose behaviour
  that changes are part of the comment.** Follow the value through its call
  sites and anything derived from it (a prop, a memo, a cache) to where it is
  rendered or gates an action, fix at the definition where you can, and ask
  what a user can still do that the value was meant to prevent. Only readers
  the fix changes; other findings stay out (NOTES).
- Do not refactor, clean up, or change anything not mentioned in the comment —
  those readers count as mentioned.
- Check this repo's contribution doc (`CLAUDE.md`/`AGENTS.md`) for pre-commit
  checks (typecheck, lint, format, test, or equivalent) and run/fix them
  before committing. **Where lint rejects the same fix twice, redesign the fix
  rather than suppress the rule**; where the requested behaviour cannot be had
  without the suppression, revert what you tried for that comment, leave it
  unfixed, and treat it as a query needing the owner's choice (*Handling
  queries*) — keep the behaviour and suppress the named rule, or drop the
  behaviour. A suppression the reviewer asked for is the one exception.

### 4. Commit and push

Per thread:

```bash
git add <files>
git commit -m "<concise description of what was fixed>"
```

then push once, `git push -u origin <branch>`, after every thread's commit is made and step 3's checks have run; **no reply naming a SHA is posted before that push** (step 5), so the SHA resolves. Under a repair pass it is the pass's one push: a base refresh the pass supplied is made just before it by the PR's `branch-update` the pass passes — a rebase of the pass's head pushed with `--force-with-lease=<branch>:<the head the pass started from>`, the replies naming the rebased SHAs (a rebase that would drop a commit the pass made is not made: the refresh goes back unmade), or a merge where the value passed is `merge`, the integration PR's head always a merge — and step 3's checks run again on the result — where the refresh alone turns them red it is undone and handed back unmade. **Where the checks are still red at the end, the push still happens under a repair pass and no reply or resolution follows** (steps 5-6): the pass returns `FAILED` (`repair-pr`, *Recovery / checkpointing*). **Under a repair pass that supplied repair trailers** (`repair-pr`, *Recovery / checkpointing*), **every commit this skill makes carries them unchanged**, and the `[skip ci]` token where the pass supplied it — each per-thread commit, and a single commit where the user asked for one — beside any the repository requires.

Commit messages should describe the
fix, not reference the review comment ("Fix off-by-one in pagination", not
"Address PR comment"). **A commit message that asserts something about existing
code needs the same read behind it as a reply does**
(`references/establish-do-not-assume.md`, *You are about to assert it*) — a
message is a durable claim nobody re-reads later, and a wrong one about why a
change is safe outlives every thread on the PR.

After pushing, capture the SHA(s):

```bash
git rev-parse --short HEAD   # or HEAD~1, HEAD~2 as needed
```

### 5. Reply to each comment

**Re-read each thread immediately before posting its reply, and again before
resolving it** (step 6): a comment by anyone but this workflow that the deciding
read did not see re-decides the thread's row from that read, and a person found
there holds the reply and the resolution (*Replies held for the owner*).

**Every SHA of this repository a reply names is on the pushed head, read from
the remote after the push** — checked before the reply is posted, and before a
held reply is handed over; another repository's commit, written *owner/repo@sha*,
is not this branch's and is not checked here: `git fetch origin <branch>`, then `git merge-base --is-ancestor <sha>
origin/<branch>` for each. A rebase or base refresh rewrites SHAs, so one captured
before it can name a commit the branch no longer holds. **One that fails is
corrected before anything goes out**, to the commit on `origin/<branch>` carrying
the same change — the one whose `git show <commit> | git patch-id --stable`
matches the old SHA's; where none does, no reply is posted for that thread and it is
reported as its fix missing from the pushed head — **a held reply is still handed
over**, marked as `references/review-feedback.md`, *Held replies*, says.

In a remote/web session, use `mcp__github__add_reply_to_pull_request_comment`
with the resolved `owner`/`repo`, `pullNumber`, `commentId`, and a `body`
referencing the commit SHA, bare (`references/authored-write-form.md`), and
what changed, e.g.:

> Fixed in \<sha\> — \<short description of the fix\>.
>
> \<attribution footer\>

In a local session with `gh` CLI:

```bash
gh api repos/<owner>/<repo>/pulls/<PR>/comments/<comment_id>/replies \
  --method POST \
  --field body="Fixed in <sha> — <short description of the fix>.

<attribution footer>"
```

Each reply names its thread's own commit (step 2); where the user asked for
one commit, each names that one. **Record the write id of every reply this skill
posts**, on every path, and return them all (*Output*): they are how the run
later tells its own replies from the invoking user's comments
(`references/posting-identity.md`, *The invoking user's account*).

**Whether it is posted at all is decided below** (*Replies held for the owner*), and
the templates here are the text either way.

**That one line is the whole reply.** The reviewer wants to know the comment was
acted on and where to look; the diff is the explanation and the thread already
holds the request. Do not restate the comment back, justify the approach, or
narrate what else was considered. The one addition is how step 3 found a
value's readers, where it walked them — "readers: followed `isStale` through
its call sites and the props and memos derived from it to what each renders or
gates; not followed past the `alerts` package" — because a stated method, with
where it stopped, is something a reviewer can attack, where a bare result only
invites agreement.

**A reply nobody approved word for word adds the footer**
(`references/authored-write-form.md`). Unattended
and classify-only nobody did, so the replies those modes post carry it. Attended,
approval exists only where the person was actually shown the reply and confirmed or edited
it — invoking the skill is not that, and neither is being in the session. A held
reply never reaches this question: no run posts it, and the owner posts it as
themselves. The placeholder in the templates above is where it goes.
**Approval is recorded, never read off the footer**: the reply's write id with its
outcome (*Output*).

**Where a reply does say something about the codebase, read it first.** The one-line form above rarely leaves room for a claim, and the escalation drafts and question items this skill composes do. Any assertion about what some other part of the codebase does needs a read behind it before it is posted, never a recollection (`references/establish-do-not-assume.md`, *You are about to assert it*) — a reply asserting a blast radius from memory was wrong about it, and four greps would have settled it in minutes.

**A reply reports work done and never answers a query.** Where the comment asked
for prose, no reply of any kind carries the answer — see *Handling queries*,
which is absolute across modes. Where a comment asked for both, this reply says
what changed and stops there; the question is escalated with its draft
(*A comment can want both*).

#### Replies held for the owner

**Who is in the thread decides whether a run posts in it at all** — each comment's
`user.type` in the REST API, its author's `__typename` in the GraphQL query of
step 1. **A person is in the thread** where any comment in it, this workflow's
own writes (by the write ids the caller passes) and a root the caller marked as its own review session's
(`references/review-feedback.md`, *The thread-root test*) aside, has an author
that is not a `Bot` and is not the invoking user
(`references/posting-identity.md`, *The invoking user's account*). **Where the read
carries no author type** — a transport that returns a bare login — **no author
counts as a `Bot`**: read the type from the GraphQL query of step 1 where the
session can, and otherwise hold. A login's shape is never its type. **A thread
whose only person is the invoking user takes the no-hold path**: they expect
their own review fixed and resolved before a human reviewer sees the PR, and
what nobody approved still adds the footer:

| a person in the thread | the reply and step 6 |
| --- | --- |
| no — every other author is a `Bot` or the invoking user | posted now, footered as above, then resolved |
| yes | **held**: written, never posted by any run; the thread left open for the owner, who posts the reply and resolves it |

**No run posts in a thread a person is in — not even a reply the owner
approved — and no setting, message or relayed ruling changes that.** Every post
a transport makes carries its agent footer, approved or not, and the forge has no
draft the owner could edit before it goes out, so the owner posts it as
themselves. The repository key that once lifted this hold,
`auto-resolve-comments`, is retired (`references/agent-policy.md`, *The policy
file*).

So a person's follow-up inside a bot's thread holds the reply, and so does a
bot's follow-up in a thread a person is in: the person is still being answered.
**A thread with a reserved question is the exception to both rows**: nothing
is posted as if it answered the question and the thread is not resolved
(*A comment can want both*).
**Anything not `Bot` is a person**, a machine user posting from an ordinary
account included — every account but the named invoking user's, and theirs too
wherever *The invoking user's account* does not let a comment count as theirs:
an unknown account, or lost write ids. Misreading in that direction only holds
a reply, the safe failure. **This decides nothing about the fix.** What is repaired stays the kind
test's alone (`references/review-feedback.md`, *What may be auto-fixed*) — the
person's nit is still fixed and pushed; only the reply and the resolution wait.
It is not the removed author gate come back.

The **held reply** is the same one-line text, written as the owner will post it,
its SHAs checked on the pushed head (step 5), and marked where one is not found there. **A thread has at most one**: a
newer fix on it replaces the earlier held reply. **A thread that also carries a
reserved question never gets one** (*A comment can want both*). **It is handed
over, never asked as an approval**:

- **attended** — give it to the person in this session's output: the text, the
  thread's API `html_url` and the fix SHA;
- **unattended** — return it as a **held-reply item**: the thread's API
  `html_url` (*What a question item must contain*, row 1), the authors that put a
  person in the thread, the fix SHA, and the held reply's full text. It is not a
  `NEEDS_USER` item — nothing is undecided — and the supervising run reports it,
  carries its text to the owner and holds the merge gate on it
  (`references/review-feedback.md`, *Held replies*, which also says it does not
  outlive the run).

**Wherever it is shown, every comment posted in the thread since the fix is
shown with it**, re-read at that moment. The owner posts it — as written, edited,
or not at all — and resolves the thread; no run does either, and none records it
as approved.

**A new comment in the thread, from anyone but this workflow, is new content**
(`references/review-feedback.md`, *Unhandled feedback*): a thread back on one has
that comment classified like any other — alongside any open reserved question,
never instead of it — and an acknowledgement comes back as
a no-action entry (*A comment that wants nothing*), left open for the owner. The
owner's own post of the held text is such a comment, and wants nothing.

**The already-on-head case** (step 2) is decided by the table above, so a thread
a person is in holds its reply again (*Classify-only invocations*, last row, for
that mode).

### 6. Resolve the conversation thread

**Resolve only a thread whose reply step 5 posted**, or a deferred finding's whose `Deferred to` reply posted (*Findings deferred to a follow-up*) — never one whose reply is
held, which is the owner's to resolve. If a reply was posted and the session died
before the resolve, the thread stays open for the owner — acceptable, and listed
nowhere, since the run that would list it is gone.

In a remote/web session, use `mcp__github__resolve_review_thread` with the
resolved `owner`/`repo` and the `threadId` (node ID) from step 1's
`get_review_comments` output.

In a local session with `gh` CLI:

```bash
gh api graphql -f query='
  mutation {
    resolveReviewThread(input: { threadId: "<THREAD_NODE_ID>" }) {
      thread { isResolved }
    }
  }
'
```

The `threadId` is the thread's `id` from the GraphQL query in step 1 — a node
id like `PRRT_kwDO…`, not a number. **A thread has no `databaseId`**; asking for
one fails the whole query. Match instead on the nested
`comments.nodes[].databaseId`, which is the numeric id of the comment you
replied to.

**If no thread matched and any thread reported `hasNextPage` on its comments**,
the target may be beyond that thread's first page. Page that one thread on its
own, where `$endCursor` is free to address the connection you care about:

```bash
gh api graphql --paginate -f query='
query($endCursor: String) {
  node(id: "<THREAD_NODE_ID>") {
    ... on PullRequestReviewThread {
      comments(first: 100, after: $endCursor) {
        pageInfo { hasNextPage endCursor }
        nodes { databaseId author { login } body url }
      }
    }
  }
}'
```

Run it for each thread whose `hasNextPage` was true, newest threads first, and
stop at the first match. A thread with over 100 comments is rare enough that
this is a fallback rather than the normal path — which is why the first query
reports `totalCount` and `hasNextPage` instead of pretending to page.

If a match is not found, **do not resolve anything** (`references/absence-is-not-a-verdict.md`: a lookup that returned nothing is evidence about the lookup) — say the thread id could
not be resolved for that comment and stop. A wrong thread resolved is worse than
one left open, and the likeliest cause is a truncated read rather than a missing
thread.

That query's `comments.nodes[].url` is also where a thread's URL comes from,
which *What a question item must contain* requires to be the API's own value
passed through verbatim rather than assembled.

## Unattended callers

`repair-pr` and the orchestrators invoke this skill with nobody watching. A
caller states that by passing an unattended context; treat a caller that
supplies a thread set it selected itself, rather than a human naming comments,
as unattended.

Unattended, the classification in *Handling queries* below runs and reaches the
same verdicts it reaches attended — **the prose branch is `NEEDS_USER` in every
mode, so this section overrides nothing about it.** A held reply comes back as its
item (step 5). What is otherwise unattended-specific
is only where the result goes: nobody is in the session to hand it to, so every
`NEEDS_USER` item is returned to the caller **carrying exactly what
*What a question item must contain* requires**, and the thread is left open. That
section owns the fields; this one does not restate them, because a second list is
where one of them gets quietly dropped.

**Do not reply substantively on any path, here or elsewhere.** A reply the run
composes on its own authority is an answer nobody authorised: the question was
addressed to a person, and it will be read as that person's position however it
is signed. Unattended there is also nobody to notice — but that is what makes
the failure loud here, not what makes it a failure.

### Classify-only invocations

A caller may invoke this skill to **classify and draft only**. It says so by
passing a classify-only context — where the caller is `repair-pr`, it passes one
whenever its remaining repair budget is zero.

In that mode **steps 3-6 of the workflow do not run**: make no correction, run
no verification, commit nothing, push nothing, reply to nothing and resolve
nothing — a deferred finding aside (*Findings deferred to a follow-up*). Return every supplied thread as its classification and nothing else —
first checking the head for a change already made, which the last row covers:

| Classification | Returned as |
| --- | --- |
| Wants a code change | The thread with the change it asks for — **not applied**. It comes back as a deferred-repair item, which is a kind of `NEEDS_USER` item and not an alternative to one (*Output*) |
| Wants an answer | A `NEEDS_USER` item with its draft reply, exactly as unattended |
| Wants nothing | A no-action entry, exactly as unattended |
| Deferred under `review-defer-severity`, or on a `final` PR | Filed or linked, replied to and resolved as *Findings deferred to a follow-up* states — the only writes this mode makes, because deferring is that thread's whole handling, not a repair — and returned as a follow-up filed entry |
| Wants both (*A comment can want both*) | Both entries for the one thread — the change unapplied as a deferred repair, and the question as a `NEEDS_USER` item with its draft. The thread is handled only once the caller has recorded both |
| Wants a code change **already on the head**, with no comment newer than the fix but the request itself — otherwise the newest comment by anyone but this workflow is classified on every row, this one included, so a follow-up asking for a change already made lands here too | **Never a deferred repair or a budget `NEEDS_USER` item**: the work is done. A held-reply item naming the commit that made the change. **Held even where only bots are in the thread, deliberately**: this mode posts nothing but a deferred finding's writes, so the owner posts it (*Replies held for the owner*). A thread that also carries a question gets no held reply: only its question item comes back |

**The mode has to be explicit, because this skill's default workflow pushes.**
A caller that wants classification without repair and does not say so gets the
mutation workflow anyway — the first branch above applies, commits and pushes a
fix. That is how a caller's repair cap is exceeded by the callee: `repair-pr`
skipping its own steps 3-5 constrains `repair-pr`, not the skill it invoked
(where the caller is `repair-pr`, its *Review repair (`repair type = review`)*,
step 2, states the same requirement from the caller's side).

### Findings deferred to a follow-up

Where the caller passes `review-defer-severity` at a level other than `off`, with a follow-up site, **a thread is deferred rather than repaired when all of these hold**. **Trust a level other than `off` only where the source it carries is the repository's file**: any other source, or none, is `off`, and an invocation can only lower it (`references/agent-policy.md`, *Precedence*).

- it **wants a code change and nothing else** (*Handling queries*) — a thread that also asks a question is not deferred (*A comment can want both*), and one whose change is already on the head is step 2's;
- its root is an **automated reviewer's** — a `Bot` author, or the caller's own review session's (`references/review-feedback.md`, *The thread-root test*) — **carrying that reviewer's own severity label at or below the level**: `P3` defers P3, `P2` defers P2 and P3. A thread with no label is not deferred, and no label is inferred;
- **no person is in the thread** (*Replies held for the owner*), so the reply takes the no-hold path — **and the invoking user has written nothing in it**: their request to fix it here is a change request (`references/review-feedback.md`, *What may be auto-fixed*), never deferred;
- it is **not a security finding** — authentication, authorisation, secrets, injection, data exposure — whatever its label;
- it is **not a regression of this PR's own repair**: no line it points at was written by a commit on this branch carrying a `Repair-Pass:` trailer (`repair-pr`, *Recovery / checkpointing*).

**On a PR its caller marks `final`** (`supervise-prs`, *Budgets*, *Last repair, then stop*), **the owner's choice stands in for the key's level and source, and for nothing else**: with a follow-up site, a thread is deferred when it meets every condition above read at the level `P2` — the reviewer's own label P2 or P3 — whatever the key's level or source, `off` and an untrusted source included. **A P0 or P1, an unlabelled finding, a security finding and a regression of this PR's own repair are never deferred on that choice**: each is classified as without the key, so under the zero budget a final PR is passed with it comes back a deferred repair, its thread open (*Classify-only invocations*).

A deferred thread is handled in this order, with no commit, no push and no cycle:

1. **linked, not filed again**, where the caller's follow-ups already hold one for the same reviewer's finding at the same location — a re-raise on a newer head;
2. otherwise **one follow-up issue is filed as a sub-issue of the follow-up site**, in its tracker — never as a blocker of anything: a one-line title, and a body carrying the finding verbatim, the thread URL, the PR and the severity — an unattended write, footered (`references/authored-write-form.md`). Filing it is the repository's own authority, given by the key, or on a `final` PR the owner's, for a finding at P2 or lower; no other run step opens a tracker issue;
3. **the reply** `Deferred to <issue URL> — <severity>.`, footered, posted once the issue exists;
4. **resolved** (step 6).

**Where the issue cannot be written** — no transport to that tracker, or a refused write — the thread is not deferred: it is classified as without the key, and the failure returned. Return each deferred thread as a **follow-up filed** entry: its `html_url`, the issue URL, filed or linked, and the severity.

### What a question item must contain

**The reason the answer is not posted is so that a person can post it. That makes
the item's job to be actionable without hunting**, and an item they have to
reconstruct from a thread URL defeats the whole rule. Every `NEEDS_USER`
**question item** carries exactly these five things, in this order:

| # | field | rule |
| --- | --- | --- |
| 1 | **the thread's `html_url`** | **as returned by the API, verbatim — never a hand-built anchor.** A review-comment thread and a PR-level comment use different fragment forms, so a URL assembled from a PR number and a comment id silently resolves to the wrong place, or to the top of the PR, and the failure is invisible from here: the link works, it just does not land on the thread. Take the field the API gave you (`html_url` on the comment from `get_review_comments`, or the `gh api` equivalent) and pass it through unchanged. Not sure a URL came from the API → it did not; re-read the thread |
| 2 | **the ask, quoted** | the reviewer's own words, **at most 2 lines**, trimmed with an ellipsis rather than paraphrased. A paraphrase is where the question quietly becomes the one the pass found easier to answer |
| 3 | **the recommended reply — and it is paste-ready only for one of the two draft kinds** | **An answerable-from-work draft** is paste-ready: one line where the answer fits in one, written as the person would post it rather than as a report to them — no "the reviewer asks whether…" preamble, no meta-commentary. **A decision-only draft is not**, and must not be presented as though it were: it lists the options and their costs and deliberately makes no pick (*The draft reply*), so pasting it into the thread posts a non-answer over a question still undecided. Label it **`decision — not for posting`** and say what the person's next step is: decide, then answer in their own words, or route it to `settle-outstanding-decisions`, which asks the underlying options and records the one chosen (*Handling queries*). Neither kind is a write the run posts — they author whatever they post |
| 4 | **the SHA of any code change made for this thread, or `none`** | explicitly `none` where nothing was pushed; where the thread already has a fix on the head from an earlier pass, that fix's SHA. A blank field reads as "not recorded" and sends the person to the diff to check; on a mixed thread (*A comment can want both*) this is where the pushed fix is named, which is the only place the two halves of that thread meet |
| 5 | **why it was not posted** | one clause — *needs your intent*, *product decision*, *only you can confirm the constraint*. Not a restatement of the rule; the person knows the rule, they need to know which of its branches this thread is |

**A thread URL anywhere in this skill's output obeys row 1**, not only in a
question item: a no-action entry and a deferred-repair item name the same thread
and are read by the same person. Row 1 is what "thread URL" means here.

**Where the session has a notification channel, notify as well as record.** The
record is the durable half and the notification is not: **a subscription dies
with the session that armed it**, so a person may never see the notification, and
nothing may depend on their having seen it. The item is complete when it is
recorded; the notification is a courtesy that shortens the wait. Never post the
notification into the thread — that is the reply this whole section exists to
withhold.

### The draft reply

Escalating a question without the work of answering it wastes what this pass
already knows. You read the thread and the code around it; the owner would start
from nothing. So the recommended reply above is a draft the owner can send,
edit, or throw away — **never posted by this skill, on any path.** It is
material for a person, not a pending write.

What the draft contains depends on which kind of question it is, and the two
must not be blurred:

| Question | Draft |
| --- | --- |
| **Answerable from the work** — "why this approach", "does this handle X", "where is this covered" | The actual answer, with the evidence: the file and line, the constraint that forced the choice, the test that covers the case. State it as a claim the owner can check, not as a hedge |
| **A decision only the owner can make** — which behaviour is wanted, whether to accept a tradeoff, product intent | The options and what each costs, and **no pick**. A draft that quietly chooses is the autonomous answer this section exists to prevent, wearing a different hat |

Mark every assumption inline, in the draft itself rather than in a preamble the
owner skips — write `[assumes the retry budget is per-request, not per-batch]`
where the claim sits. The draft will be read quickly and may be pasted; an
assumption noted anywhere else is an assumption nobody read. Where the thread
cannot be answered without information the pass does not have, say what is
missing instead of writing around it — that is a useful draft, and a confident
one built on a gap is not.

Keep it to what the thread asks. A draft that reopens the design is a new
review round, not a reply.

**The draft is not a write the run posts, so the footer rule does not reach
it.** The person who posts it authors it, as themselves, which is the point of
handing it over (`references/authored-write-form.md`). **That is about the
draft, and it stops there.**

**It does not carry over to the write that later contains the answer.** Where a
workflow posts a drafted answer — `settle-outstanding-decisions`,
*Recording the ruling* — the write is the **ruling comment**, not the draft, and
that comment also carries the question as asked, a dated owner-ruling marker and
what the ruling confirms, none of which the owner has necessarily read. Whether
it was approved is decided there, of the complete comment, and approving the
answer inside a record settles nothing about the record around it. Do not read
this section as promising otherwise.

`references/review-feedback.md`, *What may be auto-fixed*, owns the rule
that separates the two kinds. Apply it from there rather than inventing a
second test. Its short form: a thread asking for a code change this pass can
make and verify is repairable, whoever wrote it; a thread needing intent,
design, rationale, or a decision is `NEEDS_USER`. Author identity decides
nothing — a human's one-line nit is repaired, an automated reviewer's
architecture question is escalated.

Attended — a person invoked this skill and named the comments — **the draft goes
to them, in this session's output, and still not to the thread.** What they can
do with it **depends on which kind it is**, and telling them otherwise is how a
question ends up looking handled while still being open:

- an **answerable-from-work** draft they send, edit first, or throw away —
  posting it as themselves is the point, because then the reviewer is reading an
  answer its author stands behind;
- a **decision-only** draft is not theirs to send at all, because it answers
  nothing: it is the options and their costs with no pick. Their next step is to
  decide. Then they answer in their own words, or hand the thread to
  `settle-outstanding-decisions`, which is built for exactly this — it asks the
  underlying options and records the one chosen, and *"approve the draft" would
  record a ruling that chose nothing* (that skill, *What qualifies as an
  outstanding decision*). Their presence
makes handing it over cheap and does not license posting: what a reviewer reads
is the posted reply, not the correction that followed it, and by the time they
could correct it the answer is already in their voice on a public thread.

## Handling ambiguity

- If a comment is vague or has multiple valid interpretations, ask before
  making any code changes.
- If the fix requires understanding broader context (e.g., a refactor or
  design decision), summarize the options and let the user decide.
- Never resolve a thread without also applying a code fix — a reply alone is
  not enough.

## Handling queries

If a comment's correct response is prose rather than a diff — asking for
clarification, rationale, or intent — **it is `NEEDS_USER` in every mode, and
this skill posts no answer to it.** Classify it, write the draft (*The draft
reply*), leave the thread open and unresolved, and hand the draft to whoever is
waiting on this pass: the person who invoked it attended, the caller as a
`NEEDS_USER` item unattended. **A thread that ends without a code change is never
closed out by prose from this skill** — the only outcomes it has are a pushed fix,
an escalation, or no-action.

The reason is authority, not disclosure. The reviewer asked a **person**, and
nobody authorised this pass to answer for them — so the reply would be read as
that person's position whatever signs it. **A footer would not
license it** (`references/authored-write-form.md`): a marker that an agent
wrote an answer says nothing about whose position it is, and a reader who
accepts a footered reply as the owner's position has read it correctly, because
it is posted in a thread addressed to them. Disclosure would be the whole story only
if the defect were the reviewer's confusion; the defect is that the position is
not the run's to state. Handing over the draft costs one paste and keeps the
answer attributable to whoever actually stands behind it.

**One path posts an answer this skill drafted, and it is not this skill**:
`settle-outstanding-decisions` posts the approved or edited text after the
owner has read it, marked as their ruling — and only in a thread no person is in;
where one is, it hands the ruling to the owner to post (*Replies held for the
owner*). That is the negation this rule is written on — not that the answer never
reaches the thread, but that it never reaches it on this pass's authority.

**The invoking user's question-shaped change request is not this branch**
(`references/review-feedback.md`, *What may be auto-fixed*, owns the test): it is
repaired, and its reply — posted or held by *Replies held for the owner* — says
what was done and anything learned, the one reply longer than step 5's line.
It answers only the invoking user, who asked; a held reply, in a thread a third
party is in, says only what changed.

**An acknowledgement is not this branch.** "Thanks, this looks good" asks for no
prose either, so it is **no-action** and never `NEEDS_USER` (*A comment that
wants nothing*). Listing it here would make it a `NEEDS_USER` item, since that is
what this branch now returns in every mode — and an acknowledgement escalated
that way cannot be qualified by `settle-outstanding-decisions`, so it would hold
the merge gate with nothing able to clear it.

### A comment can want both

One comment can ask for a diff **and** for prose — *"add the null guard, and say
why the shared helper is unsuitable here."* It is not a third thing to classify;
it is both classifications at once, and it gets both treatments. **This section
adds a case to the classification and no exception to any mode rule** — each half
is handled exactly as that half is handled on its own, which is what keeps this
from contradicting the modes above:

- the **change** is repaired wherever a change request is repaired, and is
  therefore *not* repaired under a classify-only invocation, where it comes back
  as a deferred repair instead (*Classify-only invocations*);
- the **prose** is a query like any other, so **no mode answers it in the
  thread** (*Handling queries*). What the mode decides is only who receives the
  draft, and whether there is a fix to report alongside it:

| Mode | The prose half |
| --- | --- |
| Classify-only | A question item with its draft, returned alongside the deferred repair as the second of two entries for the one thread. Nothing is posted at all |
| Attended | Not answered in the thread. The draft goes to the person who invoked this skill, in this session's output; an answerable-from-work draft they may post as themselves, a decision-only one they decide first (*Handling queries*). The fix is pushed and reported as the fix |
| Unattended (*Unattended callers*) | Not answered in the thread. Return the question as a `NEEDS_USER` item with its draft, and reply only to report what changed — a statement about work done, never written as though it answered the question — and only where just bots are in the thread; where a person is, no reply is posted or held (below) |

**Attended is not an exception here, and this section does not make one**: a
person being present makes handing the draft over cheap, not posting it safe
(*Handling queries*). The half-fix instinct — the same comment asked for a diff,
so surely the prose can go back with it — is exactly the case the query rule
covers, since what a reviewer reads is one thread with one voice in it.

**No mode resolves the thread.** Attended, resolution of a query thread is the
user's; unattended, the thread is reserved and a reserved thread is never
resolved; classify-only resolves nothing but a deferred finding, which a mixed comment never is. So a mixed comment never closes
on a pushed fix, whichever mode handled it.

**Where a person is in it, no reply is held for it at all** — none composed,
none handed over (*Replies held for the owner*). The fix is pushed, the question takes
the `NEEDS_USER` route, and the thread stays open for the owner. Return an entry
*fix pushed — thread left for you (it also asks a question)* with the thread URL
and fix SHA, which the supervising run records and its final report lists. **Where only bots are in it**, the work-done reply is posted as on any bot
thread; the question still keeps the thread open.

Forcing it into one classification fails in a different way each direction, and
the repairable direction fails silently:

| Read as | What happens |
| --- | --- |
| Repairable only | The fix lands and the thread is resolved with the rationale unanswered — and a resolved thread is not a reserved one, so the merge gate reads the review as clean over a question nobody answered. This is the outcome the reserved-thread rule exists to prevent, reached through the fix rather than around it |
| `NEEDS_USER` only | A fix the pass could have made and verified is left undone, waiting on a person who was only ever asked for prose |

The resolution rule is what makes this safe, and it is unchanged: a thread is
never resolved without an applied fix or a filed follow-up, **and a reserved thread is never resolved
at all.** A mixed thread meets the first and fails the second, so unattended the
fix is pushed and the thread stays open for the owner.

**Judge that by what the comment asks for, not by whether it is phrased as a
question.** "Could you add a null check here?" is a change request wearing a
question mark: it is repairable, and routing it here on its punctuation would
reserve a straightforward fix and hold the merge gate shut over it. Conversely a
comment with no question mark at all ("I don't follow why this needs a second
pass") wants prose. The kind test is the intent (`references/review-feedback.md`,
*What may be auto-fixed*).

**No mode posts that reply** — the thread comes back as a `NEEDS_USER` item with
its draft, to the caller unattended and to the invoking person attended (see
*Handling queries*). Either way the thread stays open: a question is never
resolved by this skill.

### A comment that wants nothing

Prose is not the same as a request. "Thanks, this looks good", "nice catch",
"agreed" — an acknowledgement asks for neither a diff nor an answer, so it is
**no-action**: not repairable, and **not `NEEDS_USER`**. Return it as no-action,
reply to nothing, resolve nothing, escalate nothing. **So is a comment addressed
to someone else that asks nothing of this PR's code** — "@colleague do you know
whether…?", directed by mention to an account other than the run and the
invoking user: it asks nothing of either, and it is handled, not unhandled
feedback. A mention that also asks for a change ("@sam FYI this should use X")
is a change request, classified as any other.

Escalating one is a trap rather than a harmless over-report. It is neither an
answerable-from-work question nor a choice only the owner can make, so
`settle-outstanding-decisions` cannot qualify it under its bar — the item is
declined, the thread stays reserved, and it holds the merge gate with nothing
able to clear it. A three-way split is what avoids that: **a diff, an answer, or
nothing at all** — three things a comment can want, not three boxes it must
choose between. One comment can want the first two together (*A comment can want
both*); what none of them can be is silently dropped.

**Return no-action threads to the caller explicitly, one entry each.** Silence
is not the same as no-action: an unattended caller's predicate re-groups any
thread it has not recorded as handled, so a no-action thread the pass simply
omitted comes back on the next supervision cycle, is classified again, and —
because a classify-only pass consumes no cycle — loops without bound. The entry
is what marks it handled. It carries no draft and asks nothing of the owner; it
exists so the caller can record that this thread needs no one.

## Output

After completing all steps, summarize:

- Which comments were resolved
- The commit SHA(s) applied
- Confirmation that replies were posted and threads marked resolved, or which
  were held, with **the write id of every reply posted** (step 5)
- **Every held-reply item**, one entry each, carrying what *Replies held for
  the owner* lists — attended, this output is the hand-over; and every thread a
  person is in that also asks a question as *fix pushed — thread left for you (it
  also asks a question)*, with its fix SHA
- **For each claim about existing code carried in a reply, an escalation draft or
  a commit message, the artifact read to settle it** — or that it went out marked
  unverified, with what would settle it. The reply carries the claim and never
  the audit trail, so this output is the only durable record of the read, and
  without it a supervising or later session cannot tell the observation from the
  recollection this exists to prevent
- **Every follow-up filed** for a deferred finding, one entry each (*Findings deferred to a follow-up*)
- **Any thread classified no-action**, one entry each: the thread's API
  `html_url` (*What a question item must contain*, row 1) and why it wants
  nothing. No draft. This is what lets the caller mark it handled so it is not
  re-dispatched forever (see *A comment that wants nothing*)
- **Every `NEEDS_USER` item, one entry each — items, not threads**, and then by
  item kind, because the kinds carry different things and one shape cannot hold
  both:
  - a **question item** carries **every field of *What a question item must
    contain***, in that order, none omitted, and labelled as that list says.
    Report the root author alongside them.
    **A count, a summary, or four of the five is not this entry**: the person
    receiving it posts the reply themselves, and every field they have to go and
    find is a field this pass already had. That holds **in every mode, because
    the prose branch is `NEEDS_USER` in every mode** (*Handling queries*).
    Attended, this output *is* the delivery — the person who invoked the skill is
    the one being handed the item, so an attended run reports it in full exactly
    as an unattended one does rather than treating it as already dealt with;
  - a **deferred-repair item** carries the thread's API `html_url`, the change it
    asks for, and **no draft**
    (see *Classify-only invocations*) — it wants a diff that the budget stopped,
    so there is nothing to answer, and demanding a draft here would leave the
    zero-budget case satisfiable only by fabricating a question-shaped one or
    dropping the item. Dropping it is worse than it looks: the request goes
    unrecorded, the thread is never marked handled, and it is dispatched again on
    every cycle, since a classify-only pass consumes none.

  **Under a classify-only invocation a mixed thread returns two entries** — a
  deferred repair and a question at the one URL (*A comment can want both*) —
  which is why this is keyed by item. With budget remaining the change was
  repaired, so only the question item comes back and the fix is reported as the
  fix.
  None of these were answered or resolved, in any mode, and whoever is waiting on
  the pass needs them individually. Unattended that is the caller: `repair-pr`
  propagates them, the orchestrators hold the merge gate on them, and
  `settle-outstanding-decisions` puts a question to the owner with its draft as
  the context that makes it answerable on the spot — the one path on which a
  drafted answer is ever posted, only after the owner approves it, and only in a
  thread no person is in. Attended
  it is the person reading this output, who posts what they choose to post as
  themselves — subject to the kind split above, since a decision-only draft is
  one they decide rather than one they post. A count supports none of that.

- **Whether a notification was sent for each `NEEDS_USER` item, and on what
  channel** — or that no channel was available. The record above is what the
  caller and the merge gate read; this line only says whether anyone was told
  sooner. Never report a notification as delivery: the subscription may have
  died with the session that armed it (*What a question item must contain*)
