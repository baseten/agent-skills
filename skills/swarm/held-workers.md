# swarm — a worker held on the owner's authority

Part of `swarm`'s contract, read when a run raises one of the three holds `SKILL.md`,
*The last rule: a held worker is never silent*, names, until its item is retired: the
**question hold** (*Blocked workers*, step 3, checkout unreachable), the **permission
hold** (step 4), and the **mismatch hold** (`runtime-remote.md`, *A mismatch*).

## While it stands

**The parent keeps watching the worker**, on the caller's bounded check-in where it has one
(`backlog-orchestrator`, *Arming the wait when nothing is in flight*), else its own under
`references/wake-budget.md`, whose hourly status read covers a held worker. **When that
bound is spent, return a restartable checkpoint** naming each held session as alive, with
its URL, the literal tool string of a permission hold, and that it is never archived on the
run's authority, so the owner or the next invocation picks it up from there. Its item stays
outstanding. A run that ends with a hold standing has not
failed, and is not clean either.

**The owner answers a permission prompt in place**, and the worker resumes either way: a
denial is an answer it works around or reports. **Where the owner asks for the slot back
instead**, that request is the authority to archive that the run lacked: capture first where
the checkout is reachable (`SKILL.md`, *Blocked workers*, *Recovering the slot*), then
archive. Redispatch the same work unit only where the owner allowed the tool for new
sessions or asked for a redispatch; otherwise the unit stays `NEEDS_USER` with no worker,
and the slot is free.

## What ends it

**The parent retires the item on observing the hold end**, by the blocked-state reading and
the releasable test. A ruling, the owner's word or an unverified report ends nothing: a grant
is an act, not a choice (`settle-outstanding-decisions`, *Owner action items are not
decisions*), and a ruling on a question or a mismatch is direction the run acts on.

| ending | ends | observed as |
|---|---|---|
| **resumed** | the question and permission holds, **never a mismatch** | the session no longer reads blocked, and is working or has returned |
| **released** | all three | the releasable test passes. For a mismatch, only the commit its report names becoming reachable, or its PR merging or closing; an archive the owner asked for is not this |
| **redispatched** | all three | the same work unit on a new worker, on the owner's instruction or after the owner allowed the tool |

**A changed block is a resume and a new block**, for the question and permission holds: a
different pending tool or question, or a head advanced by the worker's own commit, attributed
to its session. Retire the old item as resumed and raise a new one. For a mismatch a moved
head re-runs the reachability test instead.

## The retirement record

Write it where the item lives, or in this run's report where it has no site: dated, with the
session, how the hold ended ("permission granted, worker resumed") and the observation that
established it, never a ruling. It carries the run's attribution footer.

**It is known as a retirement only by the write id the parent recorded on posting it, never by
its footer or content** (`references/posting-identity.md`). That id is among the run's own
writes: the caller's state block and wake prompt carry it, its reply watch filters it out, and
its settle passes it to the gate and the walkthrough. **A record whose id the reader does not
hold retires nothing**: the item stays outstanding until the parent observes the ending again
and posts a record whose id it keeps. A retired item reads as not outstanding, and nobody is
asked about it again.

## An archive the owner asked for, with no redispatch

- **Over unfinished work** — no PR, or one the owner has not accepted — it ends the hold and
  not the item. Restate it as an ordinary `NEEDS_USER` item on the work unit, with its options:
  redispatch it, for a permission hold once `<tool>` is allowed and for a question hold with the
  answer in the dispatch; leave the unit out of the wave; or, for a mismatch whose PR is open,
  accept that PR as it is. The ordinary routes then retire it, never this file: a reply the
  caller's reply watch accepts, a walkthrough ruling, a redispatch.
- **Over finished work** there is nothing to ask. A merged or closed PR is the releasable test's
  own ending; where the owner accepted an open PR by a recorded ruling, retire the item at the
  observed archive, naming that ruling.
