# swarm — a worker that watches its PR

Part of `swarm`'s contract, read before a run gives a PR's watch to a worker, and while
one holds a watch. `SKILL.md`, *A worker that watches its PR*, says which PRs qualify.

**Who holds it.** The worker that opened the PR keeps the watch where it runs on the mid
tier, or the runtime can move its session there. Otherwise release it at `PR_OPEN`
and create a mid-tier worker to hold it. Nobody, the parent included, subscribes
between: the new worker's first *Pass* reads the PR.

**What it runs**: `supervise-prs` on that one PR, its prompt carrying every input — the
caps with their sources, the counters, unfinished passes, `last repair` and review carry, `ci-mode`, `review-defer-severity` and its
follow-up site, `branch-update`, `working-hours`, the posting-identity map, the trigger state and any head
check — with `wait owner` `self`, `return on` `any-terminal`, and `repair dispatch`
`direct`, its escalated passes the caller's. After a terminal outcome it keeps the
subscription, each wake running one *Pass*, until its watch ends
(`references/wake-budget.md`, *A worker that watches its PR*). It never merges.

## What it sends the parent

A request for a repair slot, and word that the pass returned (`SKILL.md`,
*5. Concurrency*); otherwise a message only at a milestone, several reached in one
turn going in one, never progress or an acknowledgement:

- its PR opened, that message being its report;
- the PR `finished`: ready to merge;
- the PR merged or closed;
- a block: any other terminal outcome of `supervise-prs`;
- a push it made to a branch another open PR is based on, read from the forge after each
  push, naming the new head;
- an item for the owner it has not reported yet, or, by URL, a comment by the invoking
  user's account outside its own write ids that its *Pass* does not answer. The parent
  reads that comment at its site, under its own reply test;
- its watch ending with the PR open, `cannot-watch` included. It then holds no
  subscription, so it stops, and the parent takes the PR back at once.

Each carries the PR's `supervise-prs` record: counters, unfinished passes, own write ids, held replies in
full, `last repair`, review carry. The parent checks it against the forge once before acting on it.

**Between milestones the parent reads only whether the PR is merged or closed, and whether
the worker's session died or ended on a failed send**, on its own check-ins. With it alive, everything else
is quiet as of the last message.

## What the parent sends it

The PR is outside the parent's own `supervise-prs` set. The parent sends:

- **its base moved**, whenever a merge, a restack or a push the parent made or learned of
  moves the branch the PR targets, naming the branch and its new head. The worker reads mergeability, and treats a conflict or
  a moved stack parent as a refresh owed (`supervise-prs`, *Review feedback*);
- **a finding to repair**, verbatim with its site, inside the finding budget;
- **its own writes on the PR**: a notice before the parent writes there, and the write's id
  after. Between the two the worker holds its own write ids `incomplete`, so it takes no
  comment as the owner's (`references/posting-identity.md`);
- **a repair slot**, once one is free;
- **stand down**.

**A send to it that fails twice**: tell the owner, write nothing on the PR, and treat it
as not answering a stand-down.

## Standing down

**Anything else that must touch the PR waits for the stand-down**: an escalated pass, *last
repair, then stop*, a released head, a restack after its stack parent merged, a
`merge-stack` run that rewrites its branch, a repair any other session would make.

The worker finishes a pass in flight, unsubscribes, cancels its check-in and sends its
record. The parent archives it (`SKILL.md`, *Releasing a worker*), then adopts the PR from
that record, and may later give the watch to a new worker with the counters, unfinished
passes, `last repair` and review carry passed on.

**Silence is not a stand-down**: until the worker says so or is archived, no second session
is sent to the PR. One that does not answer by the next check-in takes *Blocked workers* or
*Lost workers*, or is interrupted. Archive it only once *Releasing a worker*'s condition 2
holds; otherwise it is a mismatch, and its PR is not taken over. The counters are then
rebuilt from the PR's trailers, and the rest of its record read from the last message that carried it, its own
write ids as `incomplete`.

**Moving a watch resets no counter and raises no cap:**

| bound | set by | spent and counted by |
|---|---|---|
| CI, review and finding repair cycles | the parent's policy | whichever session holds the watch, in the record |
| strongest-model passes, and lost-worker redispatches | the parent's policy | the parent, a pass only after a stand-down |
| *last repair, then stop* | the owner | the parent, after a stand-down |
| check-ins on the PR | the *wake budget* rule | the watching worker |
| the read of live workers | the *wake budget* rule | the parent |
