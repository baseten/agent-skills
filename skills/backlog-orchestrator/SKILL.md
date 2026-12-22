---
name: backlog-orchestrator
description: Autonomously executes a bounded dependency-linked implementation wave from GitHub Issues, Linear, or another supported tracker. Can fan the implementation phase out onto a Claude Code Dynamic Workflow when the user opts into one, while preserving a validated issue DAG, per-issue model selection, isolated worktrees, durable remote checkpoints, stacked PR topology, centralized PR supervision, bounded repairs, and restart-safe tracker/GitHub state.
---

# Backlog Orchestrator

Execute a prepared implementation wave autonomously.

This file is the contract. `NOTES.md` beside it holds the reasoning, keyed by section; it explains and never overrides. The other files a pointer here names are part of the contract too, each read where that pointer says its situation has arisen, and `schemas/checkpoint-output.md` holds the fields of the state block and the closing report, binding as this file is.

**First, `references/run-start.md`**: hand off to an installed skill that extends this one where that rule says to, then print the version line before this run's first state block.

## Invocation

This skill takes a bounded issue set (*Invocation and bounded scope*) and owns its scope, DAG and scheduling, worker models, concurrency and budgets, each issue's repository, branch and base, the PR stack, PR supervision through `supervise-prs`, and recovery. **It implements no application code itself.** The skills it needs are in *Model and skill policy*. One ordinary ticket is `implement-issue`'s, never this skill's.

**A Dynamic Workflow starts only from the invoking user's own prompt**: `ultracode` or "use a workflow" wording, or a session already running at `/effort ultracode`. For example:

```text
use a workflow to run backlog-orchestrator on <root/manifest URL>
```

Without it, treat Dynamic Workflows as unavailable for this invocation and use the fallback tiers; never detect one, or silently opt into it. With it, the platform still asks its own launch approval once, at fan-out start, and everything after that runs unattended.

# Core invariants

1. **Tracker and GitHub remote state are durable truth, and truth moves while you read it.** Conversation, workflow and worktree state are caches. Other sessions and the owner write to the same remote: see *Every read is a snapshot*.
2. **Canonical issue identity is the full issue URL.** Short keys/numbers are display helpers only.
3. **A run is bounded.** Never turn one build-order ticket into an open-ended project crawl.
4. **One implementation worker = one issue = one isolated checkout/worktree.**
5. **In-flight implementation is remotely checkpointed.** Significant completed work must not exist only in an ephemeral container. Where the parent can reach a worker's checkout, it verifies and captures (*Checkpoint compliance*). Where it cannot — normally the remote-session tier — the invariant rests on the worker's own pushes: the dispatch prompt is the only lever, and the worker's report and the hourly status read (`references/wake-budget.md`, *Live workers*) are what the parent observes. Say which of the two a run relies on.
6. **The model is selected per issue, Sonnet by default** where the selection does not say otherwise (*Model and skill policy*).
7. **Only validated READY work is dispatched.**
8. **Execution dependency is not automatically Git ancestry.** Stack only where code ancestry requires it.
9. **The parent owns long-lived PR state.** Implementation and repair workers are bounded and short-lived, bar one given its PR's watch, which reports that state to the parent.
10. **Retries and repairs are bounded.** Persistent failure becomes `NEEDS_USER`.
11. **Recovery is idempotent.** Never duplicate work, branches, PRs, or repairs after restart.
12. **Merges are opt-in per repository, and gated even then.** By default the run performs no merge. It may merge a PR only through the merge gate, and `settle-and-merge`, *The merge gate*, is that gate's only definition — this invariant and every other site defer to it. Everything outside the gate stays where it was: the user's separate `merge-stack` authorization.
13. **A merge is a scheduling event, not an end state.** The run advances its own frontier off merges someone else performed; it does not wait to be re-invoked.

# Autonomy and interactive prompts

Dispatch is the last point at which the user is expected to be present. Once the preflight completes, the run proceeds unattended: a decision with a documented default takes that default and is reported, never asked.

Never ask the user to choose an execution runtime (bar the one subagents question `swarm`, *1. Runtime*, asks at preflight where no remote tier exists), authorize worktrees or worker dispatch, reconcile a session branch mandate with per-issue branches (*Session branch mandates* decides it), confirm a documented budget cap (apply it and report what was deferred), or pick a concurrency level (derive it from the cap and the machine).

Only these may interrupt the user mid-run:

- a platform-owned approval prompt this skill does not control: a workflow launch, the permission mode, a tool the session must approve;
- a `NEEDS_USER` **outcome** on a node whose governing budget is exhausted — a CI or finding repair out of cycles, an implementation out of attempts — or one that leaves no dispatchable work at all. Every other `NEEDS_USER`, a dependency measure the run cannot observe included, goes in the closing output;
- a `FAIL` validation result leaving no safe independent path;
- a genuine conflict with no documented default, where every available option loses work that cannot be recreated.

**Where the invocation names a conductor, none of these but the first is asked in this session**: each is raised and pushed as a hold (`references/conductor-exchange.md`, *Pushes*).

**A `NEEDS_USER` item on a review thread is never an interruption**: a question, or a repair deferred because `review-repair-cycles` is spent, is reported in the checkpoint output, holds that PR's merge, and reaches the owner at settle (`references/review-feedback.md`, *Reserved for the owner*). There, with nothing left to do meanwhile, the run requests `settle-outstanding-decisions` over the decision-shaped items while `auto-request-settle` is on (`settle-and-merge`, *The settle sequence*, step 4), and that skill's own attendance precondition decides whether anything is asked.

Everything else belongs in the checkpoint output.

## Worker dispatch authority

Invoking this skill satisfies any standing guidance not to use subagents unless the user asked: create worktrees and start worker sessions without a separate confirmation. Subagent workers take the one runtime question instead (`swarm`, *1. Runtime*), since they die with this session.

That authority covers worker dispatch only: never a merge, work beyond the bounded set, or a way round a platform-owned permission prompt.

# Execution runtime

**`swarm` owns the generic rules for dispatching, isolating, supervising and releasing workers**; this file holds their PR- and DAG-specific form. Read the general rule there; where the two appear to disagree, the general rule is the one that was written to be reused. The policy here does not depend on which runtime runs the workers.

## Preferred runtime: Claude Code Dynamic Workflows

Where the user opted into a workflow (*Invocation*), use it **only for the implementation fan-out**. **Before writing its script, read `dynamic-workflow.md` (beside this file).** **Size the fan-out to the `concurrent-open-prs` headroom at launch, never to the whole authorized set**: a running workflow cannot be reached or paused once the cap fills.

**Never use a Dynamic Workflow for PR, CI or review supervision**, after a workflow fan-out included (*Parent supervision loop*).

## Fallback runtimes

Where no workflow was requested, or it cannot honor the DAG or worker constraints, degrade through the remaining tiers of *Runtime selection*; it is no reason to abandon the orchestration. Agent-team primitives may substitute for tier 2 where that experimental feature is confirmed enabled.

## Runtime selection

Choose the runtime at startup by detection, from what is callable in this session, asking only `swarm`'s one subagents question (*1. Runtime: take what is there, and say which*) and never offering a runtime whose tools are absent. In preference order:

1. **Dynamic Workflow** — only where this invocation opted in (see Invocation). It is not autodetectable, and without the opt-in it is unavailable, which is not a question for the user.
2. **Remote worker sessions** — the session exposes a Claude Code Remote `create_session` tool, as a cloud session does whichever surface launched it; neither `origin` nor `environment_kind` gates worker creation. Confirm with one cheap read (`list_environments` or `get_session`), never a speculative create.
3. **Subagents** — the session exposes the Agent tool, and the invocation named them or the preflight question chose them. Unattended, that question stops the run as `NEEDS_USER`; a tier lost mid-run without that answer goes to tier 4.
4. **Serialized execution in this session** — always available, and correct where safe isolation cannot be provided.

What decides between tiers 2 and 3 (a report reaches this run on either; `swarm`, *How a worker's report actually reaches you*):

| | tier 2 | tier 3 |
|---|---|---|
| worker's checkout | out of the parent's reach, so no parent-side verification or capture | the parent verifies and captures |
| isolation | its own container and toolset, and it outlives this session's compaction | shares this machine, its disk and its compaction |
| cost | a container per worker, held until its session is archived (`swarm`, *Concurrency*) | its turns only |

Report the tier selected and, on tier 2, which lever invariant 5 rests on. `runtime: subagents` selects tier 3 for an owner who would rather have the guarantee than the capacity.

**This run's session-name prefix is `bo`** — `bo/<run-id>: <issue>`, for example `bo/a41f: api#348` — under `swarm`'s naming rule, which says why a sweep never matches on the name. **This session's own title is `Orchestrator: <repo> · <epic or run>`**, set at startup where the session has `set_session_title` and is not already titled so, and again when it takes on a new epic (`references/conductor-exchange.md`, *The run's title*). Both are for finding a session, never for deciding what is this run's.

`swarm`, *Remote worker session arguments*, owns the rest of what a worker session is created with and checked against, and the two capabilities the rest of this document divides on: checkout reachability and the message channel.

### Review and repair sessions

Where dispatched sessions, rather than a trigger comment, perform a repository's review or repair — or, under `ci-mode: integration-branch`, a gate runs in one — they are workers like any other: `swarm`'s countermand, report requirement and releasable test apply, and step 11 reconciles them.

| session | dispatched by, with | what it may push |
|---|---|---|
| **review** | this run, one per PR head: `source_revision` the PR branch, **no `outcome_branch`** | nothing |
| **repair** | `supervise-prs`, through `swarm`, or by a watching worker, `direct`: `outcome_branch` the PR branch | new commits, and updates from the base as *Branch updates* says (`references/agent-policy.md`), never another rewrite of history |
| **gate** | `supervise-prs` for a PR head (*Integration-branch CI*, step 3), this run for the full tier (`integration-branch.md`): `source_revision` the head it gates, **no `outcome_branch`** | its probe and its gate note only, to the notes refs its dispatcher assigned it alone; its probe refused, nothing, the check lines going in its message. It edits nothing |

**A review session** posts one PR review with event `COMMENT`, never `APPROVE` or `REQUEST_CHANGES` — a body, plus inline comments each rooting a thread — or one ranked comment, per the repository's convention. That review is the one carve-out from the run never rooting a thread (`references/review-feedback.md`, *The thread-root test*). **Record the id of the review and of each inline comment** from the session's report, which must name them, or from a read of the review by its id where the report names only that — never by content.

The convention is passed to `supervise-prs` as performed by the `caller`. Each round that skill reports owed, with its head, is a review session this run dispatches, first hiding the round it supersedes, by those ids, where `references/posting-identity.md`, *Hiding settled comments*, allows it. **Only a repair session spends `review-repair-cycles`**, which counts pushed repair passes, never review rounds.

### Bounded runtime probing

`swarm`, *Bounded runtime probing*, owns the attempt budget and when a tier is given up. Also detect:

- native worktree isolation, local `git`, authenticated `gh`, GitHub MCP and tracker-specific tooling;
- whether Claude Code's own background PR watch is active for this session (`supervise-prs`, *One PR, one supervisor*, acts on it) and, if so, whether its auto-merge is enabled: that merges outside invariant 12's gate, so it is disabled or reported before autonomous work proceeds;
- installed required skills, listed bare or under a `<plugin>:` prefix.

Prefer a native capability where it does the job safely; tracker and GitHub remote state stay the recovery truth.

## Transport precedence

For every tracker or forge read and write, in order:

1. a first-class MCP tool for that operation;
2. an authenticated CLI (`gh`, `linear`, equivalent), running locally under the user's own credential;
3. raw HTTP against the API, only where neither exposes the operation at all. **Record each descent to it**: which operation, and why no higher tier exposes it.

**A higher tier that cannot ask incrementally where a lower one can** — no `since` bound and no conditional request (`references/watch-and-read.md`, *Allowances belong to the credential*) — counts as not exposing it, recorded the same way.

**Two operations never go to tier 3:**

- **a GitHub dependency-edge read where the scope spans repositories.** Raw HTTP drops cross-repository edges with no error. With no higher tier, the result is the validator's `dependency transport unavailable`, with prose the only source (`validate-backlog`, *GitHub dependency reads depend on where you are running*): a proceedable warning, where the fallback would leave an unproven boundary no proof can clear;
- **a hide** (`references/posting-identity.md`, *Hiding settled comments*): where no higher tier sends it, it is skipped.

**Every relationship read is provisional until validated below, whichever tier produced it**: what under-reports is the credential's scope, not the transport. Raw HTTP gets the extra scepticism.

## Proving a transport can see the graph

Before depending on **relationship data** — dependency edges, hierarchy, cross-repository links — prove the transport can see it: any transport can return a partial result with a 200 and no error. `validate-backlog`, *Transport visibility*, owns the model, and its rules bind every relationship read this run makes, not only the preflight's. What they decide here:

- **What proves**: a successful native read of an issue's blocked-by list, for that issue's own repository, empty included; for anything else, a known-true case — an edge this run just wrote, or one the user confirmed. **A failed read proves nothing and is never an empty list. A second read never proves**, whatever credential or transport made it. With neither proof, report the boundary as unproven.
- **What must be covered**: each scope boundary the graph crosses, by a control of the same shape as what the run consumes, so a graph spanning repositories needs a cross-repository edge.
- **Enumerating the scope is itself such a read.** Take the boundary list from something independent of it: the issue set the user supplied, the manifest's own prose listing, or a second enumeration, where a differing count is the finding and a matching one proves nothing unless one of them had proven visibility.
- **What ends a proof**: a changed credential identity, a reauthentication, a restart. An authorization error ends every proof bound to that credential, across every transport using it.
- **An absence seen through an unvalidated transport is "not visible via `<transport>`"**, never "does not exist" (`references/absence-is-not-a-verdict.md`).

**Record each validation per credential, transport, boundary and class of read**, with a non-secret identity of the credential (account and scopes, an expiry, a fingerprint — never the credential itself), so a later read or a restart does not fall back to an unvalidated one.

## Posting identity

Apply `references/posting-identity.md`. This run holds the map: it passes the whole map to every worker it dispatches (*Implementation worker contract*) and merges every entry a worker or repair returns (*Parent supervision loop*, steps 1 and 4).

## Authored write form

Apply `references/authored-write-form.md` to what a write looks like, `references/posting-identity.md` to which author it carries, and `references/establish-do-not-assume.md`, *You are about to assert it*, to what it may claim about existing code or current state, this run's own state block and checkpoint included. Read each at that path, not in a repository's `rules/`, which an installed run does not have. This run edits a created PR's body only where *Editing a PR body after it is created*, in the first, allows it, a late coverage retrofit (`graph-evidence.md`, *A coverage finding*) included.

# Tracker abstraction

Determine the tracker from each canonical issue URL: GitHub Issues (`https://github.com/.../issues/...`) or Linear (`https://linear.app/.../issue/...`). Use another only where reliable read, status, dependency and PR-linking support exists.

Prefer its native structured metadata: hierarchy, `blocked by`/`blocking`, status, and project, priority or build-order fields. **On GitHub a dependency read depends on the probed transport**: no MCP read exists, an authenticated `gh` provides one, and with neither, prose is the only source and every blocker set is unproven (`validate-backlog`, *GitHub dependency reads depend on where you are running*). Linear is unaffected. Carry whichever state the validator probed into every dispatch prompt.

Also inspect descriptions and comments for explicit dependency language, which may not have been normalized yet.

## Completion semantics

### GitHub

A correctly linked implementation PR uses a full-URL GitHub closing relationship. Treat issue closed + implementation PR merged as canonical `DONE` — **provided that PR implemented the whole issue.** A PR carrying a coverage finding is linked with `Part of:` rather than a closing keyword precisely so this test cannot be satisfied by it (see `create-pr`), and an issue whose only merged implementation shipped acceptance criteria stubbed, disabled or omitted is not `DONE` however its tracker reads. If a correctly linked merged PR failed to auto-close due to unusual stack/base behavior, explicitly close only after verifying that exact PR implemented the issue — the same verification, which fails for a partial implementation for the same reason.

**Under `ci-mode: integration-branch`, a merge into the integration branch is not completion**: the issue is `DONE` only once the integration PR carrying it merges (`integration-branch.md`, *Merges and completion*).

Closing state is evidence of completion, not a definition of it. Where the two disagree — an issue closed by a merge that did not finish it — the work decides, and the checkpoint reports the discrepancy rather than adopting the tracker's answer.

### Linear

A PR must retain the full Linear issue URL and repository/workspace linking convention. Treat configured terminal Linear status + linked merged implementation PR as canonical `DONE`, subject to the same completeness proviso: a coverage finding means the issue is not done, whatever status the workspace automation moved it to. Do not manually complete Linear issues unless workspace policy explicitly requires that fallback.

# Invocation and bounded scope

Support these entry modes, in preference order. **Whatever the mode, a `[Manual]` owner-steps issue is never in scope and never dispatched** (`references/manual-step-issues.md`), **nor is a stub** — an issue whose first line begins `Stub:` (`plan-feature`, *The child issue*): each is an external prerequisite for whatever it unblocks.

## 1. Parent / epic / build-order issue — preferred

Treat the supplied root as the execution manifest.

Default authorized implementation set:

- direct sub-issues;
- recursive sub-issues/descendants;
- issues explicitly named by the manifest as implementation items.

External dependencies may be inspected for readiness but are not authorized for implementation unless explicitly included by the root/user.

Do not absorb work merely because it shares a project, repo, label, milestone, or contextual link.

**A follow-up this run filed for a deferred review finding is never in its own scope**, though it is a sub-issue of an in-scope issue (`resolve-pr-comment`, *Findings deferred to a follow-up*): the run knows it by its issue URL, which `supervise-prs` records as filed and the state block carries run-wide (`schemas/checkpoint-output.md`, *policy and merges*), never by its content (`references/posting-identity.md`), and a restart's re-expansion excludes the URLs the last state block holds. **One whose URL no record this run holds is not known as this run's, and is not dispatched on that reading either** where it may be one whose record was lost: a descendant created after the last state block's `as of` is raised as a `NEEDS_USER` item — take it up in this run, or leave it to the next invocation — never dispatched unasked. A restart with no state block at all is a fresh invocation over the manifest, which takes it up as any later invocation does. A later invocation over the manifest takes it up like any other descendant — that invocation is the owner asking for it.

The root itself is coordination metadata unless it contains independent implementation acceptance criteria.

## 2. Explicit issue set

The supplied full issue URLs form the implementation boundary. Read external dependencies for readiness only.

## 3. One or more project boards/projects

Projects are discovery surfaces, not execution graphs. Combine FE/BE/shared projects into one candidate DAG. Prefer an identifiable selected build-order/root issue before dispatching broad project work.

# Mandatory validation preflight

Before dispatching any **new** implementation worker, invoke `validate-backlog` on the entire bounded scope — `shallow` by default, deeper over the nodes *Escalating to deep validation* reaches.

**First, on entry to one of these, read its file and follow it:**

| entry | file |
|---|---|
| this invocation resumes an earlier run of this orchestration — the same manifest re-invoked after an interruption or session exit, or a checkpoint a previous run returned | `restart-resume.md`, before the preflight, its steps in order; its step 2 is this preflight |
| a repository's `ci-mode` resolved `integration-branch` | `integration-branch.md`, before this preflight: it adds conditions the mode needs, one established by pushing, and a missing one holds that repository's dispatch |
| a repository's `ci-mode` resolved `deferred` or `integration-branch` | `ci-hygiene.md`, at the first preflight, before the first parallel wave: **a gap it finds holds dispatch** into that repository |

**The run's first preflight also reads policy**: each in-scope repository's `.claude/agent-policy.json`, per `references/agent-policy.md`. Later preflights, a frontier advance's included, reuse that snapshot and revalidate only the graph; a restart is a new run and takes a fresh one.

**Where a repository resolves a merge grant** — `auto-merge: true`, or `ci-mode: integration-branch` for PRs into the run's integration branch — its PRs open ready (`create-pr`, *Creating and verifying the PR*), unless the gate is unreachable for the run (*Model and skill policy*). Where its `CLAUDE.md` or `AGENTS.md` mandates drafts, classify the rule as that section does and report it here, never silently: an open-as-draft rule yields to the policy file; a stays-in-draft-until rule, or one that cannot be told apart, holds its PRs as drafts, never published or merged.

**The validator's normalized DAG is the scheduling graph.** Reject any runtime's or worker's attempt to reorder or re-scope the backlog; accept an edge a worker verified against its own issue, which is evidence and not re-planning (*Outcomes*).

| result | action |
|---|---|
| `PASS` | proceed |
| a node carrying `PREMISE_LIKELY_RESOLVED`, whatever the result beside it | **never dispatch it**: its cited defect is absent on another repository's current default branch, with the replacement present. It is **not** `DONE`, which needs completion evidence this pass lacks: classify it `NEEDS_USER`, surfaced with the evidence and the revision it was read at. It keeps its edges |
| `CITATION_UNVERIFIED` | a warning that changes nothing about dispatch |
| `PASS_WITH_WARNINGS` | proceed only where the warnings do not make ordering unsafe |
| `FAIL` | stop the affected paths; continue only branches the validator confirmed independent and safe |
| **unproven relationship visibility over dispatchable scope**, from any validator or tool, at any level | blocking, always: you cannot weigh what you cannot see, so "it probably does not affect ordering" is not available |
| **`dependency transport unavailable`**, the one exception to that row | proceed, on the three conditions below: what is missing is known, and uniform across every issue |

**`dependency transport unavailable`** means no transport here exposes a dependency read, so it is never proven later and no path waits for it. Dispatch proceeds only where the run records it on its state; carries it into **every** dispatch prompt, so no worker reports a false visibility disagreement or waits for a proof that cannot exist; and states it wherever it reports readiness, since a READY computed from prose alone is a narrower claim.

**Measure any baseline a ticket tells workers to diff against** — "~40 pre-existing type errors", "these tests already fail" — before it goes into a dispatch prompt, since a wrong one hides new failures. Measure once per **repository, base revision and check**, pass each worker only its own, and correct the ticket's claim in the checkpoint output. Run repo-relative checks from the repo root.

**Never mutate the dependency metadata of the issues in scope**; `normalize-github-dependencies` does that when requested. An issue this run files itself has its own `Blocked by:` set as native edges through that skill (`references/manual-step-issues.md` for a manual step).

## Escalating to deep validation

Shallow mode can establish that an edge is *satisfied*, and nothing about whether the deliverable behind it covers what the consumer needs. So escalate **automatically** — applied and reported, never asked — when the bounded scope shows any of:

- **a cross-repository consumer edge** — an in-scope issue depends on an issue in another repository, the primary trigger, an earlier wave's merged backend included;
- **an issue whose text hedges about its inputs** — "may require", "additional providers may be needed", "assuming X exists" — or an acceptance criterion naming a capability no in-scope issue delivers;
- **a dependency satisfied by an issue that closed in an earlier wave**, where nothing in this run verified what that issue exposes.

**A single-repository wave with no hedged inputs does not escalate**; deep mode otherwise runs only on request.

**When a trigger fires, read `deep-validation.md` (beside this file) before running the escalated preflight** — the first, a restart's and a frontier advance's alike.

# Default usage safeguards

The limits and their defaults are the keys under *Policy keys and defaults*; an invocation argument and the repository's policy file override them as `references/agent-policy.md`, *Precedence*, states, including the keys an invocation can switch off but never on. Dynamic Workflows override none of them. What each bounds, where its name does not say:

- `concurrent-workers` — implementation workers at once, in place of `swarm`'s default cap (*Concurrency: a ceiling, and the caller sets it*, which says how many of them run);
- `concurrent-open-prs` — this run's PRs open at once; `new-issue-budget` — issues newly started per invocation;
- `implementation-attempts` — attempts per issue in total, the first included; `model-escalations` — how many of an issue's implementation retries may use the strongest model;
- the three `*-repair-cycles` keys — pushed repair passes per PR; `repair-model-escalations` — strongest-model repair rounds per PR;
- `auto-request-settle` — only whether this run requests the walkthrough; whether that skill may ask stays with its own attendance precondition (`settle-and-merge`, *The settle sequence*, step 4).

**The two budgets bound different things and both apply.** `concurrent-open-prs` is **flow control**; `new-issue-budget` is the **spend ceiling**, which no merge and no close ever restores. Never use cumulative starts as a proxy for how many PRs are open.

**`concurrent-open-prs` is a count of what is open now, recomputed by counting on any pass, never a ledger:**

- **a slot is held by** every open PR this run tracks, created or adopted, and by every implementation worker in flight from dispatch until its PR exists, it returns without one, or lost-worker recovery declares it lost. Repair workers hold none;
- **a slot is released** the moment its PR is merged **or closed unmerged**, never deferred to settle;
- **at restart** both halves come from durable truth, never run state: adopted PRs, and the live implementation workers adopted from a stopped predecessor by provenance (`restart-resume.md`, step 1). An adopted branch holds a slot only once a worker resumes it, which is a dispatch like any other;
- **where the runtime gives a restart no session list** — subagents, a workflow fan-out, some remote runtimes — it cannot see workers a previous parent left running. It can then open up to `concurrent-workers` over the cap, and may resume an adopted branch beside a worker still on it: report that restart as possibly over the cap by that bound.

**When the bounded scope exceeds `new-issue-budget`, do not ask which issues to drop.** Start that many in scheduling order — DAG readiness first, then how much downstream work each unblocks — and name the deferred ones in the checkpoint output, for the next invocation to adopt. A different cap comes from the invocation; a `0` there is treated as `references/agent-policy.md`, *Fail-closed handling*, treats one. Work already adopted is not newly started at a restart.

| reached | do |
|---|---|
| `new-issue-budget` | stop starting new issues, and keep supervising through to settle |
| `concurrent-open-prs` | pause dispatch, keep supervising, and resume on the next release (*Frontier advance on merge*, step 5) |

On neither does the run return a checkpoint, unless *Stop conditions* says the runtime cannot stay active. Say in the checkpoint which of the two is holding.

**`review-repair-cycles` counts pushed repair passes, not review rounds** (`supervise-prs`, *Budgets*, which says how both numbers are reported in every status line that mentions a repair round). Carry both into the checkpoint, and do not raise the default from a round count.

**A budget exhausted on a node is `NEEDS_USER`, never another speculative attempt** — as an **outcome** where an implementation budget is spent, and for a PR's repair budgets as `supervise-prs`, *Budgets*, states. Continue unrelated DAG branches.

## Policy keys and defaults

The policy file — `.claude/agent-policy.json`, its schema, precedence, resolution, fail-closed handling and the merge permissions — is stated in `references/agent-policy.md`. Apply it from there. The keys this skill reads, with their defaults:

```json
{
  "concurrent-workers": 4,
  "concurrent-open-prs": 12,
  "new-issue-budget": 12,
  "implementation-attempts": 2,
  "model-escalations": 1,
  "ci-repair-cycles": 2,
  "review-repair-cycles": 2,
  "finding-repair-cycles": 2,
  "repair-model-escalations": 1,
  "lost-worker-redispatches": 1,
  "auto-request-settle": true,
  "ci-mode": "per-pr",
  "integration-branch-prefix": "integration/",
  "branch-update": "rebase",
  "minimize-ci-runs": false,
  "review-defer-severity": "off",
  "publish-triggers-review": false,
  "auto-merge": false,
  "manual-steps": null,
  "working-hours": null
}
```

The values shown are the built-in defaults. Every configurable option of this skill's is in that file.

Each resolves from the repository that owns its object (`references/agent-policy.md`, *Resolution*):

| keys | scope | resolved from |
| --- | --- | --- |
| `ci-repair-cycles`, `review-repair-cycles`, `finding-repair-cycles`, `repair-model-escalations`, `branch-update`, `ci-mode` with `integration-branch-prefix` and its alias `minimize-ci-runs`, `review-defer-severity`, `publish-triggers-review`, `auto-merge` | per PR | the PR's repository |
| `implementation-attempts`, `model-escalations`, `lost-worker-redispatches` | per issue | the issue's repository |
| `manual-steps` | per owner step | the repository the step concerns |
| `concurrent-workers`, `concurrent-open-prs`, `new-issue-budget`, `auto-request-settle` | per run | the manifest's repository; an explicit issue set contained in one repository uses that repository; a multi-repo set with no manifest uses the built-ins |
| `working-hours` | per run | the repository this run was invoked on |

### Review feedback

**Stated in full in `references/review-feedback.md`.** What the run may auto-fix (the kind test), the thread-root test, the rule that the run never roots a review thread and its dispatched-review-session carve-out, the reservation of a `NEEDS_USER` thread for the owner, and which threads are unhandled all live there; `supervise-prs` applies them to this run's PRs, and this skill reports and gates on the reserved threads it returns.

# Model and skill policy

**Select each worker's model per issue, before dispatch**, by `swarm`, *Model: the caller chooses, by how failure shows*: on failure visibility, never task size. **Sonnet is this skill's default**, where that skill's mid tier lands for implementation and repair work. Never accidentally inherit the lead's model; a runtime with no per-worker selection runs every worker on what it gives. The orchestration context may use the strongest available model: it acts on the owner's rulings, evaluates merges and dispatches escalated repairs. A PR's watch runs mid-tier, in a worker where `swarm` allows it (*A worker that watches its PR*).

An implementation retry escalates by that skill's evidence rule, never on exhaustion, at most `model-escalations` times per issue. **That ladder is a floor under the selection, not the mechanism**: it never sees the confidently wrong worker, whose green PR fixes the one site its ticket named of three, or does exactly what the ticket got wrong.

**A repair round's model is `supervise-prs`'s to choose** (*Repair dispatch*): it escalates on evidence, not on exhaustion, and an escalated round still consumes its cycle.

**Required skills**, which workers inherit or preload. **Any dispatched worker — implementation, repair, review or watching — whose required skill is unavailable returns `BLOCKED`, never an improvised replacement.** The last column is what this run does where it needs the skill itself:

| needed for | skills | where one is unavailable |
|---|---|---|
| an implementation worker | `implement-issue-core`, `create-pr`; `review-docs` where the repository documents the documentation-review routing, since without it the worker silently falls back to the ordinary trigger | the worker's `BLOCKED`, as above |
| PR supervision | `supervise-prs`, `repair-pr`, `resolve-pr-comment`; `review-docs` under the same routing | a worker's `BLOCKED`, as above; in this run's own loop, as the *settle* row |
| dispatch, release, capture, blocked and lost workers | `swarm` | the run dispatches nothing and raises `NEEDS_USER` naming it |
| the preflight | `validate-backlog` | as the *settle* row; with nothing validated, invariant 7 dispatches nothing |
| settle | `settle-and-merge`, `summarize-wave`, `settle-outstanding-decisions` (only while `auto-request-settle` is on), `plan-merge-order` | the wave does not stop and nothing is improvised: that step's outputs are absent and reported, and a gate whose summary inputs never existed stays shut (`settle-and-merge`, *Merge behavior*) |
| the merge gate, wherever any repository's resolved `auto-merge`, or `ci-mode: integration-branch`, leaves it reachable | `merge-stack`, checked at the run's first preflight | **the gate is unreachable for this run**: no stopped wave and no raw merge. Report it at the preflight and wherever the gate would have been evaluated, with a closing `NEEDS_USER` naming the skill, so the owner can install it or keep merging themselves |

# Durable remote state and restart

Classify in-scope issues from tracker + GitHub remote evidence: `DONE`, `PR_OPEN`, `CI_RUNNING`, `CI_FAILED`, `IN_REVIEW`, `MERGED_TO_INTEGRATION`, `IMPLEMENTING_REMOTE`, `READY`, `BLOCKED`, `BLOCKED_EXTERNAL`, `NEEDS_USER` or `NOT_READY`.

- `MERGED_TO_INTEGRATION`, under `ci-mode: integration-branch`: its PR merged into the integration branch and the integration PR carrying it not yet merged. Credited as merged for same-repository readiness, never redispatched, never `DONE` (`integration-branch.md`, *Merges and completion*).
- `NEEDS_USER` includes a node `validate-backlog` returned `PREMISE_LIKELY_RESOLVED`, which a restart re-derives from a fresh validation rather than from run state.

Prefer durable evidence in this order:

1. merged linked implementation PR + tracker terminal state;
2. open linked implementation PR;
3. remote issue branch with pushed checkpoints;
4. runtime/workflow-local state;
5. local worktree only: a cloud one is ephemeral, so never claim restart safety for unpushed changes.

**An outstanding recovery ref overrides all of it, completion evidence included**: an issue with one against it is never `DONE`. Enumerate the refs matching an issue's branch (named under `swarm`, *Checkpoint compliance*; ended under *Checkpoint compliance*, here) **before** classifying it — a `checkpoints/` branch only at a commit the last state block's recovery-refs row or the handover records, one at any other commit raised and counted outstanding as `swarm`, *The recovery ref's lifecycle*, says. The `NEEDS_USER` a run raised for the ref lives in run state, so without this check a restart re-derives `DONE` from the merge and drops the only copy of that work.

## Restart / resume

**A resumed run reads `restart-resume.md` (beside this file) before the preflight and follows its steps in order** — *Mandatory validation preflight* states what counts as resuming. A fresh session must be able to recover from tracker + GitHub remote state alone.

"Latest unclosed ticket" means the earliest remaining unfinished point in established build order, not the numerically newest issue. Parallel groups may have multiple resume-frontier nodes.

## Started from a handover

**A run a conductor starts in place of a retired one carries that run's handover in its prompt** (`conductor`, `retire.md`) and starts from it as a resume does (`restart-resume.md`), the retired run its predecessor, stopped by its archive, the handover standing in for a last state block wherever it carries the field:

- **its scope is the handover's issue set**, its dispatch order the handover's frontier order, and each drift note goes into the dispatch prompt of the issue it concerns;
- **its budgets are the handover's caps, never above what its own preflight resolves, with the higher of the handover's usage and the preflight's counted against them**, so retiring a run refunds no budget;
- **the handover's open items are this run's**: the reply watch reads their sites as it reads items this run raised, and counts the handover's own write ids as this run's;
- **an open PR the prompt names as owned by another run is not this run's**: never adopted, its issue never dispatched, and its dependents wait on its merge, read on the forge when the frontier is re-read, as on any unmerged work;
- the preflight still runs (`restart-resume.md`, step 2): where its read and the handover disagree, its read decides, and the difference is reported.

## Branch discoverability

Where the repository's branch conventions permit, include the issue key/number (`123-...`, `ENG-195-...`); never break a documented naming rule for it. An orphan remote branch that commits, diff and tracker development metadata cannot map to an issue is `NEEDS_USER`.

## Session branch mandates

A cloud session is usually created with one mandated outcome branch (`claude/<slug>-<suffix>`), told to land all work there and push nowhere else. It applies per session, not per repository, and cannot be removed from inside the session. Read its current value from the session context (`outcomes[].git_repository.git_info.branches`), never infer it. Resolve its conflict with per-issue branches without asking:

- **remote worker sessions**, preferred whenever the runtime supports them — give each its own `outcome_branch`, its issue's calculated branch; the parent pushes no implementation code and keeps its own;
- **shared-session workers (subagents, serialized)** — per-issue branches, overriding the mandate on the invocation's own authority: name every branch used in the checkpoint output, and stop if the user says the mandate is externally imposed.

Ask only where the default would lose work: the mandated branch already carries unmerged commits, or an open PR overlapping this scope. A mandated branch holding no commits of its own is not a conflict.

# DAG and PR topology

Classify each validated dependency by implementation reality: hard same-repo code dependency, execution dependency only, shared-parent fanout, cross-repo scheduler dependency, or external prerequisite. Ordinary PR base/head relationships are the durable stack representation.

- **A same-repo chain** `main -> A -> B -> C`: B targets A's branch, and C targets B's.
- **A fanout** from A to B and C: both target A, and never each other merely because of timing.
- **Several unmerged sibling dependencies with no valid common base**: block, never invent an integration merge.
- **A cross-repo dependency** is a scheduler edge only, never Git stack ancestry.

**Under `ci-mode: integration-branch`, the integration branch stands where the default branch does** — `integration -> A -> B` — for that repository's issues; read `integration-branch.md` before dispatching into it.

# Implementation worker contract

Each implementation worker owns one issue in one isolated checkout, cut from the exact calculated base: a dedicated worktree, runtime-native isolation, or an exclusive runtime clone. Concurrent workers never share a mutable checkout or index; where isolation cannot be provided, serialize that repository.

**Under `ci-mode: integration-branch`, `integration-branch.md`, *Worker gate records*, adds to steps 5, 7 and 11, to the gate the prompt carries, and to what a returned gate report counts for.**

Before dispatch:

1. calculate and fetch the exact required base;
2. create or identify the issue branch;
3. allocate the isolated checkout;
4. resolve shared-resource access details (Shared environment, below);
5. record canonical issue URL -> tracker -> repo -> worktree -> branch -> base -> worker — and, where `integration-branch.md` assigns the worker a gate-note ref, that ref;
6. compose the dispatch prompt so it carries every default the worker skills already own. **A design ruling this run writes into it states the ruling, links the record of it, and names the chosen shape's failure paths** — what persists if a later step fails, what a retry does — because the worker implements a ruling without re-deriving it; the worker records it on the PR with the rest of its choices (step 8);
7. state branch protection explicitly, since the branch assignment does not imply it: the worker pushes **only** to its assigned branch, never to the default branch or any other, including to fix or revert something it just broke. A worker convinced a change must land on the default branch stops and reports instead;
8. countermand interactive questions explicitly, and state the substitute. The worker never calls `AskUserQuestion`, and never waits for a reply or a confirmation, since nobody is there to answer — **bar one question: a refused force-push, asked as `references/agent-policy.md`, *Branch updates*, says**, which the parent surfaces and never answers (`swarm`, *Blocked workers*). In its place:
   - **where its own skill prescribes a stop**, it returns that outcome. `implement-issue-core` returns `BLOCKED`/`BLOCKED_EXTERNAL`/`NEEDS_USER` where scope is materially underspecified, a supplied base is invalid, a prerequisite cannot be observed or a product decision needs approval, and **the substitute never licenses implementing past such a stop**;
   - **for every other open question** — never a finding `review-loop` sets aside, which it leaves unimplemented and returns — it implements the most defensible option and records the question, the choice and the reasoning on the PR. **Where the choice is of a multi-step shape, it records its failure paths too**: what persists if a later step fails, what a retry does, and whether the property that won the choice survives both.

   `swarm`, *Countermanding the worker's ambient supervision posture*, says where this countermand goes;
9. include **the dependency context used to judge this issue READY**, marked as **your complete READY dependency set** — unmarked, it is read as a targeted answer whose omissions mean nothing. It carries the blockers considered and how each resolved; the transport and credential behind the view; **the provenance of each edge**, your own native read or a blocker established from a previous worker's evidence and recorded outside native metadata, which the worker's native read is supposed to lack; and whether that read had **proven visibility** for the boundaries this issue's blockers could cross. Where you dispatch without that proof, say so, so the worker can stop instead of building against it;
10. include **authorization membership**: the bounded authorized set, or a per-blocker flag for whether each is inside it. Only you know it, and without it an authorized prerequisite comes back as an out-of-scope wait. **Wherever more than one open branch targeting the base may generate a migration, read `artifact-collisions.md` before this dispatch**, and say the worker's migration number is provisional (*Cross-branch artifact collisions*);
11. say where its report goes, by carrier (`swarm`, *How a worker's report actually reaches you*). **With the return channel present, the prompt carries `swarm`'s send clause with this session's id**, and the message is the report, which this run writes to its state block before release. **Only where neither a return value nor that channel reaches this run**, the worker records the judgment part of its result on its PR before returning — never on the issue, and nothing where no PR exists. **Never enumerate what the report contains; state it as a subtraction**: `implement-issue-core`'s entire *Output* contract *minus* what this run can read for itself — the branch, the PR, and the session record's `status_bucket`, `pending_action`, `task_summary` and `post_turn_summary` — and minus the gate report, which no forge write carries but a gate note (`references/authored-write-form.md`). It adds back one fact: the head commit the worker pushed, or that it pushed nothing and the head it found;
12. dispatch the worker with `implement-issue-core`, named in the prompt with the issue branch and exact base steps 1–2 fixed — the inputs it knows a caller by (its *Invoked as a primitive, or not at all*) — on the model selected for this issue (see Model and skill policy), and with `review-loop: off` where this run's invocation gives it. **Where the fan-out runs as a Dynamic Workflow, read `dynamic-workflow.md` before writing its script**, state all of this to every workflow worker explicitly, and size it to the `concurrent-open-prs` headroom at launch (*Preferred runtime: Claude Code Dynamic Workflows*).

**A dispatch prompt is followed literally**: a default left out of it is a default skipped, and the fault is the prompt's, not the worker's. So every dispatched prompt carries each of these, and none lets a worker select another ticket when it finishes:

- **The automated review trigger instruction** — the worker's `create-pr` issues it under `references/review-trigger.md` — unless this run explicitly defers review: a choice recorded in run state, naming what review is owed and on which PRs, with the per-PR `review trigger` value **`deferred`**. Left at `pending`, `supervise-prs`, *Adopt*, issues it as an unfinished trigger.
- **The pre-PR gate, derived once per repository at preflight and written out in full**: the base branch's required status checks mapped to the commands that produce them, as `implement-issue-core`, *Final local verification*, derives it, with each entry's outcome vocabulary (its `not locally runnable` and per-change `filtered off` included), where the set came from, and the toolchain CI runs. Never a path to it, which resolves to nothing in a worker's own container, nor a pointer to `AGENTS.md`, which drifts from it.
- **The PR's merge grant**, where one resolves for it (Mandatory validation preflight), so its `create-pr` opens it ready. **Where the base's docs hold PRs of this kind in draft, a held-draft preference instead.**
- **`charter`**, without which `create-pr` records no charter and the chartered-scope check is unavailable (*PR promotion and central supervision*).
- **The shared-file hotspot rule** — `implement-issue-core`, step 4: the rule, not a paraphrase.
- **How a worker settles a checkout against an API response**: each is as old as its last fetch or its request, so where they disagree about something it is about to act on, it re-reads the forge at that moment and refreshes the checkout to match (*Every read is a snapshot*).
- **The environment hypothesis** — `implement-issue-core`, *Final local verification*: a worker inherits nothing of what the repository knows about a service that dies mid-session.
- **The outbound claim check** (`references/establish-do-not-assume.md`, *You are about to assert it*), about the codebase and about the state of what the worker touched — *pushed* and *resolved* above all.
- **The run's whole posting-identity map** — every (transport, credential) entry, not one selected pair — with the instruction to read the worker's own first authored write back and report what it observed (`references/posting-identity.md`). Where its report is a PR comment, the prompt names the identity it posts under; omitted, it posts as the invoking user.
- **The authored-write-form rule** (see Authored write form) — the rule, not a paraphrase: brevity, no list of checks in a body or comment — a hold item names only the failed or unrun check it holds on, and its commits — bare commit SHAs, the no-wrap constraint on forge fields, the required-contents precedence, and that the trigger comment carries the trigger text and nothing else. **Carry with it that the report's contents are required in full**: brevity governs how each item is written, never whether it is.

**A returned PR whose gate report is missing a derived check is rejected, not accepted and watched.** The report, in the returned result (`implement-issue-core`, *Output*), shows the worker ran what it was given; whether the checks passed is for CI on the pushed head to say, never the worker. Outside `ci-mode: integration-branch`, where its return does not reach this run there is no gate report to read, and that CI is the whole record.

Confirming that a trigger took effect, and reading every PR's CI and review verdicts from adoption on, are `supervise-prs`'s (*Adopt*, *Review trigger*). Every other write's transport follows *Transport precedence*, and its identity `references/posting-identity.md`.

## Shared environment

Workers with private checkouts still contend over shared mutable resources: a backing service instance, a fixed port, a cache or state directory, one set of credentials, an external sandbox account. At startup, enumerate the ones this run's workers will contend for, from repository configuration (`CLAUDE.md`/`AGENTS.md`, the session startup hook, the environment manifest), never from assumption. A rule that names a concrete technology belongs there, not here.

Give every worker its own namespace or instance of each, or serialize access to it; where neither is possible, serialize the affected workers. Every dispatch prompt carries the resolved access details, since a worker that guesses reports failures that are not real, and this rule: **never stop, reset, reconfigure or clean up a concurrently shared resource**. A worker holding serialized exclusive access may perform the lifecycle operations the repository's configuration sanctions.

## Remote checkpoint requirement

Every dispatch prompt requires `implement-issue-core`'s durability duties: push the issue branch early (its step 3 says when), commit and push coherent checkpoints after meaningful completed work — never one merely as a heartbeat — push the final state before returning, create and verify the PR, and return branch, PR and head SHA. **Instructed is not satisfied**: `swarm`, *Checkpoint compliance*, is what enforces them.

# PR promotion and central supervision

**`supervise-prs` supervises every PR this run tracks, created or adopted**, inside this run's own loop or in a watching worker's session. This section holds what this run passes it and what stays here.

**One PR, one supervisor.** Hand each PR's watch to a worker wherever `swarm`, *A worker that watches its PR*, allows it, and hold the rest here:

| the watch goes to | then |
|---|---|
| **a worker** | it runs `supervise-prs`, reports milestones, and is released when the watch ends; an opener that does not keep the watch is released at `PR_OPEN` (`swarm`'s `watching-worker.md`, *Who holds it*). The PR **stays in this run's frontier, settle and merge gate, and out of its `supervise-prs` set**; its per-PR record is the one the last milestone carried, checked against the forge. Send the worker the messages `swarm`'s `watching-worker.md` lists, and stand it down before anything else touches the PR (*Standing down* there), a renumber (`artifact-collisions.md`) and a merge-gate branch update included |
| **this run** | release the implementation worker at `PR_OPEN` (`swarm`, *Releasing a worker*), adopt the PR, arm its subscription and run `supervise-prs` in this loop |

**Only a `repair-pr` pass that `supervise-prs` dispatches repairs a PR** (`references/platform-pr-posture.md`, *The override*). A worker given no watch never supervises its PR and is never resumed to repair it, and a Dynamic Workflow never supervises anything.

**What this run passes `supervise-prs`** — in its own loop, or in a watching worker's prompt, where the wait, dispatch and return inputs are `swarm`'s. *Inputs* there describes each; these are this run's values:

| input | value |
|---|---|
| PR set | every PR this run watches itself, with its canonical issue URL; a watching worker's one |
| working hours | `working-hours`, as this run's preflight resolved it |
| budgets, `ci-mode`, `review-defer-severity`, `branch-update` | per PR, as this run's preflight resolved them, with their source. `branch-update` is `merge` for a PR another person opened, an adopted one included |
| — with `ci-mode` | whether its effect was established; under `integration-branch`, also the branch, the per-PR gate tier (`integration-branch.md`) and each PR's worker gate record: the gate report its worker returned or messaged, with the sender's id, or the gate-note ref step 5 assigned it, as *Worker gate records* there accepts it |
| — with `review-defer-severity` | the issue's parent as follow-up site, or the issue where it has none, and the follow-ups already filed for that PR, from the last printed state block |
| counters | 0 for a PR this run created; otherwise those in `supervise-prs`'s last returned record for it, with its `last repair` (*Budgets* there), from the last printed state block |
| posting-identity map | the run's whole map; merge back the one it returns (`references/posting-identity.md`) |
| review routing and trigger state | as each worker's `create-pr` left it, with the trigger comment's id its report carried; `deferred` where this run deferred review (*Implementation worker contract*); a convention dispatched review sessions perform as performed by the `caller`, with the ids *Review and repair sessions* records |
| repair dispatch | `swarm`, with whether a worker's return value reaches this run on the selected tier, and whether its return channel is present, with this session's id where it is |
| head checks | the chartered-scope check below |
| caller pushes | since the last pass: every restack (*Stack mutation while PRs are open*) and renumber (`artifact-collisions.md`, *Performing the renumber*) this run pushed, every restack `merge-stack` performed with a gate-authorized merge, and every branch update `settle-and-merge` returned, tagged as *Mechanical pushes do not consume review* says; and each branch this run is about to mutate, held locked |
| findings to repair | settle findings (*A settle finding is the third repair shape*) |
| releases | each PR held by the chartered-scope check whose `DECISION` has been ruled, with the ruling |
| wait owner, return on, state emission | `caller`; `every-pass`; `every-pass`, printed only as *Progress / checkpoint output* prints the state block |
| transport record | this run's |

For every active PR track this run keeps, beside `supervise-prs`'s per-PR record:

```text
canonical issue URL
tracker
chartered scope: one or two sentences, from the issue — written into the PR body at creation, cached here
stack parent/children
worker session: <session id, or none on tiers without one> — archived: yes/no
watch: this run / worker <session id>, its last milestone and when
review-session ids: per review session, the review id and its inline comment ids (*Review and repair sessions*)
```

**The chartered scope is what bounds one PR's diff through its review rounds**; no invariant does, and each round's fix can be right for its finding and still enlarge what the reviewer is shown next. It is written at creation, from the issue, never after the fact from the diff: `create-pr` puts it in the PR body as a **`Chartered scope:` line in an HTML comment**, when this run passes `charter` — in the dispatch prompt, or directly on the serialized tier. It is required content under the write-form rule, and adoption recovers it from the raw body. **Where no charter line is recoverable** — a PR this run did not create, or a body rewritten without it — the check is **unavailable** for that PR: record and report it so, and never rebuild a charter from the issue as it now stands.

**The chartered-scope head check, passed to `supervise-prs` stated in full** — `on-repair-head`:

> Compare the repair pass's pushed diff against the PR's `Chartered scope:` line. A fix that introduces a **new module**, a **new build or CI step**, or a **new cross-cutting invariant** is `hold` — a `DECISION`, split or absorb — and not an adoption. Everything else is `adopt`: the test is the kind of thing added, not its size. Where the PR carries no charter line, the check is unavailable for that PR: `adopt`, and report the check as unavailable — never perform it against a reconstructed charter.

**Record as a `DECISION` item**:

- a PR `supervise-prs` returns `held: check` by this check, holding the path it bears on. It stays held — no dispatch and no adoption on that branch — until the `DECISION` is ruled and this run passes a release with the ruling;
- a **design finding** on a worker's return, which reports a seam its charter did not let it cross (`implement-issue-core`, *Implement with remote checkpoints*): split or absorb, holding the path it bears on;
- a decision `review-loop` set aside, in the worker's return or its PR's body. An out-of-scope change it set aside is a follow-up.

# CI/review repair

`supervise-prs` — *CI failure*, *Review feedback*, *Finding repairs* — owns every repair of this run's PRs, on the model it chooses. Two reds need a remedy only this run has authority for, over the PRs' bases. Each **counts as surfaced rather than outstanding** (*Settled wave*): it holds its PR's merge under invariant 12 and never blocks settlement.

**A producer merge in another repository** (`references/ci-attribution.md`, *A producer merge*), once confirmed, is expected-red pending the refresh PR the repository's tooling opens:

1. watch that PR. It belongs to no wave and is outside `supervise-prs`'s PR set, so this run reads it itself, under `references/watch-and-read.md`;
2. read its removed lines before trusting it, since generated is not additive: a removal may be a reordering, or a producer silently dropping what it claimed not to touch. A real removal is `NEEDS_USER` naming the field;
3. once it merges, restack each consumer PR onto the refreshed default branch — a stacked PR's base is its parent instead — as *Stack mutation while PRs are open* does, pass each push to `supervise-prs` as a caller push, and read CI again; the rule says when the check then belongs to the PR.

The settled report names the refresh PR as the owner's merge to make, with any removal item attached.

**A stacked PR's inherited red** (`references/ci-attribution.md`, *A stacked parent's red*): once the parent's fix is pushed, restack the child the same way, and read CI again.

## A settle finding is the third repair shape

**On an `IN_FLIGHT_FIX` action point from `summarize-wave`, or a walkthrough ruling that requires code to change**, neither of which has a failing check or a reviewer's thread behind it, hand it to `supervise-prs` as a finding to repair, verbatim, with the run's map. That is `repair-pr`'s `finding` type, one bounded pass like the others. Where it is a choice of *last repair, then stop*, mark it `last`, with the choice's URL and the id this run observed it by: the write id its walkthrough returned for the ruling, or the reply's comment id (*Budgets* there, which dispatches nothing on a mark without one). Merge the map it returns, then re-test the settled conditions before ranking anything (*The summary can un-settle the run*):

- a pushed repair un-settles the run as any change does; `NO_CODE_CHANGE` changes nothing;
- `needs-user` is surfaced like any other, and **that finding is never handed back again on a later settle**: its `NEEDS_USER` item now carries it, as a `DECISION` for the owner;
- **an owner's ruling to lift the budget or try again on a `needs-user` PR**, CI-, review- or finding-shaped, is new evidence: a code-changing ruling that takes this path within `finding-repair-cycles`. Where that budget is itself spent, the ruling cannot move the PR on this run's authority, *last repair, then stop* aside, which moves it once whatever the budget. The settled report says so, and names the re-invocation that would: this manifest with `finding-repair-cycles` raised for that PR, on a PR not final (`supervise-prs`, *Budgets*).

**A thread reserved for the owner is not a source of an `IN_FLIGHT_FIX` where nothing can dispatch it**: a deferred repair is reported and holds the gate, never re-dispatched under the finding budget (`summarize-wave`, *Action points*), its PR's *last repair, then stop* aside. **A thread carrying a recorded code-changing ruling does belong here**; after a restart this is its only dispatch.

## Mechanical pushes do not consume review

This run tags each restack and renumber it pushes by `references/mechanical-pushes.md`'s test, conditions included, and passes it to `supervise-prs` as a caller push, with any added test files the base no longer collects; what it means for the PR's record is that skill's (*Head moves*).

**Where a PR's `ci-mode` is `deferred` or `integration-branch` with effect, each such push carries `[skip ci]` in its head commit's message** — under `integration-branch`, unless the repository's `pull_request` triggers were recorded as excluding the branch (`supervise-prs`, *Integration-branch CI*, step 1). This run passes the mode, with that record, to every implementation worker in that repository, having first made the repository reads *Deferred CI* names (`supervise-prs`), or established the mode (`integration-branch.md`). Its own restacks and conflict fixes are bound by the workflow-edit ban too (`implement-issue-core`, *Hard constraints*).

## Draft state

`supervise-prs`, *Draft state*, applies `references/draft-state.md` to this run's PRs. An **explicitly held draft** is reported in the checkpoint output as held, awaiting the owner.

# Parent supervision loop

PR, CI and review supervision runs in this loop, or in a watching worker's session for the one PR it was given, **never inside a Dynamic Workflow**, which returns results, accepts no input once started, does not outlive the session and cannot be woken by a later event (`swarm`, *1. Runtime*). A fan-out that ran in one hands its PRs to this loop when it returns.

The main parent thread must remain active while mutating workers run or active PR events can lead to more in-scope work.

Each cycle:

1. **consume** worker completions, a workflow's returned results and watching workers' milestones. From each, whatever its outcome, extract its dependency evidence — unmet blockers, source disagreements, **and the resolutions that confirmed your view** — and **merge every posting-identity entry it returned into the run's map** (`references/posting-identity.md`), before releasing the worker, which cannot be asked again;
2. **run `supervise-prs`, *Pass*, over the PRs this run watches itself**, on the delivered PR events, the repair completions step 1 consumed, this cycle's caller pushes and any findings to repair, with the inputs *PR promotion and central supervision* lists. This run makes no supervision read beside it, bar the one check of a milestone against the forge. Its own reads — the tracker reconciliation, the refresh PR, and those `validate-backlog` and the settle skills make, which stay mandatory where mandated, budget or no — follow `references/watch-and-read.md`: only where this cycle has a reason to, in one consolidated pass, a deliberate descent to a lower transport tier recorded as *Transport precedence* requires;
3. **fold the outcomes** into the per-PR blocks and act on them: `merged` or `closed` is a frontier event (*Frontier advance on merge*); `finished` feeds the settled predicate; `held: check` by the chartered-scope check is a `DECISION` item, and so is a round reported stalled after its re-trigger, at the site `supervise-prs` posted it (`references/review-trigger.md`, *A stalled round*); `needs-user` goes to step 15, whose item is what makes it surfaced (*Settled wave*);
4. merge the map `supervise-prs` returned into the run's map, and update this run's budgets;
5. treat repair workers as this run's workers under `swarm`: their completions arrive at step 1 and go to the next *Pass*;
6. recompute the READY frontier;
7. fill available worker slots, up to the `concurrent-open-prs` headroom (a fresh Dynamic Workflow fan-out only if the user re-opts in for the batch — read `dynamic-workflow.md` before writing it);
8. inspect stack ancestry changes;
9. **inspect every in-flight worktree for uncommitted work and enforce checkpoints** (`swarm`, *Checkpoint compliance*), capturing on the worker's behalf as its *Enforce, do not re-ask* decides for the recorded capabilities — on first observation where no channel reaches the worker — by its *Capturing without racing the worker*; the ref then ends under *Checkpoint compliance* here. **Mandatory wherever worktrees are reachable.** Where the run established they are not, this step is the remote-head reading and the report saying so, never a skipped step recorded as a passed one;
10. read every worker's runtime state, not only its work state: release the finished (`swarm`, *Releasing a worker*) and act on the blocked (`swarm`, *Blocked workers*);
11. **reconcile released-vs-alive against the runtime, never against the run's memory** (`swarm`, *Runtime: take what is there, and say which*). On a runtime with a session list, compare the per-PR records with the sessions whose provenance marks them as this run's: `parent_session_id` on Claude Code Remote, or on a resume the stopped predecessor's (`restart-resume.md`, step 1), never "sessions that look like workers":

    | session | action |
    |---|---|
    | **mine and archived** | done |
    | **mine and still alive** | **archive every session that passes the releasable test**, this cycle; where its worktree is never inspectable, the remote state stands in (`swarm`, *Releasing a worker*, condition 2), so that is no reason to keep it. One that fails takes the state that section gives it: **still working is left and re-checked next cycle**, stopped goes to *Blocked workers*, lost to *Lost workers*, and a mismatch tries the commit-and-push lever where a channel exists. A mismatch with no channel, or that the lever does not close, is `NEEDS_USER` |
    | **not mine** — provenance proves it another run's or the user's | report it and never reclaim it, whether or not its worktree is inspectable |

    **Report each session left alive by its diagnostics, never as a count**: the issue it was chartered for; **its reachability** — whether its head commit is reachable on the remote, as `swarm`, *Releasing a worker*, defines it, and where it is not, how far the remote head has got; and whether it carries staged or uncommitted files. **A branch existing is not progress**: compare the worktree's local head with the remote's, or where the worktree is unreachable, record the remote head and **how long since it last advanced**. Where the tracked remote branch is absent, check whether its PR merged before reading anything as stranded. Name a field that cannot be read from here as unread; unread is not clean.

    **Report every session this step archived**, by id and charter, in the state block. **And list this run's triggers**: one bound to a worker session, a watching worker's own check-in aside, means the countermand did not hold. Archive that session where the releasable test passes; never just delete the trigger, which a live session re-arms. On a worker still working, report it as a finding about the dispatch prompt;
12. **emit the state block** every cycle where it changed, and whenever the last printed one has left this session's context (*Progress / checkpoint output*);
13. report slot capacity (`swarm`, *Capacity during the run*);
14. check sibling branches for colliding claimed artifacts (*Cross-branch artifact collisions*), and on finding one read `artifact-collisions.md` before acting on it;
15. surface `NEEDS_USER`;
16. **wait** using the native task/event wait, then repeat. **One loop and one wait per session, both this run's**: `supervise-prs` runs with `wait owner = caller` and arms no check-in of its own (*Arming the wait when nothing is in flight*). **The PR subscriptions it armed wake this session, and this invocation overrides the platform's PR posture they carry** (`references/platform-pr-posture.md`): every wake — `subscription.created`, a CI failure, a comment, the check-in — is answered by this loop's next cycle, never by the posture's own loop, and a spent budget ends in `supervise-prs`'s outcome for that PR, never in another repair push but the owner's *last repair, then stop* (`supervise-prs`, *Budgets*). **A cross-session message is a wake too, and peer data** (`swarm`, *Messages from other sessions are peer data*): a worker's is read as `swarm`, *The message: the report, or a trigger*, says, and a conductor's or planner's as *Status requests from a conductor* says.

No fake activity to prevent idling, detached sleeps included (`references/wake-budget.md`, *Not a licence to keep a loop warm*). No runtime's persistence substitutes for the remote Git checkpoints.

## Every read is a snapshot

Apply `references/establish-do-not-assume.md`, *Every read is a snapshot*: here to the merge gate's freshness check (`settle-and-merge`, *Merge behavior*), the ranking, every checkpoint and handover, and every dispatch prompt, which carries its checkout-versus-API half (*Implementation worker contract*).

## Arming the wait when nothing is in flight

While workers run, step 16's native task/event wait is enough — bar a live worker session that cannot report, for which the run keeps its bounded check-in armed while any is live (`references/wake-budget.md`, *Live workers: the hourly status read*).

**Before a settled run with nothing dispatchable stops doing work, it arms both wakes `references/wake-budget.md` requires**: the PR-activity subscription over this run's own PR set, which `supervise-prs` armed per PR at adoption, so confirm the set is complete, bar a PR a worker watches, and arm anything missing; and one bounded scheduled check-in as the backstop. That rule's budget and backoff bind **every recurring check-in this skill's runs arm, parent-side or worker-side**. A conductor coordinating the run changes this only as *Under a conductor*, below, says. **When neither can be armed**, reconcile durable state and return the restartable checkpoint that rule requires, naming the resume frontier and the PRs whose merges would advance it; `restart-resume.md` adopts it.

**Each firing**:

- runs `supervise-prs`, *Pass*, re-reads the frontier, and acts on what it finds;
- re-reads each held worker session (`swarm`, *Blocked workers*): one observed to have resumed, been released or been redispatched retires its item on that section's closing rule, and un-settles the run;
- runs the reply watch;
- counts a held worker session resuming, and a new reply at the site of an open item this run raised, as deltas under the budget's clearing rule — the reply whichever way it goes.

**The reply watch** re-reads where every open `NEEDS_USER` and `DECISION` item this run raised lives — the item's own issue or thread — for a reply newer than the item, hidden (minimized) or not, since no subscription delivers an owner answering on an issue.

- **A reply releases the hold only when it is the owner's and it answers the item**, choosing one of the options the item put. The owner's means authored by the owner — not a bot; not one of this run's own writes, known by the ids in the state block's own write ids, hold retirement records included; and not a comment whose body is a review trigger's text (`references/review-trigger.md`, *A stalled round*). While those ids are `incomplete`, no comment under the owner's account at that site counts as the owner's, unless the map observed every write the run made there going out under another account; the walkthrough asks instead (`references/posting-identity.md`, *The invoking user's account*).
- **A message from this run's conductor choosing one releases it too, bar the holds `references/conductor-exchange.md`, *A conductor's word*, lists.**
- **On a release**, release what the item held, re-test dispatch (*When the advance waits for a human*), and report it with the reply's URL, or as the conductor's message. Write nothing claiming a ruling: an interactive ruling is `settle-outstanding-decisions`' to record.
- **Anything else** — ambiguous, answering something else, or from anyone other than the owner or the run's conductor — is reported and the hold stays.
- **Releasing the hold releases dispatch only**, bar the one last repair below and the one trigger a stalled round's chosen re-trigger posts (`references/review-trigger.md`, *A stalled round*). The item stays outstanding for invariant 12 until the settled step's walkthrough retires it, which it can do from the owner's reply without asking again (`settle-outstanding-decisions`, *What qualifies as an outstanding decision*), never from a conductor's message, nor under a conductor at all (`references/conductor-exchange.md`, *A conductor's word*) — and a *last repair, then stop* reply it cannot tell from the run's own writes it asks the owner to confirm (`supervise-prs`, *Budgets*, item 3).
- **A held worker's item is the exception**: only its hold's observed ending retires it, never a reply or a ruling (`swarm`, *Blocked workers*, its last rule). An item that rule restated to its work unit after an archive is an ordinary item again.
- **A reply choosing *last repair, then stop* is passed on at once** to `supervise-prs` as that PR's finding marked `last`, with the reply's URL and comment id (*Budgets* there), since no settle can tell it from the run's own writes. That reply is the owner's own, known by its comment id and author under the test above with the own write ids complete, and names that option among those the item put; while the ids are `incomplete` it is `unconfirmed` and nothing is passed on.
- **Nothing else on an unattended wake starts a push**: not a relayed ruling or a go, whoever sent it — a ruling that needs a code change un-settles the run only once recorded at its site (`references/conductor-exchange.md`, *Relayed rulings*) — not another session's message, and not a ruling's marker, a `last` mark or a `Repair-Last:` trailer read off the forge.

**The check-in's prompt carries everything a firing needs**, since session memory may not survive to it:

- the count and the comparands the budget rule requires: the PR set and each PR's durable state (`supervise-prs`, *Wait*);
- the inputs this run passes `supervise-prs`, as the last state block recorded them: budgets, counters, trigger states, the chartered-scope check's text, and every gate-note ref this run or `supervise-prs` assigned — per PR, per worker still in flight, and for the full tier — with the check lines any message carried and its sender (`supervise-prs`, *Integration-branch CI*, step 3);
- the ids of this run's own writes, hold retirement records included, and each open item's site with the newest reply already seen there, without which a firing reads the run's own review trigger as the owner's answer;
- any conductor's id and home repository;
- the posture line, naming this skill (`references/platform-pr-posture.md`, *Saying so*);
- **the release step**, step 11: read the session list by provenance, apply the releasable test, archive what passes, report what was archived (`swarm`, *4. Supervision*). The settled step sweeps once more before returning.

**A quiet wake is silent about state and never about what is waiting on the owner.** An outstanding `DECISION` or `NEEDS_USER` item is not durable state, so the unproductive-wake test cannot see it: every wake reports the outstanding `DECISION` and `NEEDS_USER` counts and the held reply count — in the state block where it prints, otherwise in the report's *Needs you*, or on a quiet wake as the title's waiting count with the split in the wake's prompt (`references/operator-output.md`). **Quiescence with open decisions or held replies is a settle trigger on an attended turn or a real state change, never on a quiet unattended wake**, where the walkthrough declines for want of anybody to ask and step 8 forbids re-deriving settled state that has not changed.

**The watch stops once every PR in the set is merged or closed and no item this run raised is still open**; until then it runs within the budget, which open items do not extend. **A stop on the budget**:

- names each item this run raised that is still open, and says that a reply to it will not be noticed until the run is invoked again;
- lists from `supervise-prs`'s record every held reply the owner has not posted, with its full text, thread URL and fix SHA, re-checked and marked as `references/review-feedback.md`, *Held replies*, says, and every mixed-thread fix left for the owner: all are dropped with the run;
- ends the subscriptions with the check-in, every PR still open unsubscribed and named with its toggle line (`references/platform-pr-posture.md`, *The watch ends with the run, not after it*);
- updates the checkpoint comment (*The checkpoint comment*), and returns a held worker session as `swarm`, *Blocked workers*, requires when its watch is spent.

**Under a conductor, with nothing in flight, the run rests on its subscriptions alone**, as `references/wake-budget.md`, *A settled run under a conductor*, says and where its one condition holds; the item that condition names is here a `NEEDS_USER` or `DECISION` this run raised at a site no subscription delivers. Where that rule says the rest is not available, a PR's subscription that cannot be armed among its cases, the recurring check-in stays. In this run's terms:

- confirm the subscription set, and replace the check-in with one at the deadline, whose prompt carries all the check-in's prompt carried;
- **every subscription wake's first act is that rule's read** — the posture line, this run's own write ids, each open item's site with the newest reply seen there, and the conductor's id, from the deadline check-in's prompt or the last printed state block still in this turn's context. A wake that can read neither applies the reply watch's test to nothing, releases no hold, dispatches nothing, and reports as that rule says;
- each subscription wake then does a firing's work above, the reply watch over each open item on a subscribed PR included. A merge that re-enters dispatch, a repair, a push or an item raised at an issue's site re-arms the check-in under the budget until the run settles again with nothing in flight;
- the deadline check-in's firing ends the watch as a stop on the budget does, and pushes the stop;
- **the first settle after each dispatch of new work pushes the run's report and handover to the conductor, quiet or not**; a later quiet settle sends nothing unless the run may post no checkpoint comment (`references/conductor-exchange.md`, *Pushes*).

## Status requests from a conductor

A `conductor` session, or a planning session, may message this run at any time. **`references/conductor-exchange.md` states how the run answers a status or handover request, what it pushes unprompted, when it adopts a new conductor id, and how it takes on a new epic or is folded into another; apply it from there.** What is this run's own:

- the conductor's id, the requests answered, the pushes sent and any failed send go in the state block (`schemas/checkpoint-output.md`, its conductor row);
- workers never message the conductor, and everything one turn owes it, a hold and a settled report included, goes in one push (*Pushes* there);
- a hold is released only by the reply watch (*Arming the wait when nothing is in flight*), and a fold's authorship test is that watch's;
- **a new epic** is a new run of this skill over the epic's bounded scope, from the validation preflight; **a fold** ends the watch and disarms every wake as *Stop conditions* requires on any return.

## Frontier advance on merge

A merge someone else performed turns in-scope `BLOCKED` issues into READY work, before the wave settles and after it, with no new user prompt while `new-issue-budget` has headroom. On every merge or close event:

1. reconcile tracker + GitHub remote state, **once over every merge/close event already delivered**;
2. restack affected descendants (*Stack mutation while PRs are open*), **and renumber the next independent colliding migration** where the merge was one of them (read `artifact-collisions.md`, *Performing the renumber*, first);
3. recompute the READY frontier over the **same bounded manifest**, **crediting merges only**. A merge never widens scope;
4. if new nodes became READY, re-run the preflight over the bounded scope **at the mode the escalation rules select**, not shallow by default (*Escalating to deep validation*; where a trigger fires, read `deep-validation.md` first), then fill free worker slots in scheduling order, **up to the `concurrent-open-prs` headroom**. The preflight is mandatory before **any** new implementation worker. Hand the validator the prior validated graph and the change, so it verifies the delta; where it cannot accept prior state, the full re-derivation stands and its cost is a tooling limitation to report, never a reason to skip it;
5. **whether or not anything became READY, a merge or close of one of this run's PRs released a `concurrent-open-prs` slot: if the cap was holding READY work, fill it**, within `new-issue-budget` and with step 4's preflight over the nodes it starts. Otherwise stay settled and keep supervising.

**An unmerged close is never an advance**: completion needs a **merged** implementation PR (*Completion semantics*). Hold that issue and everything downstream, surface it as `NEEDS_USER` naming the closed PR — abandoned, rejected and superseded look identical and call for opposite next moves — and redispatch that path only on an answer, never on the close itself. **That holds the closed PR's own path and nothing else**: its slot is still step 5's to fill, and merges delivered in the same batch still advance theirs.

### When the advance waits for a human

Continuing is the default, but never dispatch *through* an ask already outstanding: starting the work is one way of answering it. Hold a path where an outstanding item bears on the work about to start:

- a `DECISION` action point, or a `MERGE_RISK` raised as `NEEDS_USER`, **whose answer would change what or how the newly-READY node gets built**;
- an unverifiable-prerequisite `NEEDS_USER` the merge did not satisfy — a merge retires only the blockers it actually satisfied;
- an **unproven dependency view** `NEEDS_USER`, which holds the whole advance rather than one path: step 3 recomputes readiness through the read in doubt. Re-establish the visibility proof before dispatching anything, as at the preflight. **Against a boundary classified `dependency transport unavailable` no worker can raise it**: read one that does as a report, not a hold.

**Holding one path never holds the others**, a wave that settled with a `DECISION` outstanding included: dispatch the unaffected newly-READY nodes in the same pass. A `NEW_ISSUE` follow-up, a question about how the merged PRs are handled, or a `NEEDS_USER` on an unrelated branch holds nothing it has no bearing on.

**Read the merge itself as evidence.** A user asked to choose between two approaches who then merged one has answered; hold only on what the merge left genuinely open.

Name the outstanding item, the node it holds and the answer that releases it, in the checkpoint output and as a live `NEEDS_USER`. The held node dispatches on a reply that passes the check-in's test (*Arming the wait when nothing is in flight*), in the same run.

The advance relaxes nothing it dispatches under:

- **invariant 12 still holds.** Observing a merge triggers the advance, whoever performed it, a merge its gate authorized included; the advance itself merges nothing;
- **`new-issue-budget` exhausted** → dispatch nothing, and report the newly-READY nodes in the checkpoint output as the resume frontier, which a resumed invocation adopts. **`concurrent-open-prs` exhausted** → dispatch into whatever headroom there is, which a merge of one of this run's PRs frees and a merge elsewhere does not, then wait for the next release (step 5). Never silently drop newly-unblocked work;
- `concurrent-workers`, attempt and repair caps, per-issue model selection, one issue per worker and isolated checkouts apply unchanged;
- **in-flight workers are never cancelled, restarted or re-scoped** because the frontier moved: dispatch only into free slots;
- a newly-READY node the preflight returns `FAIL` on, or a warning that makes its ordering unsafe, is recorded and not dispatched; continue with the branches the validator confirmed safe.

## How a worker's report actually reaches you

`swarm`, *How a worker's report actually reaches you*, owns the carrier and the routing of a report by whether a PR exists. This is the dependency-specific half.

**Where a worker stopped on a dependency before any PR existed, read `graph-evidence.md`, *A worker that stopped with no PR*, before acting on it.** Where only its session's `needs_action` line reached this run, that line is a pointer: its silence about further blockers proves nothing, and re-reading under this run's credential reproduces its blind spot. A stop that is not on a dependency takes its own outcome: a tooling or implementation `FAILED` follows the retry policy, a product-decision `NEEDS_USER` its own handling.

**So every dispatch prompt has the worker end a dependency-shaped stop, whatever its outcome, with these in `needs_action`**: the blocker's canonical URL, how it resolved, and the worker's transport tier and non-secret credential identity. For a `NEEDS_USER` it adds **which kind** — an unverifiable prerequisite, or an unproven dependency view — **and the exact measure that was out of reach**, since the two demand opposite handling and an empty blocker list does not tell them apart. A repair worker's prompt is `supervise-prs`'s (*Repair dispatch*).

**A worker's report is evidence; a blocker record is a conclusion**:

| | written by | says | restart treats it as |
|---|---|---|---|
| worker report | the worker — returned, messaged, or on its PR where neither reaches this run | what I observed | input awaiting classification — never a blocker |
| blocker record | the parent, after classifying | what was established, and how it was verified | an established blocker |

**Restart adopts blockers only from parent-written records** (`restart-resume.md`, step 2).

**A report never lands in an issue comment.** Three skills read those for dependencies, so one there becomes a permanent blocker on every run: `implement-issue-core` unions the edge into the issue's blocker set, `validate-backlog` scans it in its mandatory preflight, and `normalize-github-dependencies` promotes it into native metadata, which nothing later re-examines.

## Verifying worker reports

Apply `swarm`, *Verifying what workers report*. For a PR, the durable evidence is CI on the pushed head: never block a merge decision on a worker-reported failure unverified. Settle other claims as `references/establish-do-not-assume.md`, *Someone asserted it*, says.

## Checkpoint compliance

`swarm`, *Checkpoint compliance*, owns what the parent observes of every in-flight worker each cycle, when it nudges or captures, how it captures and names the recovery ref, and the ref's generic lifecycle, which ref is this run's included. Here the worker's branch is its issue branch, and its task-owned paths are the issue-owned paths.

**Once a recovery ref exists for an issue's branch, read `recovery-refs.md` (beside this file)** before reconciling, ending or deleting it, before classifying the issue on a restart, and before its PR reaches the merge gate: it holds the four-state rule, which replaces `swarm`'s reachability ender with one keyed on PR state. **Until that rule ends the ref it is outstanding: it keeps its PR out of the gate and its issue out of `DONE`, a merged PR included.**

### Where the parent cannot reach

Whether the parent can **see** a worker's checkout and **send it an instruction** comes apart by tier, and both are established at startup, never assumed (`swarm`, *Remote worker session arguments*):

| tier | see the checkout | send an instruction | what enforces invariant 5 |
|---|---|---|---|
| subagents in parent-created worktrees | yes | yes | the escalation (`swarm`, *Checkpoint compliance*, *Enforce, do not re-ask*) |
| remote worker sessions | normally no | as the recorded capability says | only the worker's own pushes, via its dispatch prompt, plus `NEEDS_USER` |
| Dynamic Workflow fan-out | no | no — workflow agents accept no input mid-run | the script's structure, and only at its stage boundaries |

The checkpoint output says which lever holds, as invariant 5 requires.

## Cross-branch artifact collisions

After each PR reaches durable state, compare it against **every open branch targeting the same base, not only this run's own members**, and flag three kinds of collision:

1. files that two branches both **add** under the same name or sequence number;
2. incompatible edits two branches make to a shared claimed artifact — a generated manifest, lockfile, registry or index that branches amend rather than create, or any other whose identity or ordering is claimed rather than derived — with no added path in common;
3. **a collision with no textual overlap at all**, where one branch renames or redefines something another branch's new code depends on by name. Each PR's CI is green against a base without the other: detect it by merging the branches into a scratch branch and running the suite whole, never by reading diffs.

The branches are siblings, so dependency edges and stack ancestry detect none of these. **State in the run's output which branches were integrated, each with the head SHA it was integrated at**, so a partial set shows as partial and the gate can tell whether the tips have moved since (`settle-and-merge`, *Merge behavior*).

**On finding a collision of any of the three kinds, read `artifact-collisions.md` (beside this file) before acting on it**: which kinds this skill resolves itself, which it surfaces to the owner, and how a renumber is performed. **Read it before dispatch as well, wherever more than one open branch targeting a base may generate a migration** — an issue this wave dispatches that names a table, column, index or migration, or another track's branch that already carries an added migration: such a collision is expected, and that file says what each worker is told and what is recorded.

# Lost worker / workflow recovery

`swarm`, *Lost workers*, applies here as written, with the issue as the task, `lost-worker-redispatches` as its budget, and tracker state among what a resume reads when the whole container or workflow disappears.

Its step 4 ends the recovery ref by **the four-state rule (`recovery-refs.md`)**, all of whose states reach here: a worker can disappear before opening a PR, after its PR was closed unmerged, while it is open, or after it merged. Unconsumed, the ref blocks invariant 12's gate over work that has already landed.

# Stack mutation while PRs are open

When an upstream stack branch changes, descendants may become `STACK_STALE`. Record it, and do not blindly restack every descendant after every upstream push: restack before descendant diffs, CI or review become misleading, and have ancestry correct before merge-ready state.

- **A branch a worker watches is that worker's to restack**: send it the moved base. Push to it only after its stand-down (`swarm`, *A worker that watches its PR*).
- **Never restack a branch whose `supervise-prs` record shows a mutator**, a repair pass in flight: wait for it to return and be released. Then hold the branch locked while restacking, so `supervise-prs` dispatches no repair to it.
- Restack by the PR's `branch-update` (`references/agent-policy.md`, *Branch updates*): rebase the parent, then restack its open children onto it — merging the parent's new head into a child another person opened.
- Pass each restack push, with its new head, to `supervise-prs` as a caller push before its next *Pass*, tagged as *Mechanical pushes do not consume review* says.
- Use `merge-stack` for authorized merge/restack operations.

# Outcomes

| outcome | this run |
| --- | --- |
| `PR_OPEN` | implementation reached durable remote PR state; its supervision follows *PR promotion and central supervision* |
| `BLOCKED` | stops the affected path, never silently enlarging scope. On an unmet dependency it is new information about the graph, not a worker failure: never redispatch the same issue unchanged, and spend no retry or escalation budget on it |
| `BLOCKED_EXTERNAL` | stops the affected path likewise. On an unmet dependency it is a known wait, not a graph error |
| `FAILED` | retries only inside budgets, escalated only on evidence (*Model and skill policy*) |
| `NEEDS_USER` | surfaces full issue/PR URLs, failure/review state, attempts consumed, and recommended action; stops spending tokens on that node while continuing safe independent branches — but on an **unproven dependency view** nothing else is dispatched until the proof is re-established, a boundary classified `dependency transport unavailable` aside, which has none to re-establish |

**A worker returns two independent things: an outcome, and evidence about the graph. Act on the evidence regardless of the outcome, before filling further worker slots** — a source disagreement on a `PR_OPEN` is the same evidence of a partial view as a `BLOCKED`. This adopts findings, never a re-plan; the validated DAG remains the scheduling graph.

**Read `graph-evidence.md` before acting on a result that carries any of these**, and before accepting its PR:

- `BLOCKED` or `BLOCKED_EXTERNAL` on an unmet dependency, or `NEEDS_USER` on an unverifiable prerequisite or an unproven dependency view;
- a source disagreement, of visibility or availability, or a blocker found only in prose;
- native dependency metadata reported unreadable by the worker where this run can read it;
- a coverage finding: a declared dependency satisfied on paper whose capability is absent from the code.

**Confirmations are evidence too.** Record how every dependency a worker checked resolved, as two claims that age differently:

- **the edge exists** — long-lived. Persist it as verified, with the read it came from and when. It is retired only as `graph-evidence.md`, *Retiring a verified edge*, says: read that before dropping an edge a later read no longer returns, and on adopting one recorded as an issue comment;
- **the dependency was available** — an observation with a timestamp, and nothing more, never a standing exemption: every dispatch still re-checks the class-specific measure.

A preflight warning that text names a blocker with no structured edge stays outstanding where no worker confirmed it; it never expires because its issue completed.

**Every dispatch requires a coverage finding back whatever the outcome**, naming the dependency, the capability expected and what was shipped instead, and has `implement-issue-core` pass it to `create-pr`: a PR shipping against one must not close its issue, and a default that closes is what silence produces.

# Settled wave

A run is **settled** when nothing in scope is dispatchable and every open PR is individually finished or surfaced. All four must hold:

- **nothing in scope is dispatchable.** Work is dispatchable when this run could start it this cycle: it is READY; nothing holds it for a human; and every budget and capacity check has headroom for it. That covers resuming an adopted branch and redispatching a returned issue with attempts left, not only starting an unstarted issue. What holds work for a human is a `NEEDS_USER` classification, a `DECISION` or other ask under *When the advance waits for a human* that reaches it, or a validation stop on its path, **each of which has been put to the owner as an item** — a stop the preflight only recorded is raised as `NEEDS_USER` naming the path and the defect when it becomes the last thing holding work. **Apply this as a positive condition, never as a list of the kinds of issue that may remain.** Say in the checkpoint what holds each READY issue that is held. A capacity limit that resets on its own — an API allowance, a model's capacity — is re-tested on the next wake while one is armed; where nothing is open to arm one, raise it as `NEEDS_USER` naming the limit and when it resets. One that will not reset, with no worker in flight — disk exhausted by retained worktrees — is raised as `NEEDS_USER` naming the limit, a hold for a human like the others;
- **no implementation or repair worker is in flight**, one blocked on a permission prompt included (`swarm`, *Blocked workers*). A held worker that is surfaced (below) counts as surfaced instead;
- **every open PR from this run is `finished`** (`supervise-prs`, *Outcomes*, owns the definition) **or surfaced** (below), so none is waiting on CI, a review round or a pass;
- **no worker session this run created is still alive** — verified against the runtime's session list by step 11's reconciliation, never against the run's memory of having archived. A run holding one is not settled, cannot emit a clean settled report, and does not reach invariant 12's gate. **The one exception is the session of a held worker that is surfaced** (below), including a mismatch the lever did not close (`swarm`, *Releasing a worker*): it is never archived on the run's own authority and does not block settlement, and the settled report and every state block name it as alive, with its URL and what it is waiting on. A watching worker at rest on its PR, finished or blocked, (`references/wake-budget.md`, *A worker that watches its PR*) blocks nothing either. Sessions proven to belong to another run or to the user are excluded — reported, never reclaimed, and never counted.

**Surfaced is one set, stated here and cited by the conditions above.** Each member is held for the owner, and any item it raises has already been put to them: a member that raises an item is not surfaced until the item is raised, which is this cycle's step 15. **None holds settlement.** Each holds that PR's merge, and while an item it raised is outstanding every PR's in the wave, bar the items the gate holds to their own PR, a stalled review round's `DECISION` among them (`settle-and-merge`, *The merge gate*); a held worker holds its own work. The set:

- **what `supervise-prs`, *Outcomes*, counts as surfaced within `finished`** — the expected-red and stacked parent's red checks among them are the ones whose remedy is this run's (*CI/review repair*);
- **a PR `held: check` by the chartered-scope check, with its `DECISION` raised as an item**, ruled at the settled step's walkthrough and the release passed after;
- **a PR `needs-user`, with its question raised as a `NEEDS_USER` item** — a spent CI or finding budget, a failure needing judgment, a pass that returned `FAILED` or `NEEDS_USER`. The settle sequence is where the question reaches the owner if it has not already (*Autonomy and interactive prompts*): the walkthrough, or the closing output where nobody is present to ask;
- **a worker held on the owner's authority** (`swarm`, *Blocked workers*, its last rule) **and raised as a `NEEDS_USER` item**, with its session, until that rule retires the item: resumed, it is in flight; released or redispatched, its session is gone or new. **Where an archive left the item standing, restated to the work unit**, that unit stays a member by its ordinary `NEEDS_USER` item, with no session, and its dependents are still named as waiting on it.

**A member whose item is ruled stays surfaced until it moves**, and a member moving — a release, a ruling carried out, a push, a merge, a held worker resuming — is new state and un-settles the run:

| the ruling | what moves |
| --- | --- |
| neither changes code nor merges — close it, leave it to me | nothing: reported with its next owner, and the PR stays as it is, a stalled round's re-trigger aside, which `supervise-prs` posts from the site |
| try again | the PR, through the finding path, or not at all where the finding budget is spent (*A settle finding is the third repair shape*) |
| *last repair, then stop* | the PR, through its one pass whatever the budget (`supervise-prs`, *Budgets*) |

**Where planned work in scope waits on a surfaced member, the settle is partial, and it is still taken**, early: its purpose is to put the decisions holding that member to the owner at the walkthrough, not to end the run. This is the one definition of a partial settle. Work waits on a member when it is not dispatchable only because of it, directly or through its blockers: a dependent of a surfaced PR, whose blocker is unmerged work, or of a held worker's unfinished issue. The ruling moves the PR — a code-changing one through *The summary can un-settle the run*, a charter hold through the release *PR promotion and central supervision* passes, a merge through *Frontier advance on merge* — and the frontier continues to the dependents in the same invocation. **Where nobody is present to rule**, the reply watch (*Arming the wait when nothing is in flight*) releases dispatch only, so the PR moves at the next attended settle, which a run under a conductor never has — bar a choice of *last repair, then stop*, passed on at once — or, where the answer is a recorded code-changing ruling at the item's site, through the `IN_FLIGHT_FIX` `summarize-wave` derives from it on the next settle. **Say that the settle is partial**: the settled report and the summary's action point for that PR (`summarize-wave`, *2. Action points*) both name, for each surfaced member, the planned work waiting on it.

On reaching settled:

1–7. run `settle-and-merge`, *The settle sequence*, over this run's PR set, passing every input its *Inputs* names, as that table describes each. This run's values, where the table leaves them to the caller:

   | input | this run passes |
   | --- | --- |
   | **PR set and scope** | the manifest/scope and this run's PRs, which may be none, where every issue blocked before creating one. `created` where this run's record holds the PR's number from a worker's `create-pr` result, never an adopted one; `body unapproved`, with the body text this run last wrote to it and what its read-back showed, where that result says so, as a dispatched worker's always does |
   | **findings** | the worker and review findings the run produced |
   | **held-reply records**; **last repair, per PR** | as `supervise-prs`'s record holds them, the held and mixed-thread records both, each held reply with its full text |
   | **posting-identity map** | the run's map |
   | **hold retirement records** | the write ids the state block's own write ids tag as retirement records (`swarm`, *Blocked workers*), never an item's own id |
   | **resolved policy** | as this run's preflight resolved it, with `auto-merge` off wherever *Model and skill policy* made the gate unreachable, `branch-update` `merge` for a PR another person opened, and `ci-mode` with whether it has effect in that PR's repository — under `deferred`, whether `supervise-prs` recorded its overlap narrowing as having effect too; under `integration-branch`, the branch, whether its integration PR is open, whether merges into it are stopped by an observed refusal and the item raised, each PR's local gate record, and the per-PR tier's commands with the toolchain CI runs, for the merged-tip check (`integration-branch.md`) |
   | **ranking** | step 5 ranks, with each cross-branch collision this run found, marked independent where `artifact-collisions.md`, *Resolving a collision*, showed it, and the held issue set — anything classified `NEEDS_USER` for a resolved premise |
   | **dependency view, per PR** | this run's own re-read of the PR's issue, whenever `settle-and-merge`, *Merge behavior*, asks for it, through the transport and the boundary proofs the validated preflight established — never that preflight's or a frontier advance's blocker list, nor the worker's report. A blocker the DAG lacks is also evidence about the graph (read `graph-evidence.md`); a prose edge this run classified as stale is no blocker. A failed read is passed as unproven, and so is `dependency transport unavailable`: proceedable for dispatch, not discharged for merge |
   | **freshness checks** | the stale-green re-check and its tool-bump rule apply, with authority to update a branch where the repository's checks run against the branch alone; for the overlap case under `ci-mode: deferred`, wherever the mode has effect; and, under `ci-mode: integration-branch`, for a PR into the branch whose merged-tip check failed. The integration check under *Cross-branch artifact collisions* is passed with its result, the head SHA of every branch it integrated, and the check itself |
   | **outstanding recovery refs, per PR** | those the four-state ender under *Checkpoint compliance* leaves outstanding |

   On a hand-back, *The summary can un-settle the run* and *A settle finding is the third repair shape* govern.

   In the same pass as its step 1, **run step 11's release reconciliation**, so a run never settles holding containers for work already on the remote. Take each merge it reports as a frontier-advancing event (*Frontier advance on merge*), passing the restacks it made to `supervise-prs` as caller pushes, and each refresh owed it returns as that input (`settle-and-merge`, *Merge behavior*).

   Then, **under `ci-mode: integration-branch`, open the integration PR** where `integration-branch.md`, *The integration PR*, says it is due, which un-settles the run; and **post or update the checkpoint comment** (*The checkpoint comment*);
8. stop dispatching work, and stop spending tokens re-deriving the same state, for as long as nothing is dispatchable. A merge is new state, and its reconciliation is not that.

## Owner steps are recorded, filed where the repository opts in

**Where the repository opts in (`manual-steps.issues`, off by default), this run files every owner step it identifies** — from a worker's report, a PR body, `summarize-wave`'s action points, a ruling — **as a `[Manual]` issue under the repository's manual-steps epic, in the form `references/manual-step-issues.md` states**, once the step is known and at the latest in the settled step after the summary. A worker only records the step in its report. **The PR body, the state block, the closing report, a status reply and a wrap-up then link the issue rather than carrying its steps** — a PR body already carrying them is edited only as the *authored write form* body-edit rule allows, its drift otherwise reported with the replacement. Where the repository has not opted in, nothing is filed, and the closing report and any status reply carry each step in that form. No secret is written anywhere.

## The summary can un-settle the run

Branch on what `summarize-wave` returns before ranking:

| action point | effect |
|---|---|
| `IN_FLIGHT_FIX` | the wave is **not settled**. Return that PR to supervision, dispatch the fix as a `finding` repair within the finding budget, or one marked `last` whatever the budget once this run has observed its choice by id (*A settle finding is the third repair shape*), and re-test the settled conditions before ranking |
| `MERGE_RISK` | still settled, but the ranking must carry it. Pass it to `plan-merge-order`, and raise it as a `NEEDS_USER` **item** where it blocks a merge decision outright — never an outcome for the PR, and a deferred repair already is such an item; a body drift never is one, since it holds only its own PR (`summarize-wave`, *2. Action points*) |
| `DECISION` | ruled at the settled step's walkthrough request (`settle-and-merge`, *The settle sequence*, step 4) when someone is present; unruled, pass to `plan-merge-order` and surface as `NEEDS_USER` — it gates a human, not the run; a stalled review round's `DECISION` is surfaced as that `DECISION`, never as a `NEEDS_USER`, since it holds only its own PR (`settle-and-merge`, *The merge gate*) |
| `NEW_ISSUE` | report it; no effect on settlement, nor on ordering **unless the item carries an ordering consequence** — a follow-up that must land before one of this wave's PRs is also a `MERGE_RISK`, and takes that row too |

## Settled is a resting state, not an exit

The run has nothing it can start *right now*; the next move belongs to the owner, or to invariant 12's gate where a repository granted it, and when it is made the run picks the work back up itself. Reaching settled delivers the merge-order ranking and arms the wake (*Arming the wait when nothing is in flight*), or returns an honest restartable checkpoint where neither can be armed; it does not close the invocation.

Supervision then continues for merge/close events and the restack work a merge triggers. A merge that advances the frontier, or a merge or close that frees a slot the cap was holding work behind, re-enters the dispatch loop under *Frontier advance on merge*, within the same run and with no new user prompt, yielding only where this wave left a genuine ask outstanding that bears on the next one, and only for the paths it reaches: recompute readiness, re-run the preflight at the mode the escalation rules select (where a trigger fires, after reading `deep-validation.md`), dispatch into free slots, and settle again when nothing is dispatchable. A wave can do this several times in one invocation.

Re-run `plan-merge-order` when merges change the graph enough that the previous ordering is stale, and again when a resumed dispatch produces new PRs that the delivered ranking does not cover.

# Stop conditions

Stop starting new implementation work when:

- every in-scope issue reached its requested durable state;
- `new-issue-budget` is exhausted — `concurrent-open-prs` alone is not a stop condition, since any of this run's PRs closing or merging releases a slot;
- every remaining path is `BLOCKED`/`NEEDS_USER` **and no merge, and no owner reply the check-in is watching for, is pending that could clear it**;
- the user asks to stop — which also unsubscribes this run's PRs, stands its watching workers down and cancels its check-in (`references/platform-pr-posture.md`, *A user stop still stops*);
- safety approval is required;
- infrastructure/runtime repeatedly fails.

**Being settled is not one of them**: with any of this run's PRs still open the run stays live (*Settled is a resting state, not an exit*).

If only external CI/review remains and the runtime cannot safely stay active, reconcile durable state and return a restartable checkpoint; never pretend monitoring will continue. **Any return ends the watch**: stand every watching worker down, unsubscribe every PR this run still holds, cancel its check-in and disarm every other wake the run armed (`references/platform-pr-posture.md`, *The watch ends with the run, not after it*). The checkpoint names this session and every worker session it leaves alive, which a resuming run adopts, re-arming as it does (`restart-resume.md`, step 1).

# Progress / checkpoint output

**Emit the state block at the end of every supervision cycle where it changed** (loop step 12), the long one-PR supervision tail included — **and once more whenever the last printed block has left this session's context: the first cycle after a compaction, a restart or a clear, which is then never quiet** (`references/operator-output.md`, *Records*). A cycle where it did not change prints none: the last printed block stands, and the wake's prompt carries its count and next firing. Budgets, worker state and PR state survive a compaction only because they were printed. The block and the closing report are the turn's record, printed before the report that rule shapes.

**Their fields are `schemas/checkpoint-output.md`**, read before emitting the first block and again whenever its fields are no longer in context. Every block carries the check-in state with its id and next firing time, what woke this cycle, and the posture line with its override authority among them.

**Every unmerged PR in the block names the first unmet gate condition holding it, by that condition's own name (`settle-and-merge`, *The merge gate*) — or is reported mergeable, or `gate not yet evaluated`**, one line each: `held by: 3 outstanding DECISION items`, `held by: CI red on <check>`, `held by: repository did not opt in`, `held by: explicitly held draft`. **"Awaiting merge", "pending" and "awaiting authorisation" are not reports about a gate.**

- **A condition already known to hold the PR is named, before `summarize-wave` runs as after it**: red CI, a conflict, an unresolved finding, an explicitly held draft, a repository that never opted in.
- **`gate not yet evaluated` is only for a PR whose status turns on the missing summary outputs**, its `DECISION` and `MERGE_RISK` inputs. No PR is `mergeable` before the summary.

**The two merge routes are not the same authorisation.** `merge-stack` invoked on its own needs the user's authorisation; invariant 12's gate needs the repository's opt-in — `auto-merge`, or `ci-mode: integration-branch` for a PR into that branch — and nothing else from the owner. Where that opt-in is already in the file, there is no authorisation outstanding to ask about.

## The checkpoint comment

**At settle, when its watch stops, and before any return, the run posts one checkpoint comment on its epic, or updates the one it posted**, so that a session archived, lost or out of date never takes the run's state with it. The epic is the root issue under mode 1; under the other modes it is the tracker issue the invocation names as the run's record, and otherwise there is none, which the state block says. **The comment carries the run's handover** (`references/conductor-exchange.md`, *The handover*) as of that moment, first line `As of: <UTC>`, its first prompt left out. A turn that only answers a status or handover request is not a return. A fold's update adds which run now holds each open PR and every `[Manual]` issue this run filed (*New work, or a fold* there).

- **One comment, edited in place.** Its write id goes among the state block's own write ids, tagged `checkpoint`, so the reply watch never reads it as the owner's and a resume updates it. Where the id is lost, post a new one and leave the old.
- **On the tracker the epic is on**, whatever forge the PRs are on: a Linear epic takes a Linear comment through that tracker's own write tools. Where no tool can write there, the state block and the settled report say so.
- **An authored write** (*Authored write form*): it names no check's outcome, links every issue and PR, and names each held reply by its thread link and fix SHA, never its text, the SHA re-checked and, where it no longer matches, replaced by the words that rule gives a forge write (`references/review-feedback.md`, *Held replies*). A recovery ref is named as the handover's item 5 names it, never with what verified it.
- **Only where the run may write prose on that issue** (`references/authored-write-form.md`, *Issues the run did not create*); permission is never widened for it. Where it may not, it posts none and the state block and the settled report say so; its record is then the conductor's ledger, which its settle and watch-stop pushes fill with the handover, **one at every settle, quiet or not** (`references/conductor-exchange.md`, *Pushes*).

**Before returning**: reconcile tracker + GitHub remote state, end the watch and disarm every wake (*Stop conditions*), update the checkpoint comment, delete an integration branch that holds nothing (`integration-branch.md`, *The branch*), and emit the closing report, per the same schema, with the run's field feedback or "No field feedback" (`references/field-feedback.md`).
