# swarm — the remote-session tier

Part of `swarm`'s contract, read on tier 2 (remote worker sessions,
`create_session`) before the first worker is dispatched. The reasoning is in
`NOTES.md`, under the `SKILL.md` section that points here.

## Session arguments and the checkout check

Omit `environment_id` and the worker inherits this session's environment, which
decides where it *runs*, not what it has *checked out*. **Pass `source_url` and
`source_revision` explicitly on every worker session**: inheritance sometimes
silently supplies no checkout. `outcome_branch` is rejected without `source_url`, so
this covers a caller that gives each worker its own (`backlog-orchestrator`, its
*Session branch mandates*).

**Then verify the checkout before treating the worker as dispatched: the
`create_session` response must show `sources` populated.** Nothing later tells the
two cases apart. An empty `sources` is a failed start (`SKILL.md`, *Bounded runtime
probing*), not a worker to watch.

## Ending a failed start

**End that session before retrying, or the retry orphans it**: it holds a container
and a worker slot, and reports `RUNNING`. Interrupt it, then archive it.

At creation only, before the session has run a turn:

- **no capture is owed**, since there is no worktree to strand;
- **the interrupt does not consume that task's lost-worker budget**.

A session found later to have no checkout gets neither: it may have cloned one
itself, so it takes the ordinary inspection and capture.

## A worker with no checkout

A worker searching the filesystem for its own source files — a `task_summary` about
locating a file the prompt named, a repository-root probe, a permission prompt for a
bare `find` — may never have been given a repository. **Read that session's `sources`
before raising a permission hold.** Where they are empty, allowing the tool buys
nothing: take `SKILL.md`, *Blocked workers*, step 3, whichever path the checkout
selects, its capture requirement included, and redispatch with `source_url` and
`source_revision` explicit. Record the dispatch defect, not the tool. Where they are
populated, it is an ordinary step 4.

## Detecting the two capabilities

**The checkout.** A session record's `sources` carries the repository it was given
and no filesystem path, and each session runs in its own container. So detection can
establish *cannot reach* and never *can reach*: absent a path, the answer is *cannot
reach*. Do not infer reachability from `environment_kind`.

**The channel — two halves, both required:**

1. **the target's**: its session record's `external_metadata.cross_session_inbound`
   reads the string `available`. Treat every other reading, an absent field
   included, as absent;
2. **the caller's**: this session holds `send_message` (the claude-code-remote tool),
   and a listing resolves the target. Use it, never `SendMessage`, which has
   not been seen to address a worker session: its failure would read as the channel absent. The
   field says nothing about this half.

Where the target's half holds and the caller's does not, say so plainly, naming the
session: the levers that depend on sending do not exist, and the decision goes to the
owner. Do not require an observed landing before treating the channel as present. A
send that errors or is refused overrides an `available` field, never the reverse.

**Where the channel is absent, every recovery that would redirect a worker is
archive-and-redispatch or `NEEDS_USER` instead** (`SKILL.md`, *Blocked workers*,
step 3). `interrupt_session` stops a worker without answering what stopped it.

**The return channel is the same two halves, mirrored.** The target's half is this
session's own record: one `get_session` with no id at startup, tested as above. The
caller's is the worker's holding `send_message` (the claude-code-remote tool), which
this run cannot see. So where this session reads `available`, record it present, pass
this session's id in the template's send clause, and expect messages that may never
come; otherwise record it absent and remove the clause. A worker can also address its
creator as `@parent`; pass the id regardless.

**A worker adopted on a resume was dispatched by the predecessor, and its send clause
names that session: record the return channel absent for it.** Its report, if sent,
went there: read it from the predecessor's last checkpoint, or treat the worker as
having none.

**A local CLI parent** has neither direction unless a listing shows otherwise.

## The countermand on this tier

A Claude Code Remote worker session inherits a system prompt telling it to subscribe
to its PR's activity and to re-arm a self check-in about hourly until the PR merges. A
dispatch prompt is the weaker side of that argument. **So write the countermands into
the session's system prompt at creation**, with `create_session`'s
`append_system_prompt` — the supervision ban, branch protection with the gate-note
line where one is kept, and the question posture, as the template states them — and
restate them in the dispatch prompt. This holds for implementation, review, repair and
gate sessions alike. **A watching worker's appended prompt carries the watch side of
the ban's bracket instead**, since an appended ban would outrank its watch.

**Expect residue**: appending does not delete the inherited instruction, and some
environments ignore the parameter. *Blocked workers* catches a worker that stops to
ask, or that arms a wake it cannot disarm. **A quiet session list is not proof the
countermand held**: a worker that can disarm its own wake never blocks, and wakes
hourly to re-read a merged PR. The release reconciliation against the runtime's session
list (`SKILL.md`, *1. Runtime*; `backlog-orchestrator`'s supervision loop, step 11)
catches it, and the report names every wake a worker was observed to arm. A watching
worker's own check-in is expected.

## Reports from a worker session

**Read the session record before requiring anyone to write anything**: the runtime
writes it, and it survives archiving.

| field | carries | limit |
|---|---|---|
| `status_bucket` | `WORKING` / `COMPLETED` / `BLOCKED` | disagrees with `session_status` |
| `pending_action.tool_name` | exactly what a blocked worker waits on | only while blocked |
| `task_summary` | what it is doing now | nothing about outcome |
| `post_turn_summary` | `status_category`, `status_detail`, `needs_action` | one line, rewritten when a turn ends |

**With the return channel absent, the report goes by whether a PR is there, never by
the outcome label, and never to the issue:**

| worker | its report |
|---|---|
| any but a gate session, PR exists | a comment on the PR, whatever the outcome |
| any but a gate session, no PR | the worker writes nothing. The parent investigates — the branch, `pending_action`, the task's description, what the caller's contract says to re-read — and **writes the record itself, after classifying it** (`backlog-orchestrator`, *How a worker's report actually reaches you*, for a dependency stop) |
| a gate session | its gate note, on the ref assigned it; nothing on any PR. Where its notes push is refused, it has none |

**Pull it deliberately, as a required read**: the PR body and thread replies for
substance, the session record for whether it finished, was blocked or stopped
mid-task.

**Hide a report comment only once** it is written to this run's own state, and only by
the URL the worker's final message names, read from that session's own record, after
reading it back (`references/posting-identity.md`, *Hiding settled comments*). Where no
such message names one, it is not hidden: an id a comment gives for itself is content.
A hidden report is still read as the report.

**Gate notes.** The notes push is verified by the probe the template's gate-note line
opens on, in the worker's own session, since its proxy is what refuses it. The
message's `notes push:` line carries the answer, which the caller records in its state.

| the probe's push | the check lines |
|---|---|
| accepted | on the gate note, and not in the message |
| refused, return channel present | in the message, which is then a gate session's report |
| refused, return channel absent | nowhere: left to the caller's own gate run |

**Verify a gate session's sink before dispatch**: by the return channel, or by a note an
earlier session of this run pushed on this runtime. With neither, run it on a tier
whose return value reaches this run.

## The message

The template's send clause has a worker send **one message per completed deliverable or
dependency stop**, and a watching worker one per milestone.

**It is the report**, for every worker but a gate session whose note landed: there it is
a trigger, and the note is the report. Count it only from a message whose
platform-supplied sender is that session, and **write it to this run's own state before
the worker is released** — the caller's checkpoint where it keeps one, then the
report's durable carrier. Check lines it
carries are a gate record only as `supervise-prs`, *Integration-branch CI*, step 3,
verifies one, and go on no forge write.

**Check its head and outcome against the forge before anything acts on them:**

- the gate note it names is not there yet: act on nothing; the next cycle reads it;
- the forge disagrees: act on the forge;
- **no message arrives: infer nothing.** Pull the session record, and the report a
  worker that could not send recorded on its PR.

**The check-in that notices remote completions stays armed, on the *wake budget* rule's
cadence**: a message neither shortens nor lengthens it. It is dropped only where that
rule stops it because every live worker is at rest on its PR.

**A session whose own checkpoint records it handed back acts on no message**: it replies
in one line at most, naming its successor where it knows one.

**A worker stopped on a permission prompt for the send tool has delivered no report**: it
takes *Blocked workers* in the ordinary way, and a comment's footer naming the session
never stands in for one.

## Releasing a session

**A session has returned when its record says so** — `status_bucket` no longer `WORKING`
and not blocked, never `session_status` alone. An `IDLE` session whose record still reads
`WORKING` is between turns. What it returned is its report, or, where it stopped before
any PR existed, the outcome its `post_turn_summary` names. A gate session's missing note
is its caller's to act on, not a reason to hold it.

### Condition 2 on this tier

**What the session's report is**, naming the head it pushed, or that it pushed nothing
and the head it found:

- its message to this run, as this run wrote it to its state; otherwise
- the report it recorded on its PR, or a gate session's note on its assigned ref; or
- for a task that opens no PR, its final message, which `post_turn_summary` carries.

**Only a report this session delivered or named counts**: a message whose
platform-supplied sender is that session, or a URL in its final message, read from its
own record. **Never a footer naming the session**, which anyone can paste
(`references/posting-identity.md`).

Nothing is stranded when any one holds:

| case | holds when | not when |
|---|---|---|
| **deliverable on the remote** | the head its report names as pushed is reachable; for a review session, the review or comment it named is on the PR, looked for among issue comments as well as reviews; for a gate session, its note is on the head and ref assigned it, or there is none | a head it only *found*, unless its outcome is `NO_CODE_CHANGE` |
| **charter finished** | its PR has merged or closed | — |
| **never produced work** | no branch and no commit of its own, and the runtime shows no staged or uncommitted files in its session | a missing branch alone, or a file field the runtime does not expose |

**The residual is accepted**: edits made after the reported push, uncommitted files a
delivered worker's session still shows, and anything held for a merged or closed PR are
lost at archival, and are no reason to hold it. A watching worker pushes many times, so
archive it only between passes.

### A mismatch

**Where none of the three holds, work may be stranded: keep the container.** Where the
channel is present, ask the worker to commit everything, push and report the head; it
worked only when the named commit becomes reachable, the remote head compared with the
one recorded before the ask. A branch existing proves nothing. A mismatch this does not
close is `NEEDS_USER`, naming the session, what it reported, what the remote shows and
whether the ask was made, and is held as `held-workers.md` says.
