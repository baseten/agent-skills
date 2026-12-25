# Session messages

This is the rule other skills mean when they cite *session messages*: when a session messages the one that started it, or one it started, and what it leaves unsaid.

**It is not a skill and nobody invokes it.** It is a shared rule, held once at
`rules/session-messages.md` and copied into each skill's `references/` by
`scripts/refresh_shared_rules.sh`. Edit the source, never a copy; check_shared_rules.py fails if a generated copy diverges.

**A message wakes the session it reaches, which then re-reads its whole context, however short the message.** So a run messages its conductor, and a worker its orchestrator, only when it:

1. **needs a decision**, or an act only the owner can do;
2. **is blocked**;
3. **finds a PR of its own merged, by anyone, that it was told another run or task waits for**;
4. **has finished**: its result, its failure, or its watch ending.

**The list of those events governs**, held once for a run (the *conductor exchange* shared rule, *Pushes*), for a worker holding a watch (`swarm`'s `watching-worker.md`, its repair slot and moved base included), and for any other worker in its dispatch prompt.

- **Everything else goes unsent.** The PR, the issue and the session's own record show it, and the receiver's next sweep reads them. It is never leave to post: no comment is written to carry progress (the *authored write form* shared rule).
- **One message a turn to each session**, with everything due it. What can wait goes in the next one that is owed. A notice that must arrive before the sender acts, such as one before a write, still goes first, on its own.
- **No message only acknowledges**, thanks, or repeats what the receiver knows. A request for a reply gets the reply it asks for.
- **The same holds downward**: a conductor or an orchestrator messages a session it started only with what that session must act on or answer.
