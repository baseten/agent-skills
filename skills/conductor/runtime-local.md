# conductor — the local runtime

Part of `conductor`'s contract for a **local** conductor — any session not
holding `create_session` (`SKILL.md`, *Runtime*) — read at startup, and again
whenever its text is not in context, after a clear or a compaction, before the
next session operation. Every operation
a step of `SKILL.md` names takes its route from this file, and its rules bind a
local conductor only; a cloud conductor never reads it. `SKILL.md` points here
from *Runtime* and *Rules*, and `retire.md` does, and its rules assume
`SKILL.md` has been read. The reasoning is in `NOTES.md`, under *Runtime*.

## Routes

**This session's id** is, in the app, its `local_…` id (`get_session` `self`),
and from the CLI, its name.

**A local create tries, in order, and falls through silently**: `start_session`
where this session holds it, then the CLI. **It never asks the owner which**: the
owner chose the work, not the plumbing. `start_session` comes first because its
run is in the owner's sidebar, opened, steered and stopped by them directly,
reports back to this session when it ends a turn, without polling, and has its
worktree managed and archived with it. **Each attempt is confirmed by listing
sessions, never by its exit or output**: a failed `claude --bg` can exit cleanly
having started nothing. An attempt not listed — listed once more before moving on,
so a slow listing never doubles a run — falls through; where none is confirmed,
the dispatch failed, and the report names each route tried. **The ledger records
each run's route, `app` or `cli`**, and every later operation on it takes that
route's column below: the other's tools do not find it, and a live run read the
other way looks gone. A conductor with runs of both lists both. **A `cli` run
under an app conductor has no channel back to it**, since it can send only
`SendMessage` to a CLI name: the ledger records its channel absent, and it is read
from the forge, as `SKILL.md`, *2. Ask*, reads any absent channel.

| operation | local, `app` | local, `cli` |
|---|---|---|
| this session's record | `get_session` `self` | its row in `claude agents --json` whose `pid` is `$CLAUDE_PID` |
| list | `list_sessions`; a row's `startedBy` names the session that created it, its repository is its `cwd`'s checkout | `claude agents --json`; a row names no parent and no repository — its repository is its `cwd`'s checkout |
| read one | `get_session <id>` (`isRunning`, `permissionMode`), and `list_events <id>` for its last turns, where a held prompt's literal tool string is read; where they do not show it, the item says so and links the session, whose open prompt shows the owner that string | its row — `status`, `state`, and `waitingFor`, which names a held permission prompt — and `claude logs <id>` for its last lines, the source of a held prompt's literal tool string and command, read there before the item is raised; context usage unread |
| create | `start_session`: `initiation` `user_asked`, the owner's go being the ask — never `offer`, which puts a card to the owner and waits; `context` `fresh` with its `background`; `cwd` a trusted checkout of the repository; `use_worktree` true; `name`, `title` and the prompt. It returns the `local_…` id; its mode is this session's `permissionMode`, which the dispatch go's question names where it prompts for nothing | `claude --bg -n "<title>" -w <name> --model <model> --permission-mode <mode> -- "<prompt>"` in a trusted checkout of the repository — none found, report it and dispatch nothing — `<mode>` this session's own, which the operator names where it is unknown — a mode that prompts for nothing is the operator's choice, never this skill's, and where it is one the dispatch go's question says its runs meet no permission prompt; it prints the id, and the session outlives this one |
| title | `title` at creation | `-n` at creation, never after: a run's wrong title is reported, and this session's own is the operator's `/rename`, asked once |
| message | `send_message` to its `local_…` id | `SendMessage` to its name as `ListAgents` lists it, where listed and in this session's permission mode — a session in another mode holds messages for approval; to a cloud run, `claude -p "<message>" --cloud <id>`, one-way |
| open, for the owner | its sidebar entry, its record's `link` | none: named `local <id>`, opened with `claude attach <id>` |
| release | once every condition archiving takes holds, as for `cli`: `archive_session <id>`, which archives its worktree with it | once every condition archiving takes holds — a `RUNNING` session, `status` or `state` `working`, is never stopped here — `claude stop <id>`, then `claude rm <id>`, which deletes its worktree; its uncommitted work is read with `git -C <its cwd> status` |
| check-in | one one-shot `CronCreate` | one one-shot `CronCreate` |

**`claude rm` refuses while unpushed commits remain**, offering a
`--discard-unpushed` value: never pass it — that work reaches a remote ref first
(`SKILL.md`, *6. Dispatch*, *Retire a finished run*). **A local check-in lives only while this
session's process runs**: it fires only when the session is idle, never catches up,
and dies with the terminal, a crash or a reboot, nothing firing while the machine
sleeps — the ledger says so, and the restart re-arms it. **Local runs address this
conductor by its id**, its name from the CLI: a CLI conductor that exited is restarted by the
operator with the restart prompt (`context-clear.md`, *The routine*) under that name (`claude -n`);
a run whose push failed meanwhile has ended its pushes, though status requests still reach it.

**A CLI conductor's gos and releases, a reviewer's go aside, are the owner's to post**: its
runs know it only by a name (`references/conductor-exchange.md`, *A conductor's word*). Each is
drafted in full, and its run dispatched, or told, once the posted comment is read there.

**A run is known by which session created it here too** (`SKILL.md`, *1. Sweep*, step 2):
in the app a row's `startedBy` is that session. **A CLI listing carries no provenance**:
there a session the ledger does not record is doubtful, never asked for status, until the
owner's go adopts it. **No local title can change after creation**: a wrong one is
reported. A held push or prompt is read as *read one* above says. A stale run's version
from a run in the cloud (below) is `not reported`, unless a state block it posted on the
forge carries one.

## A run in the cloud

**A local conductor sends a run
to the cloud** only where the owner says so — in the invocation, or in that run's go
(`runtime: cloud`) — and its ledger row records it. `claude --cloud` starts a
session only interactively, so the owner starts it, from the prompt drafted in
full as `dispatch-prompt.md` says, its opening text and the owner's limits whole —
still naming this conductor, so its questions go to their sites — and
gives its id, recorded as dispatched. Its channel is one-way, the session unable to
answer: it gets relays but no status request, its own sends fail, its stream is read from the forge as an absent channel's
is (`SKILL.md`, *2. Ask*), and the owner archives it on claude.ai.

**A local conductor's cloud run** is listed among the runs ready to retire
(`SKILL.md`, *6. Dispatch*, *Retire a finished run*) only once every condition the
forge and its last state block show holds, and is offered for the owner to archive
on claude.ai: the option says its `RUNNING`, live-worker and uncommitted-work
conditions are unread here, and that the owner archives it only once claude.ai
shows it idle with nothing uncommitted or unpushed.
