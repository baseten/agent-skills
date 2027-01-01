# conductor — the handover, and a stale run

Part of `conductor`'s contract, read before a run's handover request is sent —
once its other retirement conditions hold, or the owner has chosen to retire it —
or found unsendable, and again when its reply arrives; before a run is listed or offered
as ready to retire; wherever a sweep cannot compare a run's version, or finds a
run stale (`SKILL.md`, *1. Sweep*, step 5), for its *Decide* item and what the
owner's choice sets going; and before writing the dispatch that choice, or a
replacement, starts. `SKILL.md` points here from *On every event*, *1. Sweep*, *6. Dispatch* and *Rules*; its rules assume `SKILL.md` has been read. The
reasoning is in `NOTES.md`, under *6. Dispatch* and *The run handover*.

## Retire a finished run

**The owner's answer choosing it is the authority** (`SKILL.md`, *6. Dispatch*); it
waives none of these. **A run is ready, and so offered, only where every one holds, read
on the forge this turn:**

- it is this conductor's, dispatched or adopted, never a peer's, and not `RUNNING`;
- **its wrap-up is posted** on its epic or issue, bar a stale run's (below): an orchestrator's checkpoint comment as
  of its last settle or watch stop, or its state block's record of why it may post none; a
  single-issue run's `merged` report or final status line, with its PR merged on the forge, stands in for one, as
  does, for a folded run that may post none, the wrap-up in its report;
- **its handover is in the ledger** (below), and every issue in its set, as the forge
  reads, is accounted for there;
- every PR of it is merged, closed, or recorded as moved to another run;
- **nothing of it is stranded**: each branch's head — from its last state block or result,
  or a report it builds from durable state — is reachable on the remote; no live worker of
  it is listed, and its last state block reports none and no outstanding recovery ref; and
  its session holds no uncommitted work (`swarm`, *Releasing a worker*).

**A recovery ref reported as outstanding holds the run back. One reported as left for
the owner to delete does not**: name each such ref, with
its head, in the option that offers the run and in the ledger's record of the retirement,
since the archive takes the run's own copy. A run left unchosen is listed again next
attended turn. Locally, release never passes the discard flag `claude rm` offers, and a
cloud run is offered as `runtime-local.md` says.

## The handover request

Once a run's other
conditions hold, or the owner has chosen to retire it, send it one handover request —
never to a stale run before the owner has answered its question (`SKILL.md`, *Rules*); a scheduled
firing sends one too
(`references/conductor-exchange.md`, *The handover*). It spells the parts out, since a
stale run's contract may not hold them:

```text
Handover request from conductor <this session id>, before this run is retired.
Reply with send_message (SendMessage in a CLI session) to this message's sender:
one message, no word cap, opening "As of: <UTC>", about your own epic or issue
only, from durable state:
1. your first prompt, verbatim from your transcript, or "not readable verbatim"
   <or: "omit: the ledger holds it verbatim">;
2. every issue in your set: its PR, or frontier with its dispatch order, held
   and by what (an item's link, never a check's outcome), deferred and by which
   budget or gate, excluded and why, or done; each drift note with its issue;
3. every budget and cap, with its usage, and per PR the work barred from another
   repair pass until the owner answers, with when the last pass on it returned;
4. every open item, with its site: owner decisions, held replies (full text,
   thread link, and fix SHA re-checked on the pushed head, or "fix SHA to
   confirm before posting" where none matches), review notes asking a person to check something,
   follow-ups proposed but not filed, owner steps; follow-ups filed, by URL;
5. every ref you created that is not a PR head, with its head and its PR, each
   recovery ref by name as outstanding, left for the owner to delete, or held
   for the owner to identify; the
   ids of your own writes outside PRs, your checkpoint comment's among them.
Name no check's outcome. Do not stop, post, dispatch or merge because of this
message.
```

Only a reply whose platform-supplied sender is the run's recorded session is its
handover. Write it to the ledger under the run's row, held replies and any check's
outcome as `SKILL.md`, *Rules*, says, and read it back. **On a `github-issue` ledger** that is the run's handover
comment, a first prompt in it handled as *7. Ledger* says, and a step here reading a recorded handover or prompt opens it from the
row's link and matches it to its record (`SKILL.md`, *7. Ledger*): the prompt's before the
request says `omit`. **Its set is accounted for** only where every issue of the run's set on
the forge has a state in it. **Where it cannot be had** — the session
gone, the request refused, or a reply missing a part — the run is not retired until the
owner rules: it is a *Decide* item naming each part that cannot be recovered, beside what
the run's checkpoint comment, at the URL its last state block gives, and the forge do show.
**The handover the ledger already holds** **is the newest record of the run's own
state and governs every part the forge does not contradict**, but it is as old as its
`As of:` and never stands in for the one requested: the item gives that time and what the
forge shows changed since, and the owner still rules, on an unreachable resting run too.
An answer retiring it anyway waives
the handover alone, every other condition still binding, and is written to the ledger
with those parts named as lost.

**A local conductor's cloud run is sent no request** (`runtime-local.md`, *A run in the
cloud*): its last pushed handover counts, the option giving its age and what it cannot
confirm; with none, it is the *Decide* item.

## Reading a version

Where the compare cannot be read — `gh api` not permitted, REST included, an instruction
limiting it to search counting as that, or no repository named by the install's stamp —
compare `committed` dates in UTC: the run's from `repos/<repo>/commits/<sha>` where it
reads, else its line's date, in its committer's offset, so a gap under two days orders
nothing. An install later is `stale (by date, unconfirmed)`; anything else, and a compare
reading `diverged`, is unsettled. No version line, or no installed version, is
unreadable. The installed version is read in `references/run-start.md`'s order, never a
workstream's repository. Only a stale run, confirmed or not, reaches *Needs you*.

## A stale run

**A stale run** (`SKILL.md`, *1. Sweep*, step 5) is a *Decide* item, "running an older
contract", naming its version and the installed one, marked unconfirmed where only
dates decided it, and saying that a review the
owner submits on its PR, or the owner's merge of it, wakes it under the old
contract; its two options are to
retire it and redispatch on the current skills (`SKILL.md`, *6. Dispatch*, *Retire a
finished run*), or to let it finish. The first gets the run's handover before any archive, and
for an orchestrator its replacement is a fresh `backlog-orchestrator` run started from
that handover. It carries everything `SKILL.md`, *6. Dispatch*, puts in a
go's question — the skill, a fresh session, its model, the plan's cost — and the go's complete
text, so choosing it is a go.

**A stale run the owner chose to retire and redispatch** (above) needs no wrap-up
comment on its epic; that waiver reaches nothing else, its handover included, and it waits,
still listed, until every other condition holds. That answer is the new run's dispatch go, recorded as
any go is, and **executed only once the stale run is archived**: until then the new
run is not started, the PRs stay the stale run's, and what goes to it stays held
(`SKILL.md`, *Rules*). The redispatch is no second claim on its issue. **Before any archive, each open PR of the run is recorded in the ledger as moved
to the run that takes it** — a single-issue run offered for it (below) once its go is
recorded, else the replacement — and the move takes effect with the archive.

## The replacement for an orchestrator

**The replacement for an orchestrator retired mid-epic is a fresh
`backlog-orchestrator` run on the same epic, started from the handover**, on its own
dispatch go (a stale run's retire-and-redispatch answer is one): the same issue
set, budgets and frontier order, its drift notes carried, its first prompt seeded from
the recorded one. **A single-issue run per open PR is offered only for a PR that needs
work before that run would reach it**, such as a conflicted branch, each on its own go,
and the new run's prompt names each such PR as owned by that run (`backlog-orchestrator/restart-resume.md`,
*Started from a handover*).
