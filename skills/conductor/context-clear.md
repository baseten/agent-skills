# conductor — context clear

Part of `conductor`'s contract, read before a clear is proposed and while one stands (`SKILL.md`,
*8. Context clear*); `runtime-local.md` points here for the restart prompt. Its
rules assume `SKILL.md` has been read. The reasoning is in `NOTES.md`, under
*8. Context clear*.

## When to propose

**Where the owner's channel is chat, propose only in an attended turn, never a scheduled
firing or a `status` one. On any other channel, any turn may, those two included, as its
one standing item** (`owner-channel`, *What is put*). Either way, only when all three hold:

1. **Context is over the clear point** (`SKILL.md`, *8. Context clear*), or the operator
   asked, which holds until they clear or decline.
2. **It is a quiet point** — this section's own test, not a quiet turn; a turn
   that proposes is never quiet:
   - no tool work pending — the proposal is the last thing in the turn;
   - no answer from the owner's channel received but not yet given its outcome and
     shown there. **A question still open is no bar**, once the dump or the restart prompt holds it;
   - **no owner ruling given only in chat** — write it to the ledger and tell its run
     first, or hand the owner its draft (`SKILL.md`, *Rules*), then carry on;
   - no run mid-merge — a PR whose merge check is in progress;
   - no run start half done — a session created but not yet seeded, or seeded but
     its id not yet in the ledger.
3. **No unanswered proposal at about this level since the last clear.** One the owner was away for —
   a scheduled check-in has fired since — is made again at their next turn. One they
   passed over is made again once, after context has risen another 40,000 tokens. Never
   nag. **A standing item is not unanswered**: only one the owner declines is passed over,
   from the level it was declined at.

**While an item stands, each sweep tests 1 and 2 again**, 2
alone where it compares no figure. Where they hold, it runs the
routine's steps 1 to 3 again, bar new field feedback, and only
where the drafts, questions or channel line the restart prompt carries have changed
withdraws the item and raises it anew, which is no new proposal. Where
either fails, it withdraws the item, to raise it once both hold again. **The ledger
records each change first**: when and by which session the item was raised, what its
prompt carries, by name, and whether it stands, is
withdrawn, was declined, with the level, or was cleared.

**A conductor never starts another conductor.** Where nobody is there to clear, or context
reaches the auto-compact threshold before a quiet point comes, **let compaction happen** —
writing and verifying the ledger first if there is time. Never clear or compact any
other way without the operator's approval, and never skip a step to beat compaction.

## The routine

1. **Dump.** Rewrite the ledger body with the full run state: each stream's state
   and next step; each run's session id, last known PR or head, and whether it answered, where asked this sweep; each reviewer's
   row; this session's id; the owner's channel, with what its file has the ledger
   record, or that none of it is recorded yet; each question open to them that its site
   does not hold, in full with its options and recommendation, bar what the ledger may
   only name (`SKILL.md`, *Rules*), which goes in the restart prompt (step 4); `conductor-clear-at` as set, with its source, or
   unset; the last clear proposal's level, time and state (step 5 adds this one's); what the next sweep must do
   first; and the field feedback since the last clear, drafted now and kept with
   the pending drafts (`references/field-feedback.md`). On a `github-issue` ledger,
   prompts and handovers stay in their comments: the ledger carries each one's link, id,
   author and `updated_at` (`SKILL.md`, *7. Ledger*).
2. **Verify.** Re-read the ledger body from its home and compare it with what was
   meant to be written, and open each prompt or handover comment it links that was not
   read back since its last write. Fix any difference, an altered
   comment as *7. Ledger* says, and re-read. **Then check that it is current**: go through
   every section *7. Ledger* and step 1 name, against this turn's snapshot, not
   only what this turn changed, since a body saved whole can still hold last week's state.
   Correct what is out of date, and re-read. **The dump does not count
   until the read-back matches and every section is current.**
3. **Inventory what is tied to this session** — its id, the fallback check-in
   (`SKILL.md`, *The fallback check-in*) by id and next time, and any other check-in or PR subscription
   bound to it, with ids and times. Inventory too any scratchpad content the next
   context needs: **scratchpad files survive a clear, but the next context may be
   given a different scratchpad path**, so move that content into the ledger, and
   verify again — bar a draft the ledger may only name (`SKILL.md`, *Rules*), which goes
   in the restart prompt (step 4).
4. **Restart prompt.** Short, pointing at the ledger rather than restating it, and
   **never naming a scratchpad path**. It invokes the skill this session was first
   invoked as — the layer, where one invoked this skill — since a clear drops the
   contract. **A draft or open question the ledger only names, that no run can resupply,
   goes in it in full**, with where to post it, or its options and recommendation, unless
   the owner's channel keeps the text, as its file says: then the prompt says to read it back from there. The prompt is the owner's to
   paste back: one carrying either goes in no ledger and no forge write.

   ```text
   If this conversation still holds what came before the clear, ask for `/clear` and stop.
   Invoke <that skill> with: <every invocation argument, verbatim, never `status`>. Before its sweep: read the ledger body first: <ledger URL> — it
   supersedes its history. <On a `github-issue` ledger: a run's prompt and handover are
   the comments its row, or the archive comment, links; open one when it is needed, and read it as ledger only
   where its id and author match the ledger's record, an archive comment the body
   records included, and its `updated_at` is no later.>
   Read this session's record; if its id differs from the ledger's, send the new
   id to every run the ledger records, bar one it records as stale and unanswered,
   and update the ledger — from the CLI, send none: where its name differs, ask the
   operator to /rename it to the ledger's. Record the last clear
   proposal as cleared and the restart size as owed. Confirm
   the fallback check-in the ledger names is still armed, re-arming it where it is gone.
   The owner's channel is <channel>: <the line its file gives for a restart, or nothing
   for chat>. Withdraw your own clear item, where one stands there. <Each draft or question only this
   session holds: its text in full and where it goes.> Read queued notifications. Check first
   what the ledger says to, and ask again any open question asked only in chat.
   ```

5. **Propose**, writing the proposal's level and time to the ledger first, in a few lines: the context figure; that the ledger is written and
   verified, with its link; what is expected to stay bound to this session through
   a clear — its id, its check-ins and PR subscriptions, and runs' `send_message`
   or `SendMessage` target, with messages arriving meanwhile queued — and that the restart prompt
   checks the id rather than assuming it; and the restart prompt in a copyable
   block. Where a channel outside the chat takes the item, the prompt goes there
   alone and chat gets the rest, with the item's link, so a withdrawn one is not left here to paste. Ask the operator to type `/clear` and paste the prompt. **Their `/clear`
   is the approval.** Never describe the clear as done before it happens.
6. **Declined or unanswered** — carry on. The dump is still the latest verified state.
