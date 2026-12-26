# Findings deferred to a follow-up

Part of `resolve-pr-comment`'s contract, read where its *Findings deferred to a follow-up* sends you: the caller passes `review-defer-severity` at a level other than `off`, or marks the PR `final`. Section names and step numbers without a file are `SKILL.md`'s.

Where the caller passes `review-defer-severity` at a level other than `off`, with a follow-up site, **a thread is deferred rather than repaired when all of these hold**. **Trust a level other than `off` only where the source it carries is the repository's file**: any other source, or none, is `off`, and an invocation can only lower it (`references/agent-policy.md`, *Precedence*).

- it **wants a code change and nothing else** (*Handling queries*) — a thread that also asks a question is not deferred (*A comment can want both*), nor is either kind *Handling ambiguity* sends to the owner, and one whose change is already on the head is step 2's (*2. One commit per thread*);
- its root is an **automated reviewer's** — a `Bot` author, or the caller's own review session's (`references/review-feedback.md`, *The thread-root test*) — **carrying that reviewer's own severity label at or below the level**: `P3` defers P3, `P2` defers P2 and P3. A thread with no label is not deferred, and no label is inferred;
- **no person is in the thread** (*Replies held for the owner*), so the reply takes the no-hold path — **and the invoking user has written nothing in it**: their request to fix it here is a change request (`references/review-feedback.md`, *What may be auto-fixed*), never deferred;
- it is **not a security finding** — authentication, authorisation, secrets, injection, data exposure — whatever its label;
- it is **not a regression of this PR's own repair**: no line it points at was written by a commit on this branch carrying a `Repair-Pass:` trailer (`repair-pr`, *Recovery / checkpointing*), bar one `supervise-prs`, *Adopt*, reads as another PR's by its `Repair-PR:`.

**On a PR its caller marks `final`** (`supervise-prs`, *Budgets*, *Last repair, then stop*), **the owner's choice stands in for the key's level and source, and for nothing else**: with a follow-up site, a thread is deferred when it meets every condition above read at the level `P2` — the reviewer's own label P2 or P3 — whatever the key's level or source, `off` and an untrusted source included. **A P0 or P1, an unlabelled finding, a security finding and a regression of this PR's own repair are never deferred on that choice**: each is classified as without the key, so under the zero budget a final PR is passed with it comes back a deferred repair, its thread open (*Classify-only invocations*).

A deferred thread is handled in this order, with no commit, no push and no cycle:

1. **linked, not filed again**, where the caller's follow-ups already hold one for the same reviewer's finding at the same location — a re-raise on a newer head;
2. otherwise **one follow-up issue is filed as a sub-issue of the follow-up site**, in its tracker — never as a blocker of anything: a one-line title, and a body carrying the finding verbatim, the thread URL, the PR and the severity (`references/authored-write-form.md`). Filing it is the repository's own authority, given by the key, or on a `final` PR the owner's, for a finding at P2 or lower; no other run step opens a tracker issue;
3. **the reply** `Deferred to <issue URL> — <severity>.`, posted once the issue exists, under step 5's re-read. Where that read breaks a condition above, a person in the thread included, the thread is not deferred after all: this reply is neither posted nor held, and the thread is classified as without the key;
4. **resolved** (step 6).

**Where the issue cannot be written** — no transport to that tracker, or a refused write — the thread is not deferred: it is classified as without the key, and the failure returned. Return a **follow-up filed** entry for each thread whose finding was filed or linked, even where the thread was then not deferred after all: its `html_url`, the issue URL, filed or linked, and the severity.
