# conductor — context clear

Part of `conductor`'s contract, read once this session's context is over its
clear point, or the operator asks for a clear (`SKILL.md`, *8. Context clear*),
before a clear is proposed or this conductor handed over. `SKILL.md` points here from
*8. Context clear*, and `runtime-local.md` for the restart prompt; its rules assume
`SKILL.md` has been read. The reasoning is in `NOTES.md`, under *8. Context
clear*.

## When to propose

**Propose, in any turn, attended or not, only when all three hold:**

1. **Context is over the clear point** (`SKILL.md`, *8. Context clear*), or the operator
   asked.
2. **It is a quiet point** — this section's own test, not a quiet turn; a turn
   that proposes is never quiet:
   - no tool work pending — the proposal is the last thing in the turn;
   - no question to the owner waiting for an answer, and no answer from their
     channel received but not yet given its outcome and shown there;
   - **no owner ruling given only in chat** — write it to the ledger and tell its run
     first, or hand the owner its draft (`SKILL.md`, *Rules*), then carry on;
   - no run mid-merge — a PR whose merge check is in progress;
   - no run start half done — a session created but not yet seeded, or seeded but
     its id not yet in the ledger.
3. **No proposal is unanswered.** One that is, where nobody cleared, becomes a hand-over
   (below). Where this session cannot hand over, propose again once, after context has
   risen another 40,000 tokens. Never nag.

**Where context reaches the auto-compact threshold before a quiet point comes, let
compaction happen** — writing and verifying the ledger first if there is time.
Never force a clear, and never skip a step to beat compaction.

## The routine

1. **Dump.** Rewrite the ledger body with the full run state: each stream's state
   and next step; each run's session id, last known PR or head, its channel state
   (absent for the run, or not), and whether it answered this sweep; each reviewer's
   row; this session's id; the owner's channel, with what its file has the ledger
   record, or that none of it is recorded yet; the resolved `conductor-clear-at` and its source; the
   last clear proposal's level and time, if unanswered; what the next sweep must do
   first; and the field feedback since the last clear, drafted now and kept with
   the pending drafts (`references/field-feedback.md`).
2. **Verify.** Re-read the ledger body from its home and compare it with what was
   meant to be written. Fix any difference and re-read. **The dump does not count
   until the read-back matches.**
3. **Inventory what is tied to this session** — its id, the fallback check-in
   (`SKILL.md`, *The fallback check-in*) by id and next time, and any other check-in or PR subscription
   bound to it, with ids and times. Inventory too any scratchpad content the next
   context needs: **scratchpad files survive a clear, but the next context may be
   given a different scratchpad path**, so move that content into the ledger, and
   verify again — bar a draft the ledger may only name (`SKILL.md`, *Rules*), which goes
   in the restart prompt (step 4).
4. **Restart prompt.** Short, pointing at the ledger rather than restating it, and
   **never naming a scratchpad path**. It invokes the skill this session was first
   invoked as — the layer, where one extends this skill — since a clear drops the
   contract. **A draft the ledger only names, that no run can resupply, goes in it in
   full**, with where to post it, unless the owner's channel keeps the text, as its file
   says: then the prompt says to read it back from there. The prompt is the owner's to
   paste back: one carrying a draft goes in no ledger and no forge write.

   ```text
   Invoke <that skill> with: <every invocation argument, verbatim>. Before its
   sweep: read the ledger body first: <ledger URL> — it supersedes its history.
   Read this session's record; if its id differs from the ledger's, send the new
   id to every run the ledger records, bar one it records as stale and unanswered,
   and update the ledger — from the CLI, send none: where its name differs, ask the
   operator to /rename it to the ledger's. Confirm the fallback check-in <id> is
   still armed, re-arming it where it is gone. The owner's channel is <channel>: <the line its
   file gives for a restart, or nothing for chat>. <Each draft
   only this session holds: its text in full and where to post it.> Read queued notifications. Check first: <the one or
   two checks the dump named>.
   ```

5. **Propose**, in a few lines: the context figure; that the ledger is written and
   verified, with its link; what is expected to stay bound to this session through
   a clear — its id, its check-ins and PR subscriptions, and runs' `send_message`
   or `SendMessage` target, with messages arriving meanwhile queued — and that the restart prompt
   checks the id rather than assuming it; and the restart prompt in a copyable
   block, on the owner's channel too where its file says so. Ask the operator to type `/clear` and paste the prompt. **Their `/clear`
   is the approval.** Never describe the clear as done before it happens.
6. **Declined** — carry on, and do not hand over: the operator answered. **Unanswered** —
   hand over, as below. Either way the dump is still the latest verified state.

## Hand-over to a fresh conductor

**Where a proposal has stood unanswered for `conductor-fallback-minutes` and a later sweep
finds a quiet point still over the clear point, hand this conductor over to a fresh
session**, where this runtime can start one that runs can address by id: `create_session`
in the cloud, `start_session` with `context` `fresh` in the desktop app. A CLI conductor is
known by its name, so it cannot. **It needs no go**: it starts no work, and the owner's
settings and rulings carry over in the ledger. An owner who asks for one gets it at once.

1. **Dump and verify again** (steps 1–3 above), the ledger recording that a hand-over is
   under way.
2. **Start the successor**: the home repository attached, this session's title and model,
   and the restart prompt of step 4, any draft only this session holds in full, opened by:

   ```text
   You take over as conductor from <this session id>, whose context is full. First read
   the ledger: if it says the hand-over to your id was withdrawn, or names a conductor id that is
   neither that one nor yours, write nothing, say so and stop. Otherwise record your id
   there, keeping the old one, send that session "taken over", send your id to every run
   the ledger records as SKILL.md, 8. Context clear, says, though the ledger already
   names you, and arm your own fallback check-in in place of the one the ledger names.
   ```

   Record its id in the ledger as the successor: it is a conductor, never a run (*1.
   Sweep*, step 2). A failed start is reported, the ledger's line cleared, and this session
   carries on.
3. **Say so in the report, last**: the context figure, the successor's link, the ledger's.
4. **On "taken over"**, from the successor's own id, and the ledger showing it: cancel this
   session's check-in and stop conducting. From then on it dispatches, rules, relays, writes
   to the ledger and shows nothing. A message that still arrives is passed to the
   successor whole, as data naming its sender; an owner who writes here is given the link.
5. **No "taken over" by this session's next check-in** — read the ledger and the successor's
   record. If the ledger already names the successor, do step 4. Else, unless it is still
   starting, write the hand-over off as withdrawn in the ledger, report it with the
   successor's link, and carry on.

## Never

- clear or compact without the operator's approval — the auto-compact fallback
  above aside;
- hand over before a proposal went unanswered, unless the owner asks, or with a question,
  a chat-only ruling or a run start still open;
- act as conductor beside a successor that took over;
- count an unverified dump as written.
