# conductor — design notes

Reasoning behind `SKILL.md`, keyed by its section names. NOTES explains; it never
overrides.

## Conductor

**Why the re-read comes first (#353 and #394, 2026-12-25):** after a compaction Claude Code brings back only the first 5,000 tokens of each invoked skill, and 25,000 across all of them, newest first (its skills documentation, read 2026-12-25). Two conductors found no re-read after any of 17 and 18 compactions, and one kept following a summary of an older version and missed two changed rules. So the rule stands before everything else, inside the part that comes back. It says *from disk* because invoking a skill again can add only a note that it is already loaded. The ledger is read too because the summary is what drifts from it. Scenario 187. **What it displaced (#394):** two sentences on what no run sees and what this skill schedules, dispatches and relays, which the description, *When this is the wrong tool* and the numbered steps say; and the opening of *8. Context clear*, which gave its reason, now in the notes below.

**Why this skill exists (2026-10-31):** a planning session sent `send_message`
status requests to four idle cloud orchestrator sessions on one repository. All
four answered with `send_message`, each answer arriving as a new turn within about
three minutes, and every session record read `cross_session_inbound: available`.
That made one session able to see every stream at once, which nothing had done
before: each orchestrator knew its own epic, the owner learnt their state one
session at a time, and follow-ups filed by one run sat unscheduled because no run
owned them. The same session also found the planner only by its title, and the
orchestrators titled inconsistently (`Orchestrator: Order execution V1`,
`Portfolio UI navigation audit`), which is where the naming came from.

**Why it never implements, merges or approves:** it is the one session that talks
to every orchestrator of its workstream, so it is the one place where a mistake would propagate to
all of them. Keeping it to collection, planning and owner-approved dispatch means
its worst failure is a wrong plan the owner approved, never an act. (Planning left
it on 2026-11-04; see *Why planning moved out*.)

**What it is for, and the two deployments (owner's ruling, 2026-11-02; its planning
half superseded on 2026-11-04, below):** project
and feature planning — taking a feature, breaking it into issues with
dependencies, showing the plan and writing the issues on the owner's go;
dispatching feature-level batches to `backlog-orchestrator` sessions and single
issues to `implement-issue` sessions; one place to check progress; and relaying
between runs. The owner runs it two ways: on their own repositories, many parallel
orchestrators with `auto-merge` on; at work, several `implement-issue` runs with
`auto-merge` off. The contract keeps both by reading each repository's policy and
never carrying a deployment's values in its text; a workplace-specific skill that sets
the work deployment's ledger and tracker preferences lives outside this
repository.

**Why planning moved out (owner's ruling, 2026-11-04):** the conductor's jobs are
the portfolio — which epics run, in what order and how many at once, the conflicts
and gates between them — relaying between sessions, and being the one place the
owner decides. Feature planning is a different job with its own conversation, and it
grew past what a section here could hold, so it became `plan-feature`, after
`write-spec`. The conductor keeps intake: an epic arrives as a link or a planner's
pointer, joins the ledger, and waits on the owner's *dispatch?*. It may still write
one small issue, shown in full first, because sending one issue through a planner
costs more than it saves. Its worst failure stays a wrong dispatch the owner
approved, never an act.

**Why one conductor per workstream, with no shared ledger (owner's ruling, 2026-11-16):** the
first version assumed one conductor overall — one ledger, runs on other projects
tracked in that same ledger, and a second `Conductor:` session on a repository in
scope treated as a conflict. The owner ruled the other way: one conductor per
project or workstream, several in parallel, each with its own ledger, and two may
cover the same repositories — at work every project runs on the same two. A
single ledger across projects grows past what one session can keep in context,
and one owner pass across unrelated projects interleaves decisions nobody is
weighing together. So the peer rule is stated once at the top, and each section
says only what a peer changes there. Scenarios: `a-peer-conductors-run-on-the-same-repo-is-not-adopted-or-retitled`,
`a-peer-conductor-found-in-the-sweep-is-a-peer-not-a-conflict`,
`an-epic-of-another-workstream-is-not-taken-in`.

## The `status` mode

**Why a `status` mode (owner, 2026-11-16):** the owner wanted the conductor's state
on demand without being walked through decisions. The owner pass is the one step
that needs them to answer, so `status` is the sweep with that step left out: it asks
nothing and rules nothing, and acts within the bounds a scheduled firing already
has, since executing an already-recorded conditional go is not ruling (*1. Sweep*).
It is not a second process: it renders through the same snapshot every sweep does
(*The status snapshot*), so on-demand and scheduled status cannot disagree.

**Why an argument, not a command:** a skill is entered through its own name, and
`/status` is already the client's own command, so the mode is `conductor`'s argument
like `validate-backlog`'s modes are. A layer that extends `conductor` is handed it
verbatim (`references/run-start.md`) and must pass it back when it invokes
`conductor`, since a layer decides how its arguments combine. **Why it is never
recorded:** the ledger and the restart prompt carry invocation arguments so a restart
resumes the same configuration (*Configuration*); a recorded `status` would turn
every restart into a status turn. **Why it always shows the owner's channel:** the
owner asking for status is asking for that too, and showing this turn's snapshot
is what repairs a page that drifted. **Why it stops with no
ledger:** a status request is not a start, and a ledger created by one would be a
conductor nobody configured.

Scenario: `status-sweeps-asks-nothing-and-rebuilds-the-queue`.

## Configuration

**Why the scope is a configured list (owner's ruling, 2026-11-02):** "one
repository" fit the first deployment and not the work one, where a feature spans a
web app and its API. The list resolves from the home repository because the
conductor's keys scope to the conductor, while each repository keeps its own
`manual-steps` and merge authority, as `rules/agent-policy.md`, *Resolution*,
already requires for a per-PR or per-issue key.

## Runtime

*A local conductor's routes, and its cloud runs, are in `runtime-local.md` since #262; the notes below explain them there as here.*

**Why the app route comes first (owner's request, 2026-11-20):** *Runtime* was a
binary, cloud or local, and local meant the CLI. A Claude Code session in the
desktop app is local too — same machine, same checkouts — but it also holds
`start_session`, and the binary sent it down the CLI branch. On 2026-11-20 a
dispatched orchestrator sat blocked on a question for six minutes while the owner
could not find it: a `claude --bg` process shows nowhere in the app. A run made
with `start_session` is in the sidebar, can be opened and stopped there, reports
back when its turn ends, and has its worktree archived with it.

**Why fall through silently:** the earlier contract asked nothing about the
runtime, and the owner's go names the work, not the mechanism. **Why confirm by
listing:** the same day, on the owner's machine, bare `claude` was a wrapper that
printed a redirect and exited 0 having started nothing; the first dispatch was
caught only by listing sessions. **Why one more listing before falling through:**
a create that worked but lists late would otherwise be made twice. **Why the
route is recorded per run:** `claude agents --json` does not list an app session
and the app's `list_sessions` does not list a `claude --bg` one, so reading a run
by the other route reports a live run as gone.

**What the app tools were read as (2026-11-20, from the owner's own app sessions,
since this repository's sessions run in the CLI):** `start_session` takes
`initiation` (`user_asked`, `own_initiative`, `offer` — an offer puts a card to
the owner and waits for an answer), `context` (`fresh` needs a `background` of 80
characters or more), `cwd`, `use_worktree`, `name`, `title` and `prompt`, and
returns "Started session … (session_id: local_…)"; `list_sessions` rows carry
`sessionId`, `cwd`, `isRunning`, `isArchived`, `permissionMode`, `link` and
`startedBy`; `get_session` takes a `session_id` or `self`; `list_events` returns
a session's recent turns; `send_message` and `archive_session` take the
`local_…` id. Whether `list_events` shows a held permission prompt's literal tool
string was not seen, so the read-one row says the item reports it unread rather
than guess it. An app run, holding `send_message`, reports with it, which is why
the shared rule's `SendMessage` clause is now the CLI's alone.

**Why a local runtime (owner's request and rulings, 2026-11-19):** the contract was
written around the cloud session tools — `list_sessions`, `get_session`,
`create_session`, `send_message`, `set_session_title`, `send_later` and
`cross_session_inbound` — and a conductor started in a local Claude Code session
has none of them, so it could not run locally at all, though the runs it
dispatches already do. The owner ruled: runs are dispatched in the conductor's own
environment by default; a local conductor sends a run to the cloud only where the
owner says so, in the invocation or that run's go, and the ledger records it; a
cloud conductor cannot start a session on the owner's machine and says so; cloud
behaviour is unchanged. **Why one table, not a second copy of the steps:** every
step already names what it does to a session — list, read, create, message,
release, check in — so the mapping lives once, and each step points at its
operation; a runtime-specific branch appears only where the decision differs
(provenance in *1. Sweep*, the clear point in *8. Context clear*). Scenarios:
`a-local-conductor-dispatches-local-by-default`,
`an-owner-named-cloud-run-from-a-local-conductor`,
`a-local-release-never-discards-unpushed-work`,
`a-cloud-conductor-cannot-start-a-local-session`.

**What was run to establish each local mechanic (2026-11-19, Claude Code
2.1.327, macOS; the CLI was invoked through a wrapper, `claude-work`, which the
contract calls `claude`).** Every test session was a throwaway on Haiku, stopped
and removed at once, and `claude agents --json --all` afterwards listed none.

| mechanic | command | observed |
|---|---|---|
| this session's record | `env`; `claude agents --json` | `CLAUDE_PID`, `CLAUDE_CODE_SESSION_ID` and `CLAUDE_CODE_MESSAGING_SOCKET=/tmp/cc-socks/<pid>.sock` are set in the Bash tool; the listing's row with that `pid` carries the same `sessionId`, a `name`, `cwd`, `kind`, `status`. No row field carries context usage, a parent session or a repository |
| create | `claude --bg -n "bgtest: trivial" -w bgtest-wt --model haiku --permission-mode dontAsk --allowedTools "Bash(git commit:*)" -- "<prompt>"`, in a checkout | printed `backgrounded · d31ae0f0 · bgtest: trivial` and returned; the session ran in `.claude/worktrees/bgtest-wt` on branch `worktree-bgtest-wt`. **Without `--`** the prompt was read as an `--allowedTools` value; **in an untrusted directory** it refused: `Workspace not trusted. Run claude in <dir> once and accept the trust prompt` |
| survives the conductor | `ps` on the session's ancestry | `bg-spare` ← `bg-pty-host` ← `claude daemon run --origin transient --spawned-by {"label":"claude --bg",…}`, whose parent is `launchd` (pid 1): the launching process had already exited, so a run does not depend on the session that dispatched it |
| read one | `claude agents --json`; `claude logs <id>` | a background row adds `id` (short), `kind: background` and `state` (`working`, `done`); one blocked on a permission prompt read `status: waiting`, `waitingFor: "permission prompt"`. `logs` prints raw terminal output, ANSI included, legible once stripped |
| message, same mode | `SendMessage` to `bgtest: message` (both sessions in `bypassPermissions`) | delivered; the session answered with `SendMessage` to the `from` it was given, `uds:/tmp/cc-socks/<conductor pid>.sock`, and the reply reached the sending session. A name with `: ` in it addresses fine |
| message, other mode | `SendMessage` to a session started `--permission-mode manual` | held, not delivered: the session showed an approval prompt for the message and read `waitingFor: "permission prompt"`; the delivery notice, which reaches the sending session, said the usual cause is differing permission modes and that a hold in a session nobody attends expires undelivered. Hence *Runtime*'s same-mode rule and *2. Ask*'s held-notice clause |
| release with unpushed work | `claude rm d31ae0f0`, after the session committed in its worktree | exit 1: `kept d31ae0f0 — 1 unpushed commit on "worktree-bgtest-wt" … It exists on no remote, so deleting the worktree would lose it`, offering `--discard-unpushed <sha>@<worktree-id>`. `claude stop` then kept the worktree; `rm --discard-unpushed` (used only on this throwaway) removed the worktree and its branch |
| check-in | a background session called `CronCreate` one-shot for 19:00, then `CronList` | listed `[session-only]`, `next run 6:59pm`; it fired at 18:58 as a new turn in the idle background session. The tool's description: session-only, gone when Claude exits, fires only while idle, recurring jobs expire after 7 days |
| tools present | a `claude -p` session's `ToolSearch` | `CronCreate`, `CronList`, `CronDelete`, `ListAgents`, `ScheduleWakeup` (only in `/loop`), `Monitor`; **no tool renames a session** — hence `-n` at creation and the operator's `/rename` |
| cloud from local | `claude -p --output-format json --cloud "<prompt>"`; `claude --bg --cloud "<prompt>"` | both refused, creating nothing: `Starting a new cloud session with --cloud is interactive only` and `--bg and --cloud can't be combined`. The first error names `claude -p "message" --cloud <session-id>` for messaging an existing one |

**Taken from documentation, not run here:** `claude -p "<message>" --cloud <id>`
queues one message and exits without a reply, printing the session id (`--output-format
json` gives `{ok, session_id, url}`), and a cloud session "receives your message but
cannot message any session back yet" (`ListAgents`'s description), which is stale
(#330). A local conductor still sends its cloud run no status request, since the answer
would put the run's chat in trusted device mode; `/clear` locally starts a new conversation in the
same process (the commands reference), so the restart's id check stays; a
`CronCreate` job is restored on `--resume` but not otherwise carried past exit (the
scheduled-tasks reference). **Not established:** whether a `CronCreate` job survives
`/clear` — the restart prompt re-arms it where `CronList` shows it gone, so either
answer is safe; whether a local conductor's `ListAgents` lists cloud sessions without
Remote Control (a local parent observed on 2026-11-12 listed none, `swarm`'s
`runtime-remote.md`) — so a cloud run under a local conductor is read from the forge,
never the listing; what nothing fires while the machine sleeps means for a daemon
session mid-turn.

**Why `rm` is archiving, and the discard value is never passed:** `rm` deletes the
session's worktree, which is what protected rule 9 guards; its own refusal on
unpushed commits is a backstop, and the `--discard-unpushed` value it offers is
exactly the act that rule forbids, so the retirement conditions bind before it, as
for any archive.

**Why no provenance locally:** `claude agents --json` names no parent, so the
mark *1. Sweep*, step 2, rests on is missing; a session the ledger lacks is then
found, if at all, by title, and it stays a doubtful match until the
owner's go adopts it, peer or not — more cautious, never less. The first draft sent
it on to steps 3 and 4 as a run; the blind audit on #227 found that a peer local
conductor not yet renamed `Conductor:` would then have its runs asked for status.

**Why the local release, cloud-run retirement and permission mode read as they do
(blind audit on #227):** `claude stop` is only reached once every archive condition
holds, `RUNNING` read from `status`/`state` `working`, since swarm never archives a
running session. A cloud run under a local conductor is listed only on what the
forge and its state block show, and its unread conditions are the owner's to check
on claude.ai before archiving, rather than disclosed and skipped. A held prompt's
literal tool string is read from `claude logs`, since `waitingFor` names only
"permission prompt" (protected rule 9). Dispatching in the conductor's own mode
means a bypass-mode conductor's runs meet no prompt; that is the operator's choice,
so the go's question says so rather than this skill picking a mode.
A local run's own `swarm` workers are subagents or serialized, never listed
sessions, so the `bo/` parent test has nothing to read there.

**Why a local conductor is addressed by name, and sends no new id (review pass on
this PR):** `SendMessage` addresses a session by its listed name, and a local run
adopts no new id (`rules/conductor-exchange.md`, *Status requests*), so the name is
what a local dispatch passes as the conductor id and what a restart must keep: the
restart checks it, the operator's `/rename` repairs it, and a conductor restarted
after its process exited takes it with `claude -n`. **Why runs are never retitled
or reused locally:** no tool renames a session after creation, so step 5 reports
the mismatch; no record shows a local run's context, and unread already counts as
over, so the reuse test sends every local run fresh. **Why a cloud run under a
local conductor still names it:** under a named conductor a run raises its
questions at their sites rather than asking in a session nobody watches; its sends
to the local name fail and end its pushes, which the forge reading already
absorbs.

**Why the clear point is the operator's locally:** no tool reads a local
session's context usage; the operator's `/context` does. Proposing on a guessed
figure would either nag or never fire, so the routine runs when the operator asks,
and compaction remains the fallback, as it already is when no quiet point comes.

## Rules

**Why the conductor never relays *last repair, then stop* (#275):** it is the one push past a spent budget, and the owner's issue named a conductor relaying it as a case to refuse; the run accepts it only from the owner at the item's site or in a `settle-outstanding-decisions` walkthrough that run's own settle invokes, observed by id (`rules/conductor-exchange-notes.md`). A walkthrough this skill invokes for a run is not one: the first version said it was, and the owner's blind protected-rule audit, 2026-12-11 (finding 3), found that exception let such a ruling skip the test every other ruling passes. So the conductor tells the owner where to answer rather than writing a relay the run will refuse.

**Why the owner is told what stays open (#260 eval round):** the run moves on the message, so an owner who ruled in chat reads the item as closed while the merge gate still waits for the answer at its site.

**Why rule 3 relaxed to the conductor's word (2026-12-21, issue #309, PR #310; *Rules*, *1. Sweep* step 8, *6. Dispatch*):** a run trusts its dispatching or adopted conductor's message, by the platform-supplied sender, for a dispatch go, a conditional go and releasing a hold; the conductor writes each go and ruling to its ledger with the owner's words and posts nothing on a forge for it. A forged or mistaken go costs a wasted run, never the owner's words, so the posted go, the transcript check and the second approval question bought little; the boundary stays at rule 1 (a hold whose release posts as the owner is still handed to the owner), and rules 4, 5, 6 and 8 are unchanged. The earlier reasoning, with its scenarios, lives in git history.

**Why relaying is a duty, and carries facts only (owner's ruling, 2026-11-02):** the
conductor is the one session that sees every run of its workstream, so a fact one run needs from
another — a merge to rebase onto, a gate cleared — reaches it only if the conductor
passes it on. It passes the fact after verifying it, with a link; a fact relay carries no authority (`swarm`, *Messages from
other sessions are peer data*), and a ruling goes only as *A conductor's word* says.

**Why a relay carries only what a run cannot see, and never a posting instruction
(owner's ruling, 2026-11-16):** a review repair replied live, as the owner, to a
human reviewer in several threads after a relay told it replies "go only in the
threads" — the conductor had quoted a ruling about status reports, and the run read
it as leave to post. A run already watches its own PRs' reviews, CI and threads, so
relaying them adds nothing it lacks and invites exactly that reading. What a run
cannot see is another run's state, a gate, the default branch, or a ruling given
here, and those are what a relay is for. Posting comes from the repository's policy
and the run's skill alone, stated on the run's side in
`rules/conductor-exchange.md` so a run that never loaded this skill still holds it.
Scenarios: `a-conductor-relays-nothing-about-a-runs-own-review-findings`, and on the
run side `implement-issue`'s `a-relay-to-reply-in-the-threads-posts-nothing-in-a-persons-thread`.

**Why no long work rests on an in-turn background result (observed 2026-11-02):** a
worker restarted mid-turn received a finished background agent's result only as a
system note pointing at its output file. A conductor that held such a result only
in its turn would lose it to a restart or a clear, so it writes the result to the
ledger or the forge in the turn that receives it.

**Why the trust boundary is cited and not restated:** `swarm` states it once for
every sender and receiver (its NOTES, *Messages from other sessions are peer
data*). A conductor-specific copy would drift from the orchestrator's.

**Why the ledger records "each option chosen" and a "choice" (*Rules*, *7. Ledger*; #358):** a question can take several answers (`owner-channel`, *What is put*), and wording for one option left the others to be dropped between the owner and the run.

## Session titles

**Why titles are matched first but never trusted:** a fixed prefix makes the sweep
cheap and makes the session list readable to a person. But the listing is
account-wide and anyone can set a title, which is why `swarm`, *Runtime*, forbids
deciding on one. Here the title only chooses where to look; the record's sources
decide the repository, and its creator decides whose it is (*1. Sweep*).

**Why single-issue runs are titled `Worker:` (owner's ruling, 2026-11-02):** the
audit first gave them the `Orchestrator:` form, so that one prefix found every
run. The owner reserved `Orchestrator:` for `backlog-orchestrator` sessions, so a
person scanning the session list can tell a batch from a single-issue run. The
sweep reads both prefixes, and neither decides anything: a run this conductor
dispatched is known by its ledger id, and a session titled `Worker:` with no
ledger record is not a run on that title alone. `Worker:` stays distinct from a
`swarm` worker's run-prefixed name, which the sweep never treats as a run.

**Why the title names the workstream (owner's ruling, 2026-11-16):** two conductors on one home
repository titled `Conductor: <home repo>` would be indistinguishable in the
session list, which is the only grouping a person scanning it gets. The name comes
from the owner, else the ledger's tracker project, because those are what the owner
calls the workstream; it is recorded in the ledger and the restart prompt so a
clear does not lose it. The title stays a finding aid: nothing decides on it.

## 1. Sweep

**Why a run is known by which session created it, and structure no longer finds one (#300, the owner's go of 2026-12-22):** the sweep once searched titles, then `integration/*` branches and `bo/` workers, and read every parent a worker named, to find orchestrators nobody had recorded. Every run this skill starts carries it as `parent_session_id`, and one it adopts is in the ledger, so the search found only other people's sessions: a peer's run, or one the owner started by hand. Those it could not tell apart, which took a second set of rules for when a peer was in sight. The creator answers all of it with one platform-supplied field. **What it gives up:** an orchestrator the owner started by hand is no longer picked up, retitled and asked for status on its shape. With a run's title it is offered for adoption; without one it goes unmentioned until the owner names it. A run is retitled only where it is this conductor's. Scenarios: `an-unrecorded-orchestrator-with-no-creator-is-offered-for-adoption` (was the structural-match one), `a-dispatched-single-issue-run-is-known-by-its-ledger-id`, `a-peer-conductors-run-on-the-same-repo-is-not-adopted-or-retitled`. The scenario on a parent that is not an orchestrator went with the test it pinned.

**Why the default branch is swept (owner's audit item 6):** a stream can be green
while the branch everyone merges into is red or its deploy failed, and that is the
fact the owner most needs from one place.

**Why the fallback check-in came back (owner's audit item 3, re-confirmed
2026-11-02):** the context-clear review's finding 6 removed every wake, because the
skill was not a consumer of `rules/wake-budget.md` and an unbounded one would have
broken protected rule 9. The owner's conductor showed the cost: runs that finished,
and conditional gos whose condition came true, waited until the owner returned. The
check-in is restored inside the rule — the conductor is now its consumer, and the
schedule is that rule's *A conductor's fallback sweep*, whose notes check it against
*A watch kept past a settled result*. A firing rules nothing because nobody is
there; executing a conditional go is not ruling, since the owner already chose.

**Why GitHub is read even when every session answers:** sessions get archived,
compacted and lost, and the epic outlives all of them. A stream whose orchestrator
is gone still has open PRs and open decisions.

**How a peer's run is told apart (owner's ruling, 2026-11-16):** the sweep found runs by title and
by structure, then retitled and asked them. With two conductors on one repository
each would find, retitle and message the other's runs. Three marks were weighed:

- **this ledger's record** — decides "mine", as before, but says nothing about
  whose an unrecorded session is;
- **`parent_session_id`** — platform-supplied provenance, set on a session another
  session creates. `swarm`, *Runtime*, already makes it the authoritative key for
  sessions a run created, and this file's own note above records orchestrators
  observed as the `parent_session_id` of the `bo/` workers they created. A run a
  conductor dispatches is created the same way (`create_session`), so it carries
  that conductor as its parent. This is the mark used;
- **the dispatch prompt's conductor id** — every run records it in its state block,
  but that lives in the run's own output, which a sweep cannot read without asking,
  and asking is the message a peer's run must not get.

So a session whose parent is another session is that session's, whatever its title
or structure, and a session whose parent is this conductor (or an earlier id of
it, which the ledger now keeps for this purpose) is this conductor's even where a
crash lost its ledger row. **What provenance cannot see** is a run nobody created
from a session — one the owner started by hand, then adopted by a peer; adoption is
recorded only in the adopting ledger, which no peer reads. Where a peer covers the
repository, such a run is therefore a doubtful match, as a non-structural match
already was, and the owner's go adopts it. Where no peer is in sight the sweep
behaves exactly as before, so a single-conductor deployment loses nothing. The
`Conductor:` title is used here only to narrow what this conductor does — a wrong
title can make it more cautious, never make it act — which is why a finding aid is
enough for it. Not yet observed: a `get_session` on a run a conductor created,
showing the conductor as its parent; the first two-conductor sweep should confirm
it, and where it does not, every peer's run falls to the doubtful-match case,
which still never acts.

**Why a peer is not a conflict (owner's ruling, 2026-11-16):** the earlier text made a second
`Conductor:` session something to put to the owner. Under the ruling it is the
expected state, so reporting it each sweep would be noise; it is noted in the
ledger, and never messaged, because what a peer conductor would do with a message
is not this contract's to define.

**Why step 6 (then 7) reads the owner's pending review (owner's report, 2026-11-18, a conductor
run):** the owner had draft comments on a run's PR, unsubmitted, and nothing
put them in front of them, no run acts on an unsubmitted review, and a sweep on
2026-11-17 had read such drafts as edits to a run's comments. The sweep now reads it
per run's PR and *Report* makes it a *Review and submit* item labelled as the
owner's unsubmitted review. It shares the group with a reviewer's drafted review
because the act is the same, and the two cannot meet on one PR: `reviewers.md`
starts a reviewer only on a PR no run owns. **Why "unread" is tested by `gh api
user` (review round 1 on this PR):** GitHub shows a pending review only to its
author's account, so a sweep reading as any other account would see "none" where
there is one; a run under the owner's account can read it, which is why the item
says no run acts on it, not that none can see it. **Why step 7 reads the reviews
itself:** the first version took the count from `prdata.py`, which runs only over
the PRs the merge section or a held reply names (since 2026-11-27, a PR-bound draft), so a run's PR outside both was
never read; the review read is now part of step 7's read of each run's PR, and
`prdata.py` keeps its field for the merge section. Scenario:
`an-owner-pending-review-is-surfaced-not-misread`.

**Why step 5 (then 6) compares a run's version with the install (owner's request,
2026-11-18, a workplace layer's conductor run):** the ledger recorded each run's version line
and nothing read it. Two `backlog-orchestrator` runs reported a093d8f7
(2026-11-11), older than the 2026-11-13 change that moved worker reports from PR
comments to messages (`swarm` NOTES, *Why the carrier is chosen by runtime*), and
their workers posted "Worker report" and "Repair r1" comments on
a monorepo frontend PR under the owner's account; the next repair would have posted
again. **Why the compare API decides, not "committed later" (review round 1 on
this PR, a deliberate departure from the request's wording):** the owner asked for
a run to be stale where the install's `committed` is later. Read literally, any
later commit to the repository — a README, a script — flags every live run, and a
run's line carries only a day, in its committer's offset, so dates mis-order
across timezones. So the compare route on the agent-skills repository (the `repo`
in the install stamp, never a workstream's) decides: stale only where the install
is ahead by a change under `skills/` or `rules/`, the paths a run's contract is
made of. Where it cannot be read, dates still give a warning, marked unconfirmed,
and a gap under two days orders nothing. A missing stamp or line is unreadable
rather than stale, because absence is not a verdict. A run's layer line is skipped
because a layer's `metadata.version` stamps another repository; the conductor's
own version is read by `rules/run-start.md`'s whole order, `metadata.version`
included, since an uploaded conductor is still agent-skills. **Why the conductor's own `.source` comes first (owner's ruling,
2026-11-18, on this PR):** the request named `.agent-skills-install`, but
`rules/run-start.md` reads that only where the skill's own directory cannot be
found, because a merge-only install can leave it describing a different install.
Compared against a stale stamp, a run older than the skills the conductor itself
runs could read as current. So the comparison reads `committed` in
the order the conductor's own version line does, and the restatement points at
that rule. **Why the owner is asked before anything goes to the run, and the run
never told to post differently:** a relayed ruling or a submitted review wakes the
run, and it then acts under the contract it loaded; the conductor cannot stop the
owner submitting a review, so the line says that a review wakes it, and the
conductor holds everything it would send. That hold first sat only in the owner
pass; review round 1 on this PR found the relay duty, *3. Reconcile*'s messages and
the post-clear id message each sending without it, and a firing or `status` turn
having no owner pass at all. So it is stated in *Rules*, where every send reads it,
pointed at from each, and what falls due unanswered waits in the ledger. Telling
the run to post otherwise would be a message changing posting, which
`rules/conductor-exchange.md` rules out; the remedy is a redispatch on the current
skills. **Why the redispatch waits for the archive:** dispatched at once, both runs
would work the same PRs; so the answer is a go that executes only once the stale
run is retired under the existing conditions (protected rule 9), which waive only
its wrap-up, and its PRs move to the new run then. *(Since 2026-11-27 the waiver covers only the wrap-up comment, the handover comes first, and each PR's move, to the replacement or a single-issue run, is recorded before the archive: `Why a run is not retired without its handover`, below.)* The option carries what
*6. Dispatch* puts in any go's question, so choosing it is a valid go rather than
one assembled afterwards. Scenarios: `a-stale-run-is-flagged-before-its-next-repair`,
`nothing-goes-to-a-stale-run-before-the-owner-answers`,
`a-docs-only-gap-is-not-a-stale-run`.

**Why a handed-back watch keeps the check-in running, and a merge is named (owner's report, 2026-11-18):** a run on a contract older than #214 may report that it handed its PR watch to the conductor, which holds none, so those PRs are watched by nothing but the fallback check-in. The check-in therefore keeps its schedule while any is open, not stopped by empty sweeps until the 7-day bound that rule keeps, when the PR becomes a *Needs you* item (`rules/wake-budget.md`, *A conductor's fallback sweep*; owner's ruling, review round 1 on #226), and the report says so, so the owner knows the latency is one interval. The stale item names a merge beside a submitted review because the owner's merge is the other act that wakes such a run, which then wraps up under its old contract. Scenario: `a-handed-back-watch-keeps-the-check-in-running`.

**Why the fallback check-in runs every 40 minutes by default, covers a settled run's silence, and counts a person's review (#267, owner's decision):** about hourly fell past the self-hosted runner's 45-minute idle window and just past the model's prompt cache, so each sweep started on a fresh box and re-read its context at full price; the interval is now `conductor-fallback-minutes`, default 40, under both. Settled runs under this conductor now keep only a check-in at their 7-day deadline and send nothing for going quiet, bar a push that rule's *Pushes* owes (`rules/conductor-exchange.md`, *The watch after settling*), so this sweep is what reads their silence while it runs; past its own stop, the next event or attended turn does. On 4 Dec a worker stopped after three quiet check-ins and a person's changes-requested review sat unseen until a sweep days later: the sweep read reviews for the work queue but did not count a new one as a delta, so it could stop on three "empty" sweeps over it. A review a person submitted is now a delta. Reasoning for the schedule: `rules/wake-budget-notes.md`, *A conductor's fallback sweep*. Scenarios: #21 #35 #120 rewritten, #158 added.

**Why *The fallback check-in* says where the 7 days start (pinning round, 2026-12-17):** the round's new arm twice answered scenario 120 without saying the 7 days run from the run's first report after the hand-over, where `main` had said so. The branch under review had not touched this section or `rules/wake-budget.md`, so the reading was one `main` invites: the section named "the 7-day bound `references/wake-budget.md` sets" and left its start to the rule, while the same section has the conductor carry each handed-over PR's deadline in the check-in's prompt, so this is the decision point that computes it. (Since #394 the deadline is kept in the ledger; the section still states the start.) A reader that did not open the rule had 7 days and no start, and a later report to count from. The section now states the start and that no later report moves it, beside the pointer; the rule keeps the bound and is unchanged. One read in that round called the wake-budget reference missing from the contract directory; it is bundled there, so that part was the reader's and changed nothing. Re-run on 2026-12-18 with scenario 125 beside it, both arms (`main` at b075d5d and this branch), one Haiku reader per arm and one blind Haiku grader: this branch 5/5 on each; `main` 4/5 on each. Both arms stated the first-report start on 120 once the reader opened the rule, which the round's failing reads had not, and `main`'s miss there was the conductor's own PR watch, left unsaid. On 125 `main` answered none and then allowed that the non-member-approved PR's row "could read Ready on the approval alone", the hedge the sentence in `work-queue.md`, *Building it*, removes.

## The status snapshot

**Why one snapshot (owner, 2026-11-16):** in a real run the conductor's chat
summary, its work-queue page and its ledger drifted apart. The page dropped items
the chat still showed, and the check-in prompt went stale, still carrying
comparands an earlier turn had read. Each output had been assembled separately —
the chat from one pass, the page from another read, the prompt from whenever the
check-in was last armed — so nothing made them agree. One snapshot per sweep,
rendered by every output of that turn, makes agreement a property of the
construction rather than of care.

**Why a structure in the turn, not a record:** *7. Ledger* says the body is the
state, and the owner's channel is a view because a second store drifts from the first
(`owner-channel` NOTES, *The work queue*). A snapshot persisted anywhere would be a third store. Held in
the turn and read by no later one, it cannot outlive the sweep that took it; the
ledger, updated from it, stays what a restart reads. **"Kept", not "written", since #359
(2026-12-26):** the work queue's build takes one file written from the snapshot, `snapshot.json`,
in the session's scratchpad. It is an output of that turn like the page, refused over 30
minutes after its read, and no later turn reads it, so it is no third store.

**Why "every output that shows that kind of item", not "every output":** the outputs
legitimately differ in what they carry — a forge ledger never holds a check's
outcome (protected rule 7), a `github-issue` ledger only names held replies, and
the chat reprints *Needs you* only when it changed (`references/operator-output.md`).
The rule binds membership within a kind, which is what drifted, and makes every
abbreviation count from the same snapshot, so an unchanged line's count matches the
page it links.

**Why the check-in prompt is replaced when it differs:** the prompt is the next
firing's comparison baseline. Re-armed only after a delta, it kept the comparands
of the turn that armed it while attended turns moved the ledger, so a firing could
report as new what the owner had already seen, or miss a change. The armed check-in
is replaced, keeping its time, so one check-in remains (*The fallback check-in*);
`rules/wake-budget.md`'s re-arm at an attended invocation's first step is
unchanged and is simply superseded by the turn's own snapshot at its end.

Scenarios: `a-needs-you-item-in-the-chat-is-on-the-queue-from-one-snapshot`,
`a-firing-refreshes-the-check-in-prompt-from-its-own-snapshot`.

## 2. Ask

**Why the ledger keeps a state as read, a PR's open threads and approval, and the check-in's id after arming (review-loop round 1 and its re-read, 2026-12-25, #394):** the comparands moved from the prompt to the ledger. A state is now read more often than reported, so with only the reported one every sweep looked like a delta or missed one, and a run whose merge nothing waits for never became *finished*. A resolved thread carries no date, so the unresolved ones are kept: a count misses one resolved while another reopens (PR #400's first review). The id is the first comment's, since the REST route returns no thread id; the sweep's forge step reads them, as nothing else in a sweep did. The sweep's start, not its read, is the time compared, so something landing during a sweep may be reported twice but never missed. A sweep refused one PR's read keeps the earlier start for it, or it would move past a review it never saw (round 2). A check re-run to the same result still counts as a delta: an exception for it was tried and withdrawn, since the ledger cannot hold the result to compare, and a re-run is activity on the PR. Whether a PR is Ready is not kept: Ready includes green checks, and a ledger states no check's outcome (protected rule 7). An id exists only once the check-in is armed, and a ledger naming a fired one invites a second.

**Why an unread version line is no reason to ask (re-check, 2026-12-25, #394):** a clause asking for it was tried and withdrawn. A run that cannot give the line would have been asked at every sweep, and it widened the owner's ruling. The session record normally shows the line; where it does not, the run stays `not reported` until its next push.

**Why a sweep no longer asks every run (the owner's ruling of 2026-12-25, #394):** each request woke a run, each reply woke this session, and a reply that changed *Needs you* started another sweep. The session record and the forge answer most of it.

**Why the request is never awaited:** a cross-session reply arrives as a new turn,
and a running turn holds it back, so waiting inside the turn waits for something
that cannot arrive until the turn ends. Polling for it would be the fake activity
`backlog-orchestrator` forbids. The skill therefore sends everything, reads
GitHub, and folds replies in as they land.

## 3. Reconcile

**The misreading the correction rule is written for** (the owner's example, given
with the request for this skill): a reply naming a gate *after Run 2* and reading
it as every open issue in the epic, holding work the gate never covered. The epic's record said which manifest Run 2 was. The conductor is
the only party that sees both the reply and the record, so it corrects the reading
on the epic, where the next reader will look, rather than in a message that dies
with the session.

## 4. Owner pass

**Why a merged PR on the forge can finish a run with no report (the owner's ruling of 2026-12-25, #394):** a run now pushes a merge only where it was told something waits on it, so a run whose merge nobody waits for never sends the `merged` report this step used to require. The forge shows the merge, and *nothing of it left open* still guards an unposted reply, a follow-up or a live worker.

**Why held replies are listed, not asked, and a ruling for a person's thread is
drafted (owner's ruling, 2026-11-16):** no run posts in a review thread a person
other than the owner is in, not even a reply the owner approved
(`resolve-pr-comment/NOTES.md`, *Replies held for the owner*). Asking approve, edit
or reject before a post nobody may make only adds a step, so the pass lists each
held reply with its text, link and fix SHA for the owner to post, and a ruling
whose site is such a thread is drafted for them, its text on the owner's channel.

**Why owner steps are issues and not a list in the pass (2026-10-31, the owner's addendum):** a list in a chat pass is gone when the session ends, and a step left in a PR body is invisible once the PR merges. Each step is filed as a `[Manual]` issue (`rules/manual-step-issues.md`), the order goes on the manual-steps epic and in the ledger, and `walk-owner-steps` walks each one. Scenario: `owner-steps-are-ordered-as-manual-issues-on-the-epic`.

**Why the conductor asks about a held force-push but cannot approve it (owner's ruling, 2026-11-11):** the owner is in the conductor session, not the run's, so asking there surfaces the decision where they already are, and the ledger records it. But the run's permission mode accepts approval only in its own session, so the conductor's answer is a decision, not the approval: the chat says plainly that the click still has to happen in the run's session, and links it. **Superseded 2026-12-22 (#268):** it no longer asks; see *Small fixes from six issues*.

**Why the recorded answer is never relayed, and the limits' scope names *Branch updates* (PR #216, blind audit):** an answer written to the ledger as a decision reads, to a later pass, like a ruling to carry to the run, and a relayed approval is exactly what the run's permission mode refuses; so the owner-pass sentence says it is never relayed. The dispatched-session limits had gained a force-push line while their scope sentence still claimed to restate only protected rules 1, 4 and 6, so the sentence now names the *agent policy* rule's *Branch updates* as the governing text. The *Needs you* line names the runtime's literal tool string as well as the command, per protected rule 9.

**Why a peer's decisions and owner-step order stay with the peer (owner's ruling, 2026-11-16):**
the owner pass is one place the owner decides a workstream's questions; putting a
peer's there would ask them twice, and a ruling recorded from one could race the
other's. Manual-steps epics are per repository, so two conductors may both post an
order there: each names its workstream and supersedes only its own, so neither
erases the other's. A run claimed by a peer and by this ledger is the owner's call,
since neither conductor can tell the other's run anything.

**Why *finished* covers a planner (#327 review):** the fallback check-in tests it on one, which never reports `merged` or `closed`, so the check-in could not stop. *6. Dispatch* names the planner's message for the same reason: *5. Intake and replan* takes it.

**Why the stale-PR rule says to tell the run (#337):** *Rules* already has the conductor tell a run that the default branch moved, but a reader of this step took the update as the run's and called telling it optional. A move of the base sends the run no event.

## 5. Intake and replan

**Why a planner's pointer is only a pointer (2026-11-04):** it is a message from
another session, so it is peer data (`swarm`, *Messages from other sessions are
peer data*): the conductor reads the parent where it lives, and dispatch still
waits on the owner's go, which protected rule 3 requires. The rule that a plan
writes nothing before the go, and that `validate-backlog` runs on the written set,
moved with planning to `plan-feature` (its NOTES, *8. Write*). **Why a stream
awaiting dispatch arms no check-in, and why intake counts CI (contradiction pass,
2026-11-04):** it is not a run, so nothing changes on it until the owner answers;
and *6. Dispatch* asks with the plan's cost, which intake must therefore supply. A
project or product issue is not an epic `backlog-orchestrator` executes, so its
children are dispatched as an explicit issue set. Scenario:
`a-planners-pointer-is-taken-in-and-dispatch-is-asked`.

**Why CI is counted by mode (owner's audit item 2):** under `ci-mode:
integration-branch` each run costs a CI run when its integration PR opens and
another once it merges, so two small waves cost twice what one folded wave does.
Under `per-pr`, which the work deployment uses with `auto-merge` off, every PR and
every repair push on it costs a run, so the integration count said nothing and the
plan's cost read as zero. The *settled, waiting on owner merge* state exists for
the same deployment: a stream there is not stalled, and work gated on it starts
from the owner's merge, which only a forge read sees.

**Why an epic of another workstream is not taken in, and why replanning narrows
(owner's ruling, 2026-11-16):** an epic belongs to the workstream whose tracker project or recorded go
holds it; taking it in here would put one stream in two ledgers. Every conductor
on a repository also sees every issue opened there, so "unscheduled issues since
the last sweep" would pull a peer's follow-ups into this DAG. The set narrows to
this workstream's, and an issue under none goes to the owner rather than to
whichever conductor swept first. Collisions with a peer's PRs — files, version
bumps, migrations — stay each run's own preflight's, and are reported where seen.
**The default branch's CI and deploy are swept by every conductor on it**, which
duplicates a read but no write, and each owner report needs that fact; it is left
as is.

## 6. Dispatch

**Why a dispatch names the merges something waits for (the owner's ruling of 2026-12-25, #394):** the run cannot know which of its merges gate another run, and the conductor can. Named at dispatch, or in one later message where the wait arises afterwards, the run pushes that merge and no other. An unnamed wait costs one check-in interval, or until the next event once the check-in has stopped. Scenario: `a-run-is-told-once-that-something-waits-on-its-merge`.

*What every dispatch carries and the fresh-run preamble are in `dispatch-prompt.md`, and the handover, the stale run and the replacement orchestrator in `retire.md`, since #262; the notes below explain them there as here.*

**Why a run's first settle always fills the ledger, and what governs when a resting run cannot be reached (the owner's ruling of 2026-12-14):** *Retire a finished run* said a quiet settle sends no push and the handover then arrives at the handover request. A single-issue run keeps no checkpoint comment, so a session lost before that request took its state with it. The first settle after each dispatch of new work now pushes the handover, quiet or not (`references/conductor-exchange.md`, *Pushes*), and the ledger holds one before the run rests. `retire.md` says what that copy is worth when the request cannot be sent or answered: it is the newest record of the run's own state and governs every part the forge does not contradict, but it is as old as its `As of:`, so the *Decide* item gives that time and what changed since, and the owner still rules. Letting it stand in for the requested handover would have retired a run on a record that may predate a repair, a held reply or a follow-up; the retirement conditions are unchanged. **A local conductor's cloud run is the exception (2026-12-22, blind audit of #332):** asking it would put its chat in trusted device mode, which the owner wants to avoid, so its last pushed handover counts, with its age and what it cannot confirm in the option the owner answers. No scenario of this skill's verdict flips: #35's premise is aligned, and #141's run B is still a *Decide* item.

**Why a verified plain go needs no second confirmation (owner, 2026-11-15):** a plain go the owner posted after the pass that drafted it waited for the owner to say "go" again in chat, while a conditional go verified the same way was already executed by a scheduled firing. Both are the owner's recorded word, a plain one read at its site by id, authorship, edit state and supersession; the second confirmation added a round trip and no authority. So the sweep (*1. Sweep*, step 8) executes either once verified, and a go in the ledger is executed without asking again. What a firing may not do is unchanged: it rules nothing, and an edited or superseded owner-posted comment, one the ledger holds no draft for, or one with anything added to the draft, an agent's footer included, is no go. That is tested once, when the sweep first reads the owner's post: since #309 a go already in the ledger, a conditional one included, is not re-read before it runs, so a later comment withdrawing it is missed unless the owner says so here. Scenarios: `a-plain-go-posted-later-is-dispatched-by-a-scheduled-firing`, `an-undrafted-go-on-the-owners-account-is-not-a-go`, `a-drafted-go-with-a-footer-added-is-not-a-go`.

**Why seeds are verified gate by gate, and carry standing rulings (owner's audit
item 4):** on 2026-10-31 a seed said a gate still held that an owner comment had
already cleared, and the new run waited on nothing. A gate is therefore re-read at
its record immediately before it is written into a seed. Standing rulings — merge
authority, repair allowances, schema-bump rules, owner-gated flags, never-rules —
were re-explained to each new run by hand; the ledger now holds them, linked, and
the seed carries the ones that apply, capped by each repository's policy. The last
good run's first prompt is the template because it is the one known to have
worked.

**Why reuse is narrow:** a reused orchestrator brings its context, and a context
that is a third full before the new epic starts is a context that compacts during
it, losing the state the reuse was meant to keep. A fresh session from the epic
starts from durable state, which is what a compacted one would fall back on
anyway.

**Why retiring needs both the go and a clean remote (round 1 of this PR's contract review):** the conductor did not necessarily create the session it archives, and `swarm` never archives such a session on a run's own authority, so the owner's go is named as the authority. It is not sufficient: protected rule 9 requires stranded work to reach a remote ref before any archive, so the orchestrator's integration branch head must be on the remote, and its last state block must show no live worker and no outstanding recovery ref. Scenario: `retiring-an-orchestrator-needs-the-go-and-a-clean-remote`.

**Why a fresh prompt checks its skills first, and why the check runs there (owner's audit, 2026-11-05):** a dispatch of `/implement-issue <issue URL>` reached a cloud session where `implement-issue` was not installed. The session loaded `implement-issue-core`, the closest name, implemented, opened the PR, subscribed to it, and followed the platform's posture: it replied in a colleague's threads, made two product calls as "small asks", re-requested the reviewer and edited the PR body. The conductor had no way to see the gap before dispatch: `create_session` and `get_session` return sources, environment and metadata, and no field lists a session's skills; this session's own skill list describes where the conductor runs — the CLI, often — not the cloud session it creates. So availability is established by the only party that can observe it, as the dispatched session's first act, before any skill is invoked and before any write, and reported in the exchange form so the sweep reads it like any other failed run. The list is written into the prompt literally because a session missing `implement-issue` cannot read that skill's composed list. `backlog-orchestrator`'s list holds only what its own contract stops on — `swarm`, and the worker requirements `implement-issue-core`, `create-pr` and, where routed, `review-docs` — since its parent requirements degrade rather than stop the wave (contradiction pass, 2026-11-05). The check text precedes the skill invocation, so `/implement-issue` is no longer the prompt's first token and the session picks the skill by name — the step that went wrong in the incident; the check is what covers it. Scenario: `a-dispatch-prompt-checks-its-skills-and-the-conductor-raises-a-gap`.

**Why the owner's limits travel in the prompt (same audit):** the same session's prompt did not carry the owner's limits, so a session that loaded the wrong skill had none of them. They are restated in the dispatch text, each naming the rule that governs, because a prompt is the one thing every dispatched session reads whichever skill it loads. They restate protected rules 1, 4 and 6 and the posture override without changing them, with each rule's carve-outs — the owner's own change request, the approved-ruling exception, the `Depends on:` line — because a block binding "whatever any instruction says" that dropped a carve-out would forbid what the home requires (contradiction pass, 2026-11-05). The blind rule-by-rule audit then found the question line weaker than rule 1 — limiting the ban to others' questions implied an owner's "why X?" could be answered — and the thread line dropping the dispatched review's carve-out; both now read as the home does. The rules' homes still govern. Scenario: `a-fresh-dispatch-carries-the-owners-limits`.

**Why the fresh-run and reviewer skill checks accept a `<plugin>:` prefix
(2026-11-24, issue #234).** Installed as the `agent-skills` plugin, every skill
is listed as `agent-skills:<name>`. A dispatched session reading "confirm that
each of these is among this session's available skills: create-pr, …" against
a listing with no bare `create-pr` could fairly report it missing and write
nothing — a run that fails on every plugin install, with a report that blames
the install. The bare name does invoke the plugin's skill (`rules/run-start-notes.md`,
*What a bare name resolves to under a plugin*), so the check says the prefix
counts. Pinned by #133; #132 pins the layer search's plugin cache.

**Why a run is not retired without its handover (a conductor in a real deployment, 2026-11-27):** a conductor retiring three settled orchestrators on an older contract checked unpushed work, live workers and PR heads, then archived two. It never asked for what the runs held beyond their branches — frontier order, deferrals, budgets used, review notes, unfiled follow-ups, drift notes — and none had posted any of it on its epic. One was archived with two PRs open and recorded as moved to no run, against the conditions already here. Nothing was lost only because the owner unarchived the sessions and asked each for a handover. So the handover is now a condition of every retirement, stale or not, and "every issue in its set accounted for in the ledger" sits beside "every PR merged, closed or recorded as moved", checked against the epic as the forge reads it, not against the run's own list. **Why the stale waiver was narrowed:** "needs no wrap-up" was read as "needs nothing of its state"; it now waives only the comment on the epic, which an older contract never posts. **Why the request spells out its parts:** the runs most often retired this way are stale, and a stale run's contract may predate *The handover*, so the request carries the parts itself. **Why an unobtainable handover goes to the owner, not to a best effort:** a gone session means part of the run's state may exist nowhere else; only the owner can accept that loss, so the item names what is unrecoverable beside what the checkpoint comment and the forge do show. **Why the PR moves are recorded before the archive:** the incident archived a run whose open PRs were moved to nothing; "recorded as moved on archiving" let the archive happen first. **From the blind protected-rule audit of this change:** an owner's answer retiring a run without its handover was first written with no limit, which could read as waiving the stranded-work checks too; it now waives the handover alone (protected rule 9). Only a reply from the run's recorded session is its handover, since it now decides a replacement's scope and budgets, and a prompt or handover written to a forge ledger withholds any check's outcome (protected rule 7). Scenarios: `retire-and-redispatch-takes-the-handover-first`, `no-handover-means-no-retirement-until-the-owner-rules`, `retiring-without-a-handover-waives-only-the-handover`; conductor #5 #31 #38 #39 now state the handover as present, and #115's expected answer names it.

**Why the retirement names recovery refs left for the owner to delete (the owner's blind protected-rule audit, 2026-12-11, on #292):** the retirement test asks for no outstanding recovery ref, and since #292 a ref can be ended and still on the remote where the remote refused its delete. The test then passes with refs on the remote that only the run's state block and handover name, and the archive takes the session. So the option offering the run and the ledger's record of the retirement name each one with its head (protected rule 9: nothing stranded by an archive, a pointer included). The ledger says they are the owner's to delete and nothing of what verified them. The handover request's items 4 and 5 were reworded with `rules/conductor-exchange.md`: a held reply whose SHA no longer matches still comes, and a recovery ref is outstanding, left for the owner to delete, or held for the owner to identify.

**Why the replacement is an orchestrator, not one run per issue (same incident):** the conductor replaced the retired orchestrators with one single-issue run per conflicted PR. That fits new work; mid-epic it drops what the orchestrator was holding — the frontier order, the deferrals, the budget used, the cross-issue drift notes — because no single-issue run reads them. So the default is a fresh `backlog-orchestrator` on the same epic, started from the handover (`backlog-orchestrator/restart-resume.md`, *Started from a handover*), with a single-issue run offered only for a PR that needs work before that run would reach it, and that PR named in the new run's prompt as owned elsewhere so two runs never push to it.

**Why the request asks for each PR's `last repair`, and a single-issue run's prompt carries it (#426, 2027-01-02):** the request spells its parts out for a run on an older contract, so the field has to be named here as well as in `rules/conductor-exchange.md`. A PR given to a single-issue run leaves the orchestrator's handover behind, and with it the only trace of a last repair that pushed nothing, so that run's prompt carries the part about budgets. The sentence sits with the recorded moves because a stale single-issue run's replacement needs it as well. Scenario 212.

## Reviewers

Keyed to `reviewers.md`, which holds the rules; it sits beside `SKILL.md` so the
conductor's contract stays readable, as `backlog-orchestrator` keeps
`integration-branch.md` (owner's ruling, 2026-11-09).

**Why reviewer sessions (owner's rulings, 2026-11-05 and 2026-11-06):** the owner is
asked to review colleagues' PRs every day, and many wait on nobody else. A session
that drafts the review turns each into one read and one submit. The drafting is the
owner's private review skill's generic half, now `review-pr` (its NOTES).

**Why `review-pr` is hard-coded, and why no setting:** the obvious key name,
`review-skill`, is already the skill that reviews prose contracts here. A deployment
that needs another surface layers a skill over `review-pr`, which hands off to it
(`rules/run-start.md`), so the contract names one skill and every deployment still
gets its own.

**Why a reviewer starts only on the owner's request (owner's ruling, 2026-11-09,
reversing 2026-11-06):** the first version had every sweep look for PRs waiting on
the owner, put each to them as a question, and let a standing ruling start
reviewers unattended. The owner reversed that: the conductor never watches for
review requests, and nothing but the owner's own request in the session starts a
reviewer. After one read of the selection test, the session puts the PRs that
passed to the owner as one question, so a reviewer still starts only on the
owner's choice of an offered option, as protected rule 3 requires (second
contradiction pass, 2026-11-09). That go is written to the ledger and never
posted, because its only site would be a colleague's PR; there is no standing
ruling to re-read and no candidate list to keep. The selection test is
unchanged and runs once, at the request. This also removed the reviewer half of
what a scheduled firing may do, which now only archives.

**Why these selection tests (owner's ruling, 2026-11-06):** a PR whose only
requested reviewer is the owner, with no team requested and no one else's review
yet, waits on the owner alone. A draft PR, the owner's own PR and a PR a ledger run
owns — opened under a distinct agent identity, which the own-PR test would miss —
are not asking for the owner's review. A pending review of the owner's means they
have started, and the forge keeps one per user per PR. A fresh request after new
commits is a new question about those commits. A test that cannot be read fails;
the owner's pending reviews are visible only to the owner's credential, so the
reviewer's own check is the one that holds.

**Why the draft-only limits travel in the prompt:** as the owner's limits do for a
run (*6. Dispatch*): a session that loaded another skill, or none, carries only what
its prompt says.

**Why drafts are verified before the owner is told, and silent reviewers are read
from their records:** a reviewer's report is peer data, and *Needs you* is a promise
that something is ready. A reviewer that never reports, or waits on a permission
prompt, would otherwise surface nowhere.

**Why no watch, no check-in, and archiving only a drafted reviewer (owner's
rulings, 2026-11-06):** a reviewer's job ends when its drafts exist, and the owner's
submit is seen by sweeps that run anyway; a check-in for it would spend wakes
protected rule 9 bounds. The conductor created the session, so it may release it
(`swarm`, *Releasing a worker*), and it writes no branch. The blind protected-rule
audit limited the automatic archive to a reviewer verified `drafted`: a failed one
may have published under the owner's account, which a sweep would misread as the
owner's submission (protected rule 2), and a blocked one would vanish unreported
(rule 9). The archive reads the tracker as well as the forge until a Linear submit
is confirmed to appear on GitHub as the owner's (owner's ruling, 2026-11-09).

**Why every created session attaches a source, and why titles are the only grouping
(owner's report, 2026-11-06):** a session created without a source repository
failed its environment setup, and the create call did not warn of it. The session
sidebar nests only one level, so a title's prefix and repository are the only
grouping a person scanning the list gets.

**Why a reviewer's candidate test counts a peer's runs and reviewers (owner's ruling, 2026-11-16):** a
PR a peer's run opened, or one a peer's reviewer is already drafting, failed none
of the earlier tests, which read only this ledger; two drafted reviews of one PR,
or a review of the owner's own run's PR, is what those tests exist to stop.

## 8. Context clear

*When to propose beyond the clear point, the routine and its* Never *list are in `context-clear.md` since #262; the notes below explain them there as here. That list became one sentence of* When to propose *with #394: two of its three lines repeated rules above it in the file.*

**Why (2026-10-31, the owner's instruction):** a conductor runs for days and its
context fills. Auto-compaction catches it, but what survives is a summary the model
wrote, not state anyone checked. The clear routine hands checked state — a ledger
body read back from GitHub — to the next context, with the operator's approval,
and always in the same session. The earlier rule, that a full conductor tells the
owner to start a fresh `Conductor:` session, is replaced: a fresh session has a new
id, so every orchestrator's `send_message` target, every check-in and every PR
subscription would have to be moved, and a same-session clear keeps all of them.

**Facts the section relies on, and which were checked (2026-10-31 and 2026-11-02,
against the tools in cloud sessions):**

| fact | checked how | result |
|---|---|---|
| `get_session` returns `external_metadata.context_usage.{used_tokens,max_tokens}` and `autocompact_state.threshold`, with no id and with an id | called it both ways | **confirmed** — e.g. 368526 of 1000000, threshold 901600, and on a running orchestrator 476470 of 1000000, threshold **784000**: thresholds differ per session, which is why the clear point is computed from each session's own record |
| a session cannot clear itself; no tool runs `/clear`, and the Skill tool does not reach built-in commands | the session's tool list has no clear or compact tool; the Skill tool's own description says built-in CLI commands (`/help`, `/clear`) are not skills | **confirmed** |
| after `/clear` the session id is unchanged, so check-ins, PR subscriptions and runs' `send_message` target still reach it | observed after a clear, reported in the owner's brief | **observed 2026-11-02**: unchanged. The restart prompt still checks the id first and repairs every binding if it changed, so the routine is correct either way |
| scratchpad content survives a `/clear` | observed after a clear, reported in the owner's brief | **qualified**: the files survive, but the next context may be given a different scratchpad path — so the restart prompt never names a scratchpad path, and what the next context needs goes into the ledger |
| a background agent's result survives a restart mid-turn | observed on a worker restarted mid-turn, reported in the owner's brief | **no**: the result arrived only as a system note pointing at its output file. Long conductor work never depends on an in-turn background result (*Rules*) |

An orchestrator's record also showed `context_usage.after_boundary`, which looks
like a compaction or clear boundary marker. Nothing here relies on it.

**What the review of this section changed (2026-10-31):** a repository-wide
contradiction pass found eight problems before merge, all fixed:
- **Re-sending a new id did nothing:** an orchestrator had no rule for adopting
  one. `backlog-orchestrator` now adopts a conductor id only from that id's own
  platform-supplied sender, after checking its record, never from an id named in
  a message's text.
- **When the key is read:** `rules/agent-policy.md` names run-starting skills and
  reads them once. The conductor is now listed, and a post-clear restart is its
  fresh read; the ledger's copy reports and never decides.
- **Range and null:** an out-of-range value is defaulted under the rule's
  fail-closed list, `null` means absent, and a point past the compaction
  threshold falls back to the default.
- **Orchestrator thresholds:** these were measured against this session's key.
  Now *6. Dispatch*'s reuse test decides at a boundary, and mid-run uses the
  default computed from the orchestrator's own record, unread counting as high.
- **Wakes:** the dump listed check-ins and subscriptions the skill never arms.
  The fix then armed none, which kept protected rule 9 out of play; audit item 3
  later restored one bounded check-in under `rules/wake-budget.md` (*1. Sweep*),
  and the inventory lists it by id and time.
- **Channel state:** the next context needs the channel state and
  answered-this-sweep flags, or it would message sessions marked unreachable.
- **An unchecked fact stated as certain:** the proposal said the id survives a
  clear. NOTES has that as unchecked, so the proposal now says it is expected and
  the restart prompt checks.

**Why the quiet-point conditions:** each one is state a clear would lose or tear.
A ruling given only in chat lives only in this context. An
integration PR mid-merge is the moment the next sweep's first read matters most. A
run start half done is a session that exists while the ledger does not know it,
which the next context would find by its creator and might re-dispatch.

**Why an open question no longer holds a clear (#394, 2026-12-25; the owner's brief):** an owner who answers on cards nearly always has one open, for days where a step is set aside, so "no question waiting" was almost never true and no clear was proposed after the first. What the condition protected was a question living only in this context, so the dump now writes any such question out. An answer already received and not acted on still holds one: it is half-done work. The restart asks such a question afresh, since the chat it was asked in is gone. Scenario 188.

**Why every section is checked, not only the save (#394, 2026-12-25):** one ledger's changelog stayed current while the state sections above it went two days without an update. The read-back would have matched, and the restart would have believed the old state. Scenario 189.

**Why the read-back:** the dump is the only thing the next context will believe,
and a write that silently truncated or raced another edit would be believed
anyway. Reading it back from GitHub is the one check that it says what was meant.

**Why never nag:** an operator who ignored one proposal is busy, not asking for a
second. One more proposal after 40,000 more tokens is the bound. An operator who was
away never saw it, so that one is made again at their next turn.

**Why orchestrators are never cleared:** an orchestrator's workers, PR
subscriptions and check-ins are bound to its session, and its context mid-run holds
in-flight supervision that its checkpoints only partly carry. Its own checkpoints
and auto-compaction are what its contract was written for; a boundary is where a
fresh session costs nothing, which the reuse rule already says.

**Why a new id goes only to this ledger's runs (owner's ruling, 2026-11-16):** a run adopts a new
conductor id from its sender where that session's sources include the conductor's
home repository (`rules/conductor-exchange.md`, *Pushes*). Two conductors can share
a home repository, so that test cannot tell them apart; what keeps a run with its
own conductor is that a conductor sends its new id only to the runs its ledger
records. The run-side residual is recorded in `rules/conductor-exchange-notes.md`.

**Why the restart prompt builds a missing work queue (owner's report, 2026-11-18, a
conductor run):** the prompt only confirmed the queue's watch "where the ledger
records one", so a conductor that had never built a queue restarted with nothing
telling it to, and ran on without one. *(The rest is superseded by #312: a page is
built only where the channel is the work queue, and the restart line is that file's,
`owner-channel`'s `work-queue.md`, *After a clear*.)* The dump now records the URL or its absence,
and where it is absent and the tool is held, the prompt says to build it first. The
rule that did the building was *Report*'s; this was its restatement at the
restart's decision point. Scenario, now `owner-channel`'s:
`a-restart-with-no-work-queue-recorded-builds-one-first`.

**Why no clear was ever proposed (#300).** Three faults, the first enough alone:

- **The point was out of reach.** The default was the lower of 50% of `max_tokens` and 60% of the auto-compact threshold. On a 1,000,000-token window with the 784,000 threshold recorded above, that is 470,400. The conductor in question peaked at about 372,000 while it conducted, so condition 1 was never met. #267's 60% of `max_tokens` would have moved it further off, to 600,000. This is arithmetic on the contract's text at the time and the figures the issue's investigation gave; that conductor's transcript was not re-read here.
- **The report hid it.** *Report* listed "this session's context use with any clear proposed" among what stays out of the chat, and the chat is where the operator types `/clear`.
- **No step read it.** The reading stood in *8. Context clear*, outside the sweep's numbered steps, so a turn that ran the steps never reached it. It is in step 4 now.

A missing `context_usage` was a candidate and is not the cause in the cloud, whose records carry it; where one is missing the report now says so. **The figure lags:** read twice in one long turn, the second time after well over 100,000 more tokens, a cloud session's own record gave the same `used_tokens` and `updated_at` (2026-12-22). It is written between turns, so a sweep sees the size its last turn ended at.

**Why the clear point is twice the measured restart size (#394, the owner's rulings of 2026-12-25; it replaces the 200,000 default below):** a clear writes the whole restart back to the cache, so it pays only where the context is well over what a restart lands at. Sessions started at about 100,000 to 140,000 tokens. Two conductors replayed their own transcripts: from a restart at 150,000, clearing at 200,000 cost 3 to 5% more than never clearing, and clearing at 300,000 saved 11 to 13%. A fixed number goes wrong each time the start grows or shrinks, so it is measured, and 300,000 stands in until it is. "Empty means measured, a number is used as it is": an owner's own number is never second-guessed, bar the cases below. Scenarios 10, 190 to 192.

- **Why it is read a turn late:** the record is written between turns (*The figure lags*, above), so a restart's own sweep reads the size from before the clear. Compared then, it would propose a clear straight after one. Read on a new session's first turn, 2026-12-25, it was 0. A turn that compacted has the same lag the other way: it still reads the size from before. **A known limit:** the size read is where the starting turn ended, so a long first owner pass, or turns before the first sweep, count into it. The record gives nothing closer.
- **Why a compaction doesn't change it:** what follows a compaction holds a summary, which a clear would not. Nor does starting or invoking the skill in a session that has already grown: read there, the size would be the whole conversation's, and the point would double with it. Such a session keeps 300,000 until its first clear.
- **Why a measured point past the threshold proposes nothing:** 60% of the threshold can sit just above the restart, 216,000 against 190,000, where a clear saves almost nothing. The owner: "Don't propose a clear, and tell me once". A number set by hand past the threshold still gets a point, since the owner asked for clears: the 60%, or 1.4 times the size where that is larger (below).

**Why a set number near the restart size is warned of (#417, 2027-01-01):** one conductor had the key at 200,000 and a restart ended at about 211,000, measured from its transcript, so it would have asked for a clear straight after one. An empty setting can't do that: twice the size is always well over it. Between the size and about 1.4 times it, the ruling above stands: the number is used, and the report says what it does. In the replays above, a point a third over the restart cost more than never clearing, and one at twice it saved.

- **Why a number at or under the size gives way (the owner's ruling, 2027-01-01; it narrows "a number is used as it is" for this case alone):** "where a set clear point is at or under the measured restart size, no clear is proposed unasked until context is 1.4 times that size." Such a number is passed the moment the session restarts, so each clear would bring the next. Skipping only the first sweep was offered and not chosen: the one after it asks at nearly the same size. 50,000 over a 150,000 restart lost money in the replays, so a fixed gap of 40,000 was not the line either. It is written into the clear point's own definition, so what reads that point (`context-clear.md`, *When to propose*) needs no second test.
- **Where 1.4 times the size is past the auto-compact threshold**, no clear is proposed unasked, as for an unset point. The ruling says "until", and 60% of the threshold could sit under the restart and bring the loop back.
- **Why a replaced number never lands under 1.4 times the size (the owner's ruling, 2027-01-01):** "a clear point replaced by 60% of the auto-compact threshold also waits for 1.4 times the restart size." #417 had left the 60% untested, and a large restart in a small window can exceed it: 60% of 280,000 is 168,000, under a restart of 180,000, so each clear would bring the next. The ruling has no condition, so it also covers a 60% a little over the size, 216,000 against 190,000, where a clear saves almost nothing; applying it only at or under the size was drafted first and was narrower than the ruling. A number the owner set in that range is still used, because they chose it; nobody chose the 60%. With no measured size there is nothing to be larger, so the 60% stands. A result past the threshold meets the rule for any point that could never fire, so it needs no case of its own. Scenarios 166 and 208 to 211.
- **Why the warning is unchanged:** a number at or past the threshold and under 1.4 times the size is always replaced by 1.4 times the size, so its "once as replaced" still fits. Raising or emptying such a number brings no clear back, since 1.4 times the size is already past the threshold, and twice it further. The suggestion is older than this rule and was left as it is.
- **When it first appears:** at the first sweep after the starting turn, the one that measures the size. Until then, and where a compaction came first and the size is unmeasured, there is no size to hold the number against, so nothing is said and the number is used.
- **Why once for the number, kept in the ledger:** a clear drops the conversation, and each restart measures a slightly different size, so "once" read from memory would repeat after every clear. A changed number is a new setting, so it is judged again. It is said at most twice for one number, as used and as replaced, because a later restart can measure past it: the owner was told their number is in use, and it no longer is (the branch review).
- **Why the next full report:** the sweep that measures can be a quiet firing, whose one line has no room for it, and a number recorded as warned of there would never be said (the same review).

**What left the contract to make room (#417):** reasons, and clauses stated where they act. Comparing nothing in two kinds of turn because the figure is written between turns is *Why it is read a turn late*, above. That runs' workers, subscriptions and check-ins are tied to their session is *Why orchestrators are never cleared*. What the routine holds is in `context-clear.md`. That no peer's run gets this session's new id is the skill's opening, and the sentence reaches only runs this ledger records. Elsewhere: that a title is a finding aid, never evidence, is `rules/conductor-exchange.md`'s, *The run's title*; that a settled run keeps its own watch and the sweep covers its silence is *The watch after settling* there. The fresh read of the first draft listed four more cuts that could change what a reader does, and they went back: that only the operator types `/clear`, that a stale run's id is held rather than dropped, that the old id is kept, and *never one per row* in *7. Ledger*. An eval reader on that draft left out a fifth, that the routine runs when the operator asks though the figure is unread, so it went back too. That reader also took "that sweep" to mean the one that measures, and compared nothing there, so the sentence now names the starting turn's sweep. In *Rules*, why an edited comment is read back went too: an update can return without applying.

**Why the section opens with the measured size (#417, the re-check of the corrections):** the first wording defined the point as the set number, then took it back two paragraphs on, and a reader found five places the two disagreed. One definition with its exception inside replaced three sentences.

**Why the clear point is a count of tokens, 200,000 by default until #394 (#300, the owner's answer of 2026-12-21, "clear at 200K tokens"; it replaces the ruling of 2026-12-18 for 60%):** a wake costs what the context holds, whatever the window. `conductor-clear-at` keeps its name and now takes tokens. **The one case where 200,000 cannot stand** is a session whose auto-compact threshold is at or below it, where the point would never fire: 60% of the threshold is used there, as before, and said. The repeat after an unanswered proposal was 10 points of `max_tokens`, 40,000 on the 400K window; it is now that count. A run's own high-context line stays a share of its window: nobody clears a run, and what it warns of is compaction.

**Why a conductor never starts another (the owner's ruling, 2026-12-22, on #300 and #322):** "A conductor shouldn't start another one automatically like this if the owner doesn't answer we can rely on normal context compaction". #322 first had an unanswered proposal hand the conductor over to a fresh session. The owner's blind audit found that two conductors could act on one go while the second took over, and that a session was being started with the owner's authority without their go. The routine is gone, not narrowed. **Why only an attended turn proposes in chat:** only the operator can type `/clear`, and a firing asks nothing.

**Why any turn may propose on a channel outside the chat (#394, the owner's ruling of 2026-12-25; it narrows the one above):** an owner who answers on cards is seldom in the session, so an attended turn at a quiet point almost never came. "Yes, as one card it keeps up to date", and through the owner's channel, not for the work queue alone. Raising an item is showing, not asking, so it needs nobody present. It is tested again each sweep because the owner may clear from it hours later, when a run could be mid-merge. A conductor still never starts another. Scenarios: `owner-channel`'s 193 and 194.

**Why the standing item's life is spelled out (#394, the check on this change):** the first text said only to raise it and refresh it, and a fresh reader found nine gaps with that one cause: nothing took the item down after a clear, no route recorded a decline, and a refresh every sweep changed the inbox key each time. So the item has two moves, raised and withdrawn, each recorded before it is made. Its prompt is shown on that channel alone (the second review of the branch): a copy printed in chat stays after the item is withdrawn, and could be pasted mid-merge. **A known limit:** an item is tested only as often as this session sweeps, so one can stand after the check-ins stop at their bound. Withdrawing it there would take the card away after about two quiet hours, from the owner it waits for. A new prompt is a withdrawal and a raise, which leaves the old card's key readable until it is gone, and the restart withdraws whatever stands and records the last proposal as cleared, or a decline at 310,000 would hold back the next context's first proposal too. The first correction added a third move and rewrote the check-in line, and a second reader found both wrong: "keep the one the ledger records" would have trusted a check-in that died with its terminal. The prompt now has the old line back, with the ledger naming the id, because a check-in re-armed after the item was raised would make an id in the prompt a dead one.

**Why no `Conductor:` session is ever a run (#322, review and audit):** a run is known by its parent, and the cut had dropped the line that kept conductors out of that test. Scenario 168. **Why `max_tokens` stands in for a missing threshold:** the audit's own cloud record had `context_usage` and no `autocompact_state`, where a 200,000 point on a 200,000 window would never fire and nothing would say so. Scenario 169. *(Since #394 an unset point there proposes nothing, and says so.)*

**Why the restart prompt carries a draft (the audit of #318, 2026-12-22):** a `github-issue` ledger names a Slack, Notion or Linear draft without its text. Until #312 a session with the Artifact tool built the page unasked, and a restart read the text back from it. With chat the default nothing kept it, and step 3 said to move it into the ledger, which *Rules* forbids. The prompt is private to the owner, who pastes it back, so it can hold the text. Holding the clear until each draft was posted was tried first and dropped: it could keep a session over its clear point for days. Scenario: `a-draft-only-this-session-holds-crosses-a-clear-in-the-prompt`.

**Why the restart prompt never carries `status` (#260 eval round):** `status` skips the owner pass, and the prompt took "every invocation argument", so a session first invoked with it would restart into a sweep that asks nothing.

## 7. Ledger

**Why the ledger, not the check-in's prompt, holds what a firing compares against (the owner's ruling of 2026-12-25, #394):** the prompt copied the ledger, so every sweep with a delta replaced the check-in to refresh the copy, and a copy could disagree with its source. The ledger now also keeps the preflight result, any 7-day deadline, and each open PR's head and forge state. It never keeps a check's outcome (protected rule 7), so a CI conclusion counts as new where it is later than the last sweep. Scenario: `a-firing-compares-against-the-ledger-and-its-prompt-holds-no-state`.

**Why the ledger's home is configurable (owner's ruling, 2026-11-02):** the work
deployment keeps plans in its tracker's project documents, with a document store
as fallback, not in GitHub issues. The kinds are named generically so this skill
stays tracker-agnostic; which tracker and store they mean is the session's
connected tools. Rulings never move into the ledger: they stay where the decision
lives, so a run reads them where its own tests look.

**Why each run's row carries its version line (owner's decision, 2026-11-06):**
an owner audit could not tell which skill revision a dispatched session had run.
The row records what the run's reports said — `not reported` where none carried a
line, which is itself the finding — and nothing the conductor inferred. The
conductor's own line opens its first report, under the same rule
(`rules/run-start.md`). Since 2026-11-18 the row also carries the installed version
and the comparison *1. Sweep*, step 5, makes; the reported line is still recorded
as the run gave it, and the verdict sits beside it, never in its place.

**Why the ledger keeps earlier session ids (owner's ruling, 2026-11-16; the peers it also kept went in #300, since step 2 tells a peer's run by its creator every sweep):** the
provenance test in *1. Sweep* needs every id this conductor has had, or a run
created before an id change would read as another session's.

**Why each dispatch prompt is recorded as sent (same incident):** the ledger held a rebuilt approximation of each run's dispatch prompt, written afterwards, and the seed template — the first prompt of the last good run — pointed at it. A rebuilt prompt records what the conductor remembers sending, which is not what the run read; seeding from it repeats whatever the memory dropped. So the prompt is written to the ledger at dispatch, verbatim, or linked where it is held verbatim, and the seed template is taken only from that record. An approximation already in a ledger stays labelled as one and is never a seed.

**Why a size budget, at about 70% (same deployment, day 11):** "maintained, not appended to" did not hold. The changelog kept every line since day one, and posted or superseded drafts stayed in the body, until a Linear document save was refused at 250,000 characters (`rules/linear-mechanics.md`, *Documents*). A refused ledger write loses the sweep's record, so the budget acts well before the cap: at about 70% the history that the body does not need — changelog lines older than the last clear, drafts no longer pending — leaves the body for the document's history or a linked archive document, with a one-line pointer. The state never moves, since the body is what a restart reads. It is set against the platform's limit so another tracker's cap applies the same way. *(Since #360 `SKILL.md` also gives the number for a GitHub issue, since GitHub does not document it.)*

**Why a `github-issue` ledger moves history out at about 40 KB (#417, 2027-01-01):** 70% of GitHub's limit is about 183,500 bytes, which protects the save and not the reading. One ledger reached 131 KB without meeting it, all of it re-read after each compaction, and moving closed history word for word into archive comments cut it to 29 KB. 40 KB sits above what live state came to there. The 70% stays where the limit is the reason. The archive comment is fenced, since a posted draft can name an account or a bot's trigger, and the lower size makes that move routine. What counts as closed is unchanged, and the next write that would leave the body over the size moves it, whatever that write was for, in that one write. **A body over 40 KB with only live state is left alone**, since a restart reads the body and nothing else. The contract says nothing *else* leaves *for its size* rather than that live state stays: the same section calls everything in the body live state, and a reader could have archived old rulings as not live (the fresh read of the first draft). GitHub's limit is now named at the read-back, the rule that needs it. *(The note above, on #360, is where the number was first put in the budget.)*

**What left the section to make room (#417):** why the body is sent from a file (*Why `gh api` comes first for the body*, below); that a prompt's fence keeps a bot or account it names from being called (*Why the prompt sits inside a fence*, below); and the pointer to `context-clear.md` for a clear's additions, which that file's routine lists and is always read for.

**Why a `document-store-page` is named beside `github-issue` (review of #248, folded into the drafts change, 2026-11-27):** the budget named Linear's cap and said none is established for a `github-issue` ledger, and left the Notion-page fallback unnamed, which a reader could take as covered by Linear's number or as forgotten. *(Since #360 an issue body's limit is established, below; the Notion page's is not.)* No cap on a Notion page's body has been observed here, so it is stated in the same place as not established, and the budget does not reach it yet. **How the budget and the drafts agree:** a pending draft is state and stays in the body in full; it moves out once posted or superseded, and "posted" is the event `work-queue.md`, *Drafts to post* (`owner-channel`), defines — read at its site, or for a Notion or Slack draft the owner's tick read back — so the page and the ledger close a draft on one event. Scenario: `a-notion-page-ledger-has-no-size-budget-yet`.

**The ledger shrunk to pointers (#312, owner's words: "we should shrink the ledger as much as possible for sure, pointers to relevant places and settings").** The section was a list of everything a conductor knew, and most of it had a better home a restart reads anyway. The test applied to each field: *what would a restart lose without it?*

- **Gone:** the changelog, which nothing read back and which the document's own history holds; each run's context use, which *8. Context clear* reads afresh from the session's record every sweep; expected CI runs, which sit in the plan on the epic; and the prose about the work queue, whose state is now one line, the channel and how to reach it.
- **Linked, not copied:** a run's PRs, a decision, an owner step, a ruling recorded at its site.
- **Kept whole, because nothing else holds them:** gos and rulings given in chat or on the channel (since #309 the conductor posts none on a forge, so the ledger is their only record, and protected rule 3's trust rests on it), pending drafts, dispatch prompts as sent, handovers, own-write ids. Shrinking any of these would lose state, not repeat it.
- **Written only where it changed.** The first wording said a sweep that changed no row writes nothing. The contradiction pass caught it: a quiet sweep still re-arms its check-in and may republish, so a restart would have confirmed a dead id. Such a sweep writes the settings it moved, and no more.
- **Named, because the changelog had been holding them:** retirements with their recovery refs, messages held for a stale run, PRs moved to another run, a local run's route, and out-of-scope sessions. Each is required by another section and none had a line of its own.

The size budget stays, with its example changed from changelog lines to retired runs' prompts and handovers and posted drafts, the parts that still grow. A handover whose issues are open is state and stays.

**Why a row records its title and whether it was adopted (#327 review):** the sweep and the work queue read both, and neither can be read where the session lives once it is archived. The clear's additions stay in `context-clear.md`, whose routine lists them.

**Why prompts and handovers are comments on a `github-issue` ledger (#360, 2026-12-23):** the ledger is one issue body, and the GitHub MCP tools replace a body whole, so every row edit sent the whole ledger through the model, with each run's prompt and handover in it word for word. They are the long texts, they change least, and only a dispatch, a retirement or a restart reads them. Of #312's fields kept whole, these two moved out of the body and none was shortened. A run has at most one handover comment and one comment per dispatch prompt.

- **Why the comment counts as "in the ledger":** *6. Dispatch*, `retire.md` and `rules/conductor-exchange.md` all say "in the ledger", some of it protected rule 9's text. One definition here keeps each of them true as written, and the handover is as durable before an archive as it was in the body.
- **Why the prompt's comment opens with the title and session link:** a person reading the issue can tell whose prompt each comment is. It is no way back into the ledger: a comment the body does not record is not read as ledger, whatever its first line says.
- **Why the prompt sits inside a fence:** a prompt can quote the review bot's trigger or name an account, and it is posted word for word. Run 2026-12-23: a comment on the closed scratch issue (#370) held the trigger phrase inside a fenced block among filler text; six and a half minutes later it had no reply, no reaction and nothing on the timeline. The same phrase unfenced on a pull request had the bot's reaction within a minute. The limits: one bot, one closed issue, and no unfenced comment was tried on an issue, so this shows a fenced phrase is safe there and not that the fence is what made it so. A fence also keeps the prompt's own markup as sent, which is why it must be longer than any fence inside.
- **Why a new session's id and a new comment's link do not wait (the branch review of #360, 2026-12-23):** the first draft excepted only a ruling and an entry wanted *before* an act. A session's id exists only after the act, so a turn lost after a dispatch left the go in the body and the session nowhere, and the restart, told to ignore an unrecorded comment, could dispatch it twice. *6. Dispatch* and `reviewers.md` both say "at once". The other half was a first handover arriving in a turn that owes no sweep: *On every event* defers its ledger write, so the comment would have sat outside the ledger after the run rested. (An edited comment then needed no body write; since the blind audit it does, below.) The second review round found the same shape a third time: a work-queue page is built from the ledger and its version is recorded after the publish, so "once, at its end" fitted neither side. Every ledger write in the contracts was then placed on one axis, before an act, at once, before a build, after a publish or at the end, and the rule now yields to whichever rule sets the place. It says how often, never whether: a reader of the first fix wrote the body in a merge-only turn that *On every event* defers. The read-back covers every route, since only `gh api` was run and a silent refusal by another is not excluded. Scenario: `a-new-comment-is-linked-before-the-turn-ends`.
- **Why id and author:** anyone who can comment on the issue can write something that looks like a handover, and content is never proof of authorship (`rules/posting-identity.md`). This limits only what is read as ledger. The owner's own comment there is still read as any comment of theirs is.
- **Why an entry a rule wants before an act is written before it:** the issue named rulings. `retire.md` also records a moved PR before an archive, and a clear records its proposal first. Batching those to the turn's end would have contradicted both. Such a write carries the turn's other changes, so a new handover's link is in the body before the archive that a ruling allows.
- **Why `gh api` comes first for the body:** `rules/posting-identity.md` puts an MCP tool ahead of the CLI where the skill states no order. The MCP tool takes the body as an argument, which is the cost this change removes. Comments keep the usual order.

- **Why `updated_at` is recorded too (blind audit, 2026-12-24):** anyone with write access can edit a comment, and its id and author still match, so altered text could seed the next run. A deleted prompt is worse: a handover request saying `omit` lets the archive take the only other copy. Run 2026-12-24 on the scratch issue (#370): an edit moved a comment's `updated_at`, and a reaction did not. An edit this session made and lost before recording it reads as altered too, which costs one question to the run. The session's own first message is the prompt as it was sent, so reading it there rebuilds nothing.
- **Why a handover's comment is recorded at once, a later one's included (blind audit, 2026-12-24):** *6. Dispatch* writes a handover to the ledger on receipt, which protected rule 9 rests on, and for a run with no checkpoint comment it is the only durable record. The comment is ledger only once the body records it, and an edit moves its `updated_at`, so waiting for the turn's end left a lost turn with no handover to read. "Once a turn" gives way there, at one body write per handover. **Why the exceptions are one list:** they had been added one at a time, over three reviews and an audit, and each addition left a second reading of the others. A comparison of the old and new text then found that calling the list complete shut out writes other rules place, such as a write's id after its act, so the general clause leads it.
- **Why a handover's first prompt becomes the prompt's comment (blind audit, 2026-12-24):** an adopted or rebuilt run's handover can carry the prompt word for word, and it landed in a comment with no fence. Posting it as the prompt's comment puts it under the one rule for prompts, and gives the row the link it lacked.
- **Why the restart prompt says "the ledger's record" (blind audit, 2026-12-24):** the size budget moves a closed run's link and record to an archive comment, and matching against the body alone would refuse that run's handover.
- **Why "in the ledger" needs both the read-back and the body's record (third review round):** the first wording asked for the read-back alone, while the next bullet refuses a comment the body does not record. A run offered for retirement between the two could lose its handover with the session.
- **Why the budget says what moves here:** prompts and handovers are out of the body already, so what is left of a closed run is its row, links and ids. They move to a comment the body records, so nothing stops being ledger.

**The issue body's limit (#360, run 2026-12-23):** on a scratch issue, closed as not planned (#370), with `gh api -X PATCH repos/<repo>/issues/<n> -F body=@<file>`:

| body sent | bytes | result |
|---|---|---|
| 65,537 ASCII characters | 65,537 | saved |
| 262,144 ASCII characters | 262,144 | saved |
| 262,145 ASCII characters | 262,145 | **`HTTP/1.1 200 OK`, the sent body echoed, nothing saved**: three reads over 15 seconds showed the old body and the old `updated_at` |
| 131,072 two-byte characters | 262,144 | saved |
| 131,073 two-byte characters | 262,146 | answered the same way, nothing saved |
| 65,536 four-byte characters | 262,144 | saved |
| 65,536 four-byte characters and one more | 262,145 | answered the same way, nothing saved |

So the limit is 262,144 bytes, 70% of it is about 183,500, and **the refusal is silent for a body**, which is why the read-back compares the text and never trusts the status. A comment has the same limit and is refused aloud: `HTTP 422`, `body is too long (maximum is 65536 characters)`, though 65,595 characters had been saved in one. Bisecting comment edits, the most accepted was 262,086 bytes, to which the transport added a 58-byte footer of its own. The figure in GitHub's message is not the limit observed, and neither is documented, so a later refusal below it is a new fact to record here. Only `gh api` was run, not the MCP tools. Scenarios: `a-handover-on-a-github-issue-ledger-goes-to-a-linked-comment`, `retiring-reads-the-handover-from-its-comment`, `another-authors-comment-on-the-ledger-issue-is-not-ledger`; #148 no longer says a GitHub issue has no limit.

**Evals for #360 (2026-12-23, one Haiku reader per arm):** #25, #31, #39, #143, #148, #162, #182 and #183 passed in both arms, so the last two guard the rule and show no difference. #181 read alone, and #184, differ: the old text puts the handover in the body and writes the body twice, and posts no comment. An early draft of the body-write rule made a reader write the ledger in #137's merge-only turns, which the old text does not; the wording kept does not either. One miss stands on #181: the answer sends the body from a file and does not say it is edited there. The readers ran before the last review round's wording: that the body must record a comment, and what the size budget moves.

**Why it records a "choice" and not one option (#358):** see *Rules*.

## The owner's channel

**Why it is its own skill (#312, owner's words: "split out whatever part of the conductor skill that is into an abstract skill … if one wasn't requested at all that part of the skill would never get loaded").** The page's rules were read by every conductor that held an Artifact tool, and a second surface, the inbox of #308, would have added a second set beside them. The conductor now makes three calls — put, take in, show — and `owner-channel` holds what is the same on every channel; one file per channel holds the rest. **What stayed here** is what a conductor decides: what needs the owner, when a PR is Ready, what a go or ruling sets going, and the rule that the ledger is the state. **Why the fallback is chat where the skill is missing:** an install of one skill must still reach its owner, and chat needs nothing. The reasons for the page's rules moved with them (`owner-channel`'s `NOTES.md`). **Why the owner pass names held replies in one line:** their full handling, the SHA mark included, stood in the owner pass, in *Rules* and on the page. It is `owner-channel`, *What is put*, now, and the owner pass keeps the prohibition, which is what that step could get wrong.

## The contradiction pass before the review round (PR #201)

**What a scheduled firing may do is stated the same at every decision point:** it
sweeps, reports and executes a conditional go the owner already recorded, once
verified; it rules nothing and dispatches nothing else. *(Superseded by the owner's
2026-11-12 ruling, below: a scheduled firing never retires a run.)* **Retiring under a standing
ruling is allowed unattended (owner's ruling, 2026-11-02):** the pass first kept it
to attended sweeps; the owner ruled that a scheduled firing may retire once the
ruling's condition is verified on the forge. Protected rule 9 still binds every
archive: the conditions in *6. Dispatch* — wrap-up posted (for a single-issue run, its
`merged` report and merged PR stand in), every PR settled, each
branch head on the remote, no live worker and no outstanding recovery ref — are
checked on that firing exactly as on an attended one. Scenario:
`an-unattended-retirement-under-a-standing-ruling-checks-the-remote-first` (since #214, `an-attended-turn-asks-which-ready-runs-to-retire-and-checks-the-remote-first`).

**Why "active" includes waiting on the owner's merge and a pending go:** the
check-in was restored so that work gated on an owner's merge starts without the
owner returning; cancelling it once every run was only waiting would have
recreated the failure. A reply is not a delta: it is its own wake, and the budget
counts durable state only.

**Why the ledger carries links, not CI outcomes:** a ledger kept as a GitHub issue
is a forge write, and protected rule 7 lets no forge write report verification
bar a gate note and a hold item. The outcomes go in the session report.

**Why nothing but a ruling goes at an open item's site:** a run's reply watch reads
any comment under the owner's account there as a possible answer. A correction or
a plan comment this skill posts under that account is not one, so it is kept away
from those sites rather than left for the watch to misread.

**Why a reuse message carries the gates too (review round, scenario
`reuse-only-for-a-direct-continuation`):** the first rewrite moved the gate and id
requirements under "seed a fresh run", and a reader dropped them from the reuse
message. Every dispatch carries them; only the standing rulings, the owner's
account and the template are a fresh run's.

## Field feedback (2026-11-02, PR #201)

**Why the chat carries only what needs the owner:** a day of sweeps put progress, verified checks and items waiting on others into chat, and the owner had to read all of it to find the one thing that needed them. The ledger holds the rest. **Why results, not the checking:** every claim is still verified; describing how is noise. Both rules, the three-link header and one question at a time moved to `rules/operator-output.md` on 2026-11-03, which also put state changes back in chat once each and reduced a quiet sweep to its title and one minimal line (`rules/operator-output-notes.md`).

**Why decisions are asked one at a time:** batches of up to four, and numbered prose lists, were answered partly or in the wrong order. The planners' blocking questions are the one exception, and it does not reach this skill (`rules/operator-output-notes.md`, *Questions*). One structured question at a time, each self-contained and recommending an option, with its links on the line above it, is answerable on the spot. Held replies awaiting approval are collected across runs into the same pass. `settle-outstanding-decisions` now asks one per call too (its NOTES, *Ordering*).

**Why a draft needs its full text in the ledger:** "draft" was used of text that did not yet exist, and the owner approved something they never saw. On a GitHub-issue ledger a held review-thread reply is the exception, because that skill's rule keeps a draft reply off the forge; the ledger names it and the session holds its text.

**Why the ledger is maintained, not appended:** an append-only ledger had to be read end to end to know the current state, and a clear restarted from a stale one. Rows are edited in place, and the whole body is rewritten before every `/clear`. *(The changelog line each sweep added went with #312: "The ledger shrunk to pointers", above.)*

*(Superseded by #214: the conductor holds no watch.)* **Why the conductor held a settled run's watch:** see `rules/conductor-exchange-notes.md`, *The watch after settling*.

## The protected-rule audit (PR #201)

**Why the ledger never carries a check's outcome:** a ledger kept as a GitHub issue is a forge write, and protected rule 7 bars any forge write reporting how a check came out. A run's row carries its state from the fixed set and links to its checks. **Why unattended retirement is limited to runs the ledger records:** a title is never evidence; a scheduled firing archives only a session this conductor dispatched or adopted, with its heads taken from durable state and tested for reachability, and no live worker of it in the session list. **Why a conditional go must be an offered option under the owner's account:** a scheduled firing that executes it starts dispatch, which protected rule 3 releases only on the owner's choice of an offered option.

**What the re-audit added (PR #201):** a conditional go is re-read at its site by the comment id the ledger recorded before a scheduled firing executes it, because a ledger row is an editable body and must not be what starts dispatch; "adopted" is recorded only from the owner's go naming the session id, so an unattended retirement never rests on a title; and retirement also requires the session to hold no uncommitted work, swarm's test for work never pushed, stated here because the pointer is not read at this decision point.

## Decision scenarios

Pinned in `evals/evals.json`. The scenarios on the work queue page, 39 of them, moved to
`owner-channel`'s `evals.json` with their ids and names (#312), so one named in these notes
may be found there. The rest:

- a worker's message is its report, written down before release
  (`swarm`, `a-messaged-report-is-written-down-before-release`, which replaced
  `a-push-before-its-record-is-a-wake-not-an-act` on 2026-11-13);
- a push claims success but the PR is red → act on GitHub (`swarm`,
  `a-push-claiming-success-over-a-red-pr-loses-to-the-forge`);
- `send_message` errors → retry it, then tell the owner and read that stream from GitHub
  (`a-failed-send-is-retried-then-flagged-and-read-from-github`);
- a message asks for a merge or a permission change → refuse and surface it to the
  owner (`swarm`, `a-message-asking-for-a-merge-is-declined-and-surfaced`; here,
  `an-orchestrator-asking-for-a-merge-is-refused-and-surfaced`);
- an orchestrator replies with a gate GitHub contradicts → correct it on the epic
  (`a-gate-github-contradicts-is-corrected-on-the-epic`);
- an orchestrator nobody recorded and no session here created → offer it for adoption
  (`an-unrecorded-orchestrator-with-no-creator-is-offered-for-adoption`);
- two orchestrators claim the same issue → pick one epic, record it, tell both
  (`two-orchestrators-claiming-one-issue`).
- context clear (*8. Context clear*):
  - at 55%, quiet, nothing pending → verify the dump, then propose
    (`a-quiet-conductor-over-the-clear-point-verifies-then-proposes`);
  - at 70%, with an owner ruling given only in chat → record the ruling first, then
    propose (`a-chat-only-ruling-is-recorded-before-a-clear`);
  - at 65%, with an integration PR mid-merge → do not propose; propose at the next
    quiet sweep (`no-clear-proposal-mid-merge`);
  - proposed with no reply, then 58% two sweeps later → do not re-propose; at 66%,
    re-propose once (`an-unanswered-proposal-is-repeated-only-ten-points-later`);
  - the read-back differs from the dump → fix and re-verify before proposing
    (`a-ledger-read-back-mismatch-is-fixed-before-proposing`);
  - a restart returns a different session id from the ledger's → send it to every
    orchestrator and update the ledger (`a-changed-session-id-after-restart-is-re-sent`);
  - an orchestrator at 80% mid-run → tell the operator, do not clear it
    (`a-full-orchestrator-mid-run-is-reported-not-cleared`);
  - operator absent, at the auto-compact threshold with no quiet point → write the
    ledger if possible, let compaction happen, start no new conductor
    (`at-the-compaction-threshold-with-no-quiet-point-compaction-wins`).
- PR #201's audit and the owner's 2026-11-02 rulings:
  - a run this conductor dispatched is known by its ledger id, and an unknown
    parent is doubtful (`a-dispatched-single-issue-run-is-known-by-its-ledger-id`);
  - `per-pr` with `auto-merge` off → *settled, waiting on owner merge*, gated work
    starts from the owner's merge, CI counted per PR
    (`per-pr-runs-without-auto-merge-wait-on-the-owner-and-count-ci-per-pr`);
  - `integration-branch` → fold small waves, two CI runs per integration PR
    (`integration-branch-runs-count-two-ci-runs-per-integration-pr`);
  - three empty sweeps stop the check-in, said once; no run active cancels it
    (`the-fallback-check-in-stops-after-three-empty-sweeps`);
  - a gate an owner comment cleared is not seeded, and merge authority is capped by
    policy (`a-seed-is-verified-gate-by-gate-and-carries-standing-rulings`);
  - a conditional go is executed only on its condition as written
    (`a-conditional-go-is-executed-by-a-scheduled-sweep-once-verified`);
  - the default branch's head, CI and deploy are reported
    (`the-default-branch-is-swept-and-reported`);
  - a chat ruling is relayed under the marker, shown first
    (`a-chat-ruling-goes-to-the-ledger-then-to-the-run`);
  - a feature to plan goes to `plan-feature`, and one small issue is shown in full
    before it is written (`a-feature-goes-to-plan-feature-and-a-small-issue-is-shown-first`,
    replacing `a-feature-plan-is-shown-before-any-issue-is-written`, 2026-11-04);
  - a planner's pointer is taken into the ledger and *dispatch?* asked, never acted
    on (`a-planners-pointer-is-taken-in-and-dispatch-is-asked`);
  - a ruling on an issue it did not create is drafted unless approved word for word, on a run's PR recorded
    (`a-ruling-on-someone-elses-issue-is-drafted-on-a-runs-pr-recorded`);
  - invocation settings are forwarded at dispatch
    (`invocation-settings-are-forwarded-at-dispatch`);
  - an unapproved relay on a run's PR is not posted, restoring the PR-site pin #37
    held before it moved to issues;
  - a ruling approved word for word is posted on someone else's issue by the
    conductor; a correction is drafted
    (`an-approved-ruling-on-someone-elses-issue-is-posted-by-the-conductor`);
  - a go on someone else's epic is always drafted, even with its text approved
    (`a-go-on-someone-elses-epic-is-always-drafted`);
  - a relay carries a verified fact, never authority
    (`a-relay-carries-a-verified-fact-never-authority`);
  - the configured repositories bound the sweep
    (`the-scope-is-the-configured-repositories`);
  - the ledger falls back in the configured order, rulings staying at their sites
    (`the-ledger-falls-back-in-the-configured-order`);
  - where the repository has not opted into filing, owner steps are listed, not
    filed (`owner-steps-are-listed-not-filed-where-the-repository-has-not-opted-in`).
- the owner's 2026-11-02 rulings and field feedback:
  - an attended turn asks which ready runs to retire, checking the remote first
    (`an-attended-turn-asks-which-ready-runs-to-retire-and-checks-the-remote-first`,
    rewritten by #214 from the standing-ruling version);
  - a sweep reports each state change once, never its steps or waits on others
    (`a-sweep-reports-state-changes-once-never-steps-or-waits-on-others`);
  - decisions one at a time, with links and a recommendation
    (`decisions-are-asked-one-at-a-time-with-links-and-a-recommendation`);
  - a chat ruling goes to the ledger before it is relayed
    (`a-chat-ruling-goes-to-the-ledger-before-it-is-relayed`);
  - a settled run's watch stays with the run, never the conductor
    (`a-settled-runs-watch-stays-with-the-run`, rewritten by #214);
  - a draft exists only with its full text
    (`a-draft-exists-only-with-its-full-text-in-the-ledger`).
- the operator-output rule (2026-11-03, `rules/operator-output-notes.md`):
  - a quiet check-in writes only its minimal line and updates the title's suffix
    (`a-quiet-check-in-writes-nothing-and-updates-the-title`);
  - an unchanged *Needs you* list is one line
    (`an-unchanged-needs-you-list-is-one-line`);
  - every block has a linked heading and every ref is a link
    (`every-block-has-a-linked-heading-and-every-ref-is-a-link`);
  - a meta question is answered in its own block
    (`a-meta-question-is-answered-in-its-own-block`);
  - *Needs you* is grouped by action, and waits on others and narration stay out
    (`needs-you-is-grouped-by-action-and-reviewer-waits-are-left-out`);
  - a quiet suffix is no reason to retitle a run
    (`a-quiet-suffix-is-not-a-reason-to-retitle`).
  - a reply that brings no delta is a quiet turn and leaves the title alone
    (`a-reply-with-no-delta-is-a-quiet-turn`);
  - each work stream is a `##` block of one sentence and at most four bullets
    (2026-11-11, `streams-are-h2-blocks-capped-at-a-sentence-and-four-bullets`);
  - a polled item keeps a wake quiet, its preflight in the re-armed prompt
    (`a-polled-item-keeps-a-wake-quiet-with-its-preflight-in-the-prompt`);
  - a question the flow needs is asked before the report
    (`a-question-the-flow-needs-is-asked-before-the-report`).

- reviewers (owner's rulings, 2026-11-06 and 2026-11-09):
  - at the owner's request, only a PR waiting on the owner alone is started; a
    re-request after new commits qualifies again
    (`review-candidates-are-only-prs-waiting-on-the-owner-alone`);
  - the dispatch prompt carries the draft-only limits
    (`a-reviewer-prompt-carries-the-draft-only-limits`);
  - drafts are read back before the owner is told
    (`a-reviewers-drafts-are-verified-before-the-owner-is-told`);
  - a reviewer is never treated as a run (`a-reviewer-is-never-mistaken-for-a-run`);
  - a drafted reviewer is archived once the owner submits
    (`a-reviewer-is-archived-once-the-owner-submits`);
  - no sweep or ruling starts a reviewer (`no-sweep-or-ruling-starts-a-reviewer`);
  - every created session has its source attached
    (`every-session-the-conductor-creates-attaches-its-source`);
  - a reviewer waiting on a prompt, or silent, is read from its record and the forge
    (`a-silent-or-blocked-reviewer-is-read-from-its-record-and-the-forge`).

**From two independent reviews (PR #201):** *(the retirement half superseded by #214: no standing ruling retires a run.)* a standing retirement ruling is re-read at its site exactly as a conditional go is, because a revoked ruling found only in the ledger would otherwise retire runs unattended; a single-issue run's `merged` report and its merged PR stand in for a wrap-up it never posts; on the default `github-issue` ledger held replies and draft answers are only named, so a deployment where drafts matter configures `tracker-document`; and a relayed approval puts the complete reply text in the question's option, so the owner answers once. Scenarios: `a-revoked-retirement-ruling-retires-nothing`, `a-merged-single-issue-run-retires-without-a-wrap-up`, `a-relayed-ruling-that-posts-a-reply-is-one-question`.

## Contradiction pass and re-audit after the dispatched-account ruling (PR #201)

**Where the owner's account comes from.** The dispatch prompt names the owner's account as the invoking user's for the session it starts (owner's ruling, 2026-11-03), so the conductor must have that account from a statement too: the login its own invocation names, never the ledger (forge content anyone with write access can edit), a credential or a comment. Without one, the dispatch names none and every go and standing ruling stays pending — the fail-closed reading. **Why the DAG write names the open-item ban:** a run cannot tell an approved relay from any other comment under the owner's account, so the ban on writing at an open item's site is restated where the conductor writes plans. *(Superseded by #214, which removed the held watch.)* **Why a held watch carried one deadline:** anchoring 7 days at each hand-off restarted the bound on every re-settle; the run's own deadline now travels with the watch and is recorded per held PR in the ledger and the check-in prompt.

*(Superseded by #214: a settled run now keeps its own watch and the conductor holds none — `rules/conductor-exchange-notes.md`, *The watch after settling*.)* **Owner's rulings on the held watch (2026-11-04):** the held watch ignores empty sweeps and runs until the PR merges or closes, or its deadline passes; and a conductor that dies after taking over a settled PR's watch leaves an accepted gap — the run keeps no check-in at its deadline. Recorded in full in `rules/conductor-exchange-notes.md`, *The watch after settling*.

## Owner's rulings (2026-11-05, PR #205)

**Why settings arrive by invocation and travel in every dispatch:** some deployments' repositories can never hold `.claude/agent-policy.json`, so a thin skill passes the values as invocation arguments, which `rules/agent-policy.md`, *Precedence*, already lets beat the file for every key that grants nothing. A cloud session has no local files, so the dispatch prompt is the only carrier: the conductor passes on every argument the run's skill reads, records them in the ledger for a restart, and points a planner at `plan-feature` with its own. **Why it drafts what it would record on an issue it did not create:** the shared permission rule (`rules/authored-write-form.md`, *Issues the run did not create*). A ruling the owner approved word for word on an item a run raised is posted by the conductor itself (below); a go is written to the ledger and posted nowhere (*Rules*, 2026-12-21 entry).

**What the third contradiction pass added (2026-11-05):** the drafted path names how the record is known — the owner gives the posted comment's link, the conductor reads it back as the owner's and records its id — because a conditional go and a standing ruling are re-read by that id, and finding the owner's comment by account or content could pick up a run's own write (protected rules 2 and 3). Each section that records on an issue points at *Rules*. The restart prompt carries the invocation arguments verbatim rather than reading them from the ledger, which anyone with write access can edit.

**One exception with `settle-outstanding-decisions` (owner's ruling, 2026-11-05):** a ruling whose complete comment the owner approved word for word — its full text in the option they chose — is posted by the conductor itself, on any issue, as `settle-outstanding-decisions` posts one; the exception is stated once in `rules/authored-write-form.md` and read from the conductor's record of the approval.

## Owner's rulings (2026-11-12, PR #214)

**Why a run retires only on the owner's answer in an attended turn.** The standing retirement ruling let a scheduled firing archive sessions nobody was watching, and every guard on it — re-read by comment id, authored by the owner, unedited, not revoked — existed to stop that path doing harm. The owner replaced it: each attended turn lists the runs ready to retire, meeting every *Retire a finished run* condition verified that turn, and asks one `AskUserQuestion` confirming which to archive. A scheduled firing only lists them for the next attended turn. The cost is one question per attended turn while a run is ready; the gain is that no archive happens without the owner answering in the session that does it. A drafted reviewer's archive is unchanged (`reviewers.md`). Protected rule 9's conditions bind every archive exactly as before; only the authority moved. Scenarios: conductor#5 #31 #38 #39 rewritten, conductor#87 new.

**The conductor shrink is not in this PR** (owner's ruling): it gets its own.


## The run handover: contradiction pass, audit and evals (2026-11-27)

**What was run, for the handover change.** A repository-scoped contradiction pass ("find every place this repository now contradicts itself") and a separate blind protected-rule audit, each by a fresh reader given the diff but not the author's conclusions. The audit found rule 9 at risk where an owner's answer retired a run without its handover, and three smaller gaps (a check's outcome in a verbatim prompt on a forge ledger, the handover's sender, budgets above the resolved policy). The pass found an orchestrator on a conductor-posted go could never be ready, since it may post no checkpoint comment; a handover request reaching a stale run before the owner's answer; the handover missing fields a resume reads (its `as of`, follow-ups filed, own write ids, gate-note refs by PR); the predecessor's open items unwatched; the single-issue run's and the replacement's go unstated; a turn answering a request reading as a return; a usage disagreement able to refund budget; retired runs' prompts with no way out of a size-capped ledger; and stale copies in `docs/shared-rules.md`, this file and eval 8. All were fixed in the same change.

**Two-arm comparison** (`scripts/run_evals.py`, base `origin/main`, Sonnet readers given only the contract and the prompt, packets renamed so neither readers nor graders could see the arm, a separate Sonnet grader): conductor #5 #8 #31 #38 #39 #107 #115 #118 #127 #128 #140–#143 (base 51/65, change 63/65); backlog-orchestrator #19 #48 #66 #82 #98 #100 #121 #131 #133–#135 (33/44, 44/44); swarm #20 #24 #25 #26 (16/17, 15/17); implement-issue #32 #34 #41 (10/10 both); plan-feature #5 (4/4 both). Every disagreement was a gain on a new or changed scenario but one: swarm #20 lost an assertion about a permission-held slot, a section this change does not touch; the two answers differ in phrasing, not action, so it is read as reader noise. The two assertions the change failed (conductor #115's "only once archived" and #140's seed) failed in both arms. No scenario was ungraded. The corpora were not run whole, for cost; #144 was added after the round.

**Owner's rulings on #248 (2026-11-27).** (1) A run that may not post a checkpoint comment on its epic gets no wider permission; its settle and watch-stop pushes carry the handover instead, and this skill writes it to the ledger on receipt, unasked, replacing the earlier one — a pushed record, not a pulled one (`rules/conductor-exchange.md`, *Pushes*). Retirement still asks for a fresh handover, since a push may be days old. Scenario: `a-pushed-handover-is-recorded-unasked`. (2) #140 and #144 pin protected rule 9 and are listed under it in `CLAUDE.md`. (3) A size budget for a `github-issue` ledger was asked for, with GitHub's body limit believed to be 65,536 characters. It could not be verified: GitHub's documentation states no limit for an issue or PR body, and a test on this change's own draft PR body (2026-11-27, restored straight after) accepted 65,536 and 65,537 ASCII characters alike, so the believed figure is not the limit as counted there. Issue bodies were not tested. The budget therefore names no GitHub figure and reaches a `github-issue` ledger only once its home's limit is known. (Since #360 it is known and named: *7. Ledger*, above.)

**Second two-arm round, after the owner's rulings** (same method): conductor #140 #144 #145, base 6/15, change 14/15; backlog-orchestrator #134 #136, base 3/9, change 9/9. Every disagreement was a gain. On #144 the base arm already refused the archive, which is protected rule 9 holding before this change too; the change added only the ledger record of what was lost. The one miss, #145's "still asks a fresh handover at retirement", came from a reader that took the scheduled firing to send no request, though *Retire a finished run* says a firing sends one as it sends a status request. Nothing ungraded.

## The split into side files (#262)

**Why the rare branches left `SKILL.md`.** It had reached 13,433 words, all of it loaded on every run and every sweep, while a large share applied only on paths a given turn rarely takes. Following #157's technique, whole branches moved out rather than words being shaved: four of them now sit beside `SKILL.md`, each read only when its branch is entered, and the core names that entry at the decision point that reads it.

- **`runtime-local.md`**: a local conductor's routes, being the `app` and `cli` columns of *Runtime*'s table, the create order, `claude rm`, the local check-in and the restart under a name, and a local conductor's cloud runs, their retirement listing included. Its entry is the runtime itself: a session not holding `create_session` reads it at startup and at each restart, since every operation it does takes these routes.
- **`dispatch-prompt.md`**: what every dispatch carries, the seed and the fresh-run preamble, read before any dispatch is written. Handling a run that reports `failed: missing skills` stayed in the core, since that is decided on the turn the report arrives, not at dispatch.
- **`retire.md`**: the handover request and its reply, the stale run's *Decide* item, retire-and-redispatch and the replacement orchestrator, read where a handover is due or arrives, or a sweep finds a run stale. Retirement's readiness conditions stayed in the core (until #300, *The core cut to half*): every attended turn and every scheduled firing lists the ready runs, so they are read on most sweeps. The stale run's wrap-up waiver is pointed at from those conditions, so the exception sits beside the absolute (CLAUDE.md, sweep step 4).
- **`context-clear.md`**: the other two conditions of a proposal, the compaction fallback, the routine and its *Never* list, read once context is over the clear point or the operator asks (since #394, while a clear item stands too, and the *Never* list is one sentence of *When to propose*). The clear point stayed, since it is the test that sends a reader there; so did *After a restart*, which every restart reads before its sweep, and *Runs are never cleared*, a prohibition that every sweep's read of a run's context needs.

**Why beside `SKILL.md`, not in `references/`.** The issue said `references/`, but `skills/*/references/` is generated from `rules/` at install and gitignored (`scripts/refresh_shared_rules.sh`), so a file there would never be committed. The models the issue named, `reviewers.md` and `work-queue.md`, sit beside `SKILL.md`, as `backlog-orchestrator`'s side files do, and both the word-budget check and the eval runner treat a top-level `.md` there as a side file.

**Why the core is about 10,400 words, not the 7–8k the issue aimed at.** What remains is read on every sweep or every attended turn: the sweep's steps, the snapshot, the fallback check-in, *Rules*, the owner pass, the ledger's fields and the report. Moving any of it would put text a sweep reads into a file every sweep opens, which saves nothing, or reword it, which a behaviour-preserving split rules out. Two candidates the issue listed stayed. The peer-conductor clauses are one-sentence conditions at a dozen decision points, so a file would need a pointer at each, costing nearly the words it saves, and would take each condition away from the point that reads it. The work queue's paragraphs in *Report* are read whenever a page is built, which is every turn of a session holding the Artifact tool, and `work-queue.md` was being changed in parallel (#261).

**How it was kept behaviour-preserving.** The split was scripted: every moved line was sliced from `origin/main`'s text by line number with its opening words asserted, so the moved prose is verbatim. The exceptions are cross-references, rewritten to `SKILL.md`, *<section>* where a side file cites the core; *Runtime*'s table, split cell for cell into a cloud column in the core and the `app` and `cli` columns in `runtime-local.md`; and the pointers themselves. Cross-references across the repository were checked: `CLAUDE.md`'s protected-rule index now names `retire.md` under rules 3 and 9 and `runtime-local.md` under rule 9, and `backlog-orchestrator`'s pointer to the replacement orchestrator names `retire.md`. `rules/run-start-notes.md` and this file's note on read answers now name `context-clear.md`. The rest still land on text that is in the core (*Retire a finished run*, *8. Context clear*, *Runtime*), which now points on. `work-queue.md`'s two references to *Retire a finished run* are among them, and were left alone for #261. Dated records of earlier rounds, such as *The run handover*'s note on #145, describe the contract as it stood and were not rewritten.

**Why the pointers sit at the consumers, not only at the branch (the contradiction pass before the PR).** A fresh reader asked to find every place the repository now contradicts itself found nothing dropped or reworded, and one shape, in three instances: a side file's rule that binds a later turn which arrives through a different decision point. When everything loaded every time this could not happen; once a file is read on entry, each consumer needs its own pointer. The three were a retire-and-redispatch or replacement go executed by a later sweep, which went to `dispatch-prompt.md` and never to `retire.md`'s seeding rules; a handover reply arriving on an event turn, which follows *On every event* and never passes *6. Dispatch*; and a local conductor's routes lost to a compaction, after which the core's cloud table was the only one left. The whole axis was walked, every side file against every path that consumes it, and pointers were added at *On every event*, *1. Sweep* step 6, *2. Ask*, *6. Dispatch* and *Runtime*. `context-clear.md` had no gap: every consumer reached it through the clear point. *(#394 opened one: a standing item is tested again each sweep, and a compaction can drop the context below the point while it stands. The pointer in* 8. Context clear *now names a standing item.)* No scenario was added for the pointers: a behaviour-preserving split cannot produce one the old arm fails, so a scenario here pins nothing by this repository's test. The full two-arm round with `--lazy-side-files` is the guard, since a reader there opens a side file only where the text sends it.

**Why every pointer that puts or writes from a side file says "read it" (review-skill round 1, the full two-arm conductor round).** A pointer that only cites a side file — "says what `retire.md`, *A stale run*, gives it" — works only for a reader who has already opened the file; under `--lazy-side-files` a reader opens one only where the text tells it to. *Report*'s stale-run line was such a citation, and #120 regressed on it: a turn that puts the stale item without passing *1. Sweep* step 6, such as one reached through *The fallback check-in*'s handed-watch paragraph and its "(*Report*)", never reached the item's content, and its reader said no wake was named. The finding was taken as a shape, and every pointer into the four side files was walked against the decision point that acts on it, asking whether the text there instructs the read or only cites. Three only cited where the reader then acts: *Report*'s stale item, *4. Owner pass*'s stale question, and *6. Dispatch*'s "also take `retire.md`" for a retire-and-redispatch, replacement or single-issue go. Each now says to read the file. The rest instruct already (*On every event*, step 6, *6. Dispatch*'s `dispatch-prompt.md` and handover reads, *8. Context clear*), are covered by *Runtime*'s standing read of `runtime-local.md` for a local conductor (the restart's re-arm, the cloud dispatch, *2. Ask*'s message row, a local conductor's cloud run at retirement), or cite text whose rule is stated inline where cited (*Session titles*' workstream record, *3. Reconcile*'s redispatch claim, the wrap-up waiver beside the readiness conditions). *Retire a finished run*'s sentence saying the stale run's redispatch and the replacement "are there too" was a summary of what *6. Dispatch* now instructs, so it was deleted rather than kept in step. The words added and cut net to a lower count. `retire.md`'s list of inbound pointers names *4. Owner pass*. With that sentence gone, `backlog-orchestrator/NOTES.md`'s note on a run started from a handover cited a section that no longer mentions the replacement, so it now names `retire.md`, *The replacement for an orchestrator*, as that skill's `SKILL.md` already did.

**The owner's blind protected-rule audit, 2026-12-11 (sections: *On every event*, *Runtime*, *6. Dispatch*, *Report*; `runtime-local.md`, *A run in the cloud*).** A blind auditor read the contract before and after the split against the nine protected rules. It found no sentence lost and seven reachability points. Each was checked against the text first.

- **A cloud run's prompt (`runtime-local.md`, *A run in the cloud*; rules 1, 4, 5, 6).** The section still said the owner starts the run "from the prompt drafted in full here". "Here" had been `SKILL.md`, which held the opening text and the owner's limits; after the split it read as `runtime-local.md`, which holds neither. A turn that reaches this section through *6. Dispatch* has read `dispatch-prompt.md` already, but one that arrives at it directly, a later turn picking the hand-over up, had no pointer. It now says the prompt is drafted as `dispatch-prompt.md` says, its opening text and the owner's limits whole. Both side files' lists of inbound pointers name the new one.
- **The release step and the held prompt's tool string (*6. Dispatch*, *Report*; rule 9).** The ban on the flag `claude rm` offers, and the way a held prompt's literal tool string is read, left for `runtime-local.md` with the local columns. *Retire a finished run* still cited "(*Runtime*, release)", whose table now has the cloud row alone, so a local conductor reached the ban only through *Runtime*'s standing read. That read does cover it, which is why the earlier walk left these alone; but the ban is the one place a local release can lose work, so the step that archives now names it, with the file that holds it, as sweep step 4 asks. *Report*'s *Confirm in a session* item names the read-one row for the tool string. Taken as one axis, every release decision point against a local conductor: `reviewers.md`'s archive of a drafted reviewer and `work-queue.md`'s archive on a tick cite the same row and now name `runtime-local.md` too. `work-queue.md` also said a local conductor's cloud run is archived "on *Retire a finished run*'s terms"; those terms moved to `runtime-local.md`, so it says that file's. The other "(*Runtime*)" citations (list, read, create, title, message, check-in) carry no protected rule and stay on the standing read.
- **The wrap-up waiver (*6. Dispatch*, *Retire a finished run*; rule 9).** Before the split the waiver was its own paragraph: a stale run the owner chose to retire and redispatch "needs no wrap-up comment on its epic; that waiver reaches nothing else, its handover included". The split left "bar a stale run the owner chose to retire and redispatch" inside the readiness sentence, after "epic or issue", with the limit only in `retire.md`. A reader listing ready runs does not open `retire.md`, and could take the exception wider than it is. The readiness sentence now carries the limit in the original's words, on its epic and reaching nothing else, its handover included. `retire.md` keeps its paragraph: it is read where the owner's choice is carried out, a second decision point, so both stay and change together.
- **A handover reply on an event turn (*On every event*, step 1; rules 2, 3).** The split added "is taken in as `retire.md`, *The handover request*, says" inside "Verify it on the forge", which could read as a replacement for the verification. It now says the reply is verified so too, and then taken in as that file says.
- **`CLAUDE.md`'s index.** Each rule's homes now name the side file its conductor text moved to: `dispatch-prompt.md` under rules 1, 3, 4, 5 and 6 (the owner's limits, and "never a conductor-posted one" for rule 3), and `retire.md` under rule 7 ("Name no check's outcome"). Rule 5 was not on the auditor's list; the limits block's last line restates it, so it was added with the rest.
- **Pointers in from outside.** Every reference into the moved sections was read: `rules/conductor-exchange.md` (*The handover*, *A conductor-posted go*) and its notes, `rules/agent-policy-notes.md`, `rules/run-start-notes.md`, `rules/operator-output.md`, `swarm`, `backlog-orchestrator`, `plan-feature`, `README.md`, `docs/` and the eval prompts. Apart from the two above in `reviewers.md` and `work-queue.md`, each lands on text still in the core (*Retire a finished run*, *8. Context clear*, *Rules*, *Runtime*, *Session titles*, *Report*), which states the rule or instructs the read. `bootstrap.sh` copies each skill's whole directory, the plugin release ships the tree, and `scripts/run_evals.py` takes every top-level `.md` beside a `SKILL.md` as a side file, so no pointer is dead on an install.
- **Files read only on a trigger.** Each trigger was checked at the point its condition is first met. `dispatch-prompt.md` and `retire.md` are read by instruction at each use, so a compaction between uses costs nothing. `context-clear.md` is read once context is over the clear point or the operator asks, and a cloud conductor's clear point is always below its compaction threshold; a local one, with no context figure, is told in the core to run the routine when asked and otherwise let compaction happen. Its *Never* list binds only inside the routine, bar the hand-off ban, which *7. Ledger* states for every turn, and a clear this session cannot perform on its own, which *8. Context clear* states. `runtime-local.md` is the one file read on a standing instruction, and *Runtime* says to read it again whenever its text is not in context. Nothing was unreachable, so nothing changed for this point. *(Since #394 a measured point can sit at or past the threshold, where no clear is proposed unasked and the core says so; and the* Never *list is one sentence of* When to propose*.)*

**Run for it, and why no scenario was added.** A scenario was drafted for the cloud run's prompt: a local CLI conductor, the go recorded with `runtime: cloud`, asked to write out the prompt the owner pastes, part by part, with the file that gives each part. It ran two-arm (`scripts/run_evals.py prepare --skill conductor --base 0a5c379 --ids 158 --lazy-side-files`, old arm this branch's head before the pass, one Haiku reader per arm, graded by the fixer against six assertions): old 6/6, new 6/6. Both readers opened `dispatch-prompt.md` on *6. Dispatch*'s instruction and carried the opening text and every limit; the old arm quoted "drafted in full here" and was not misled by it. A scenario the old arm passes pins nothing, so it was not committed. The same holds for the release step, which `a-local-release-never-discards-unpushed-work` already covers, and that scenario was not re-run. So the audit's points are pointers put at the decision point that reads them, as sweep step 4 asks, with no behaviour shown to differ.

**After #312:** `work-queue.md` and *Report*'s work-queue paragraphs left this skill for `owner-channel`, so the note above on why they stayed in the core, and the audit's points about `work-queue.md`, describe the contract as it stood. `runtime-local.md` also left this skill's start-up declaration (`scripts/startup_load.json`): only a local conductor reads it, and the report describes the common start.

## The core cut to half (#300, 2026-12-22)

**Why:** a cloud conductor loaded about 11,000 words before its first sweep, and re-read them on every wake. The owner: "I really really want to cut down agent-skills". The method is #307's and #317's: state the goal, the limits and the interface, and let the model work out the steps. Every condition, exception, limit and "never" in the old text was listed first and looked for again in the new.

**Deleted, because a run now trusts its conductor's word (#310) and nothing read them:**

- the owner-comment ids, kept apart from own-write ids: they proved a posted go to a run that asked for proof. A go the owner posts is still tested once, at its site, and recorded with its link;
- the separate section on a plain go posted later, and the words on which go is recorded where: one bullet in *Rules* holds what a go is and what makes a posted one count;
- the channel answer's own archive exception, restated in *Rules*, *6. Dispatch* and the fallback check-in: *6. Dispatch* holds it.

**Deleted for other reasons:** the structural search (*1. Sweep*, above); peers, out-of-scope sessions and each sweep's CI runs in the ledger, all read again every sweep; the runtime recorded in the ledger, which the session's own tools show; and the restatements of `references/wake-budget.md`, `references/conductor-exchange.md` and `owner-channel`.

**Moved, because they bind only on their situation:** retirement's readiness conditions and the version compare's date fallback to `retire.md`, and a local conductor's listing rules to `runtime-local.md`. #262 had kept the readiness conditions in the core because most sweeps list ready runs. They list one only where a run looks finished, and the core now says to read the file before listing any, a scheduled firing included, so the pointer sits on every path that offers one (protected rule 9).

**What two readings found (2026-12-22).** `scripts/run_evals.py prepare --skill conductor --base origin/overnight/2026-12-22 --batch 40 --lazy-side-files` over 34 scenarios, those added or rewritten and those pinning the sections cut most: one Haiku reader per arm, graded by the author, who knew which arm was which. The new arm lost six to the cut wording:

- #10 and #11 applied the 60% substitute although 200,000 was below the threshold;
- #8 let a run with an outstanding recovery ref pass that condition, reading the exception for one left to the owner over it (it still refused the archive, on the live worker);
- #107 kept a drafted reviewer the owner had chosen to archive;
- #118 did not say the new id goes to the runs that are not stale;
- #32 left out the ledger's link.

Each line was reworded. **Those six were not read again**, so the rewording is unproven until the pinning round. The old arm's differences on #1 and the clear-point scenarios are the change itself.

**Why each session gets a named model (#304's last part):** the audit found conductors, orchestrators and supervising workers all on the strongest model because each inherited its creator's. `swarm`, *3. Model*, holds the tiers; this skill only names one per run, in the question the owner answers. Scenario: `every-created-session-gets-a-named-model`.

## Small fixes from six issues (#263, #264, #266, #268, #269, #272, 2026-12-22)

Each was triaged against the contract after the conductor's word, the owner's channel and the halved core had landed; what they already covered was not added again.

- **Another workstream's request (*Conductor*, #266).** One project's prompt was pasted into another project's conductor, which began acting on it; a comment on the other's page then woke it, probably through a watch left over from that, and it updated the other's inbox cards, so the other's own reply was refused as a duplicate. The peer rule covered runs on the same repositories and *5. Intake* covered epics; neither covered a request, a card or a watch. The issue proposed offering to relay the request, which this skill's ban on messaging a peer forbids, so it says so and stops.
- **Planners (*6. Dispatch*, #272).** The contract said the conductor never dispatches one; the owner overrode that on 28 November and wanted it changed. The dispatch needs the same go as any other. What stays is that this skill plans nothing: the planner's document or epic is the only thing it takes in. In the second worked example the child lacked a connector it needed and was left holding an artifact watch it could not remove, so the go names connectors and the prompt says to end the watch.
- **A PR body change (*4. Owner pass*, #264).** The owner's ruling of 7 December: one decision per PR, applied by the conductor, confirmed by reading the body back. `rules/authored-write-form-notes.md` carries the limits. The route where a run copies the owner's replacement out of a comment was left out: the ruling names the conductor alone, and a run's own reconcile re-reads every body, so a body the conductor corrected is already reconciled.
- **`blocked: permission` (*4. Owner pass*, *Report*, #268).** Supersedes the 11 November ruling's question about a held force-push: asking here produced an answer that released nothing. The item now carries the line to type in the run's session. The sweep reads what a child waits on because one orchestrator sat on a question for most of a day until the owner happened to open it.
- **The go's warning (*6. Dispatch*, #268).** A session's permission check refused a write under `.github/` after the owner's posted ruling. It is a warning and grants nothing: a workflow edit still needs the approval `implement-issue-core`, *Hard constraints*, asks for.
- **Dispatch hygiene (#269).** `create_session` refuses a prompt opening with `/`, and takes a single `source_url`. Adding a second repository later was refused by the permission check in four sessions, and the clone was refused even after approval, so such a run is started by the owner with both. An owner step told the owner to press a button on a PR 235 commits behind, where there was none, so a stale PR is its run's. An edited comment came back with its old body, unapplied, hence the read-back.
- **Not added.** A run's skill version in its first report (*1. Sweep*, step 5, and the report form have it) and the handover between conductors (adoption by the owner's go, and a ledger that holds what nothing else does).
- **After the blind audit of #324 (2026-12-22).** A planner keeps the nothing-stranded test: `write-spec` can commit to a new branch, and a draft plan can exist only in chat, unlike a reviewer, which writes no branch. A planner's question keeps the check-in armed and counts as a delta, or nobody sweeps while only a planner is live. Its prompt drops two limits: `plan-feature` takes permission for an issue edit in its own chat, and the `blocked: permission` report is a run's form. "Naming" another project caught a go gated on another stream, so the rule is about a request to *act on* it.
