# conductor — context clear

Part of `conductor`'s contract, read once this session's context is over its
clear point, or the operator asks for a clear (`SKILL.md`, *8. Context clear*),
before a clear is proposed. `SKILL.md` points here from *8. Context clear* and
*Session titles*, and `runtime-local.md` for the restart prompt; its rules assume
`SKILL.md` has been read. The reasoning is in `NOTES.md`, under *8. Context
clear*.

## When to propose

**Propose only when all three hold:**

1. **Context is over the clear point** (`SKILL.md`, *8. Context clear*, which
   sets it).
2. **It is a quiet point** — this section's own test, not a quiet turn; a turn
   that proposes is never quiet:
   - no tool work pending — the proposal is the last thing in the turn;
   - no question to the owner waiting for an answer, and no work-queue answer
     received but its card not yet given its state, nor the page not yet
     republished after it (`work-queue.md`, *Answers*);
   - **no owner ruling given only in chat** — write it to the ledger first, and
     hand the owner a draft where it would post as them (`SKILL.md`, *Rules*; *4. Owner
     pass*, step 4), then carry on;
   - no run mid-merge — a PR whose merge check is in progress;
   - no run start half done — a session created but not yet seeded, or seeded but
     its id not yet in the ledger.
3. **No unanswered proposal at about this level.** After one goes unanswered,
   propose again only once context has risen another 10 points of `max_tokens`
   past it, and once. Never nag.

**Where context reaches the auto-compact threshold before a quiet point comes, let
compaction happen** — writing and verifying the ledger first if there is time.
Never force a clear, and never skip a step to beat compaction.

## The routine

1. **Dump.** Rewrite the ledger body with the full run state: each stream's state
   and next step; each run's session id, last known PR or head, its channel state
   (absent for the run, or not), whether it answered this sweep, and its context
   use; each reviewer's row; this session's id; the work queue's URL, or that none
   is recorded; the resolved `conductor-clear-at` and its source; the
   last clear proposal's level, if unanswered; what the next sweep must do
   first; and the field feedback since the last clear, drafted now and kept with
   the pending drafts (`references/field-feedback.md`).
2. **Verify.** Re-read the ledger body from its home and compare it with what was
   meant to be written. Fix any difference and re-read. **The dump does not count
   until the read-back matches.**
3. **Inventory what is tied to this session** — its id, the fallback check-in
   (`SKILL.md`, *1. Sweep*) by id and next time, and any other check-in or PR subscription
   bound to it, with ids and times. Inventory too any scratchpad content the next
   context needs: **scratchpad files survive a clear, but the next context may be
   given a different scratchpad path**, so move that content into the ledger, and
   verify again.
4. **Restart prompt.** Short, pointing at the ledger rather than restating it, and
   **never naming a scratchpad path**. It invokes the skill this session was first
   invoked as — the layer, where one extends this skill — since a clear drops the
   contract:

   ```text
   Invoke <that skill> with: <every invocation argument, verbatim>. Before its
   sweep: read the ledger body first: <ledger URL> — it supersedes its history.
   Read this session's record; if its id differs from the ledger's, send the new
   id to every run the ledger records, bar one it records as stale and unanswered,
   and update the ledger — from the CLI, send none: where its name differs, ask the
   operator to /rename it to the ledger's. Confirm the fallback check-in <id> is
   still armed, re-arming it where it is gone; where the ledger records a work queue, re-read its watch
   (ArtifactComments, watch, no url) and record interactive or read-only beside
   its URL. Read queued notifications. Check first: <the one or
   two checks the dump named>.
   ```

   **Where the ledger records no work-queue URL and this session holds the Artifact
   tool**, the prompt says instead "Build the work queue first and record its URL in
   the ledger" (`SKILL.md`, *Report*), in place of re-reading its watch.
5. **Propose**, in a few lines: the context figure; that the ledger is written and
   verified, with its link; what is expected to stay bound to this session through
   a clear — its id, its check-ins and PR subscriptions, and runs' `send_message`
   or `SendMessage` target, with messages arriving meanwhile queued — and that the restart prompt
   checks the id rather than assuming it; and the restart prompt in a copyable
   block. Ask the operator to type `/clear` and paste the prompt. **Their `/clear`
   is the approval.** Never describe the clear as done before it happens. Where a
   work queue is kept, its refresh card carries the same prompt, the reason and
   this session's link until the next build.
6. **Declined or unanswered** — carry on. The dump is still the latest verified
   state.

## Never

- clear or compact without the operator's approval — the auto-compact fallback
  above aside;
- hand this conductor off to a new session for a clean context;
- count an unverified dump as written.
