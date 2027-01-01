---
name: implement-issue
description: Single-issue orchestrator for one tracked issue from its canonical full URL — or for work already committed to a branch that has no PR, from an issue or a brief. Composes implement-issue-core for issue→code→checks→durable PR (review-loop and create-pr, for an existing branch), then supervises the PR through supervise-prs, with bounded repair-pr passes, until it is healthy, merged where its repository opted into auto-merge, blocked, or needs user input. Budgets and review/merge policy come from the repository's .claude/agent-policy.json. Useful standalone and as a one-issue workflow.
---

# Implement Issue

**After a compaction, read this file whole from disk, its version stamp with it, before acting**, then each `references/` file the current step names: only a skill's first part comes back.

Orchestrate exactly one tracked issue end-to-end: implement it to a durable PR, supervise that PR's CI and review through `supervise-prs`, repair within budgets, and merge only through invariant 12's gate (`settle-and-merge`, *The merge gate*) where the repository opted in. Given an **existing branch** instead, *Phase 1, from an existing branch* replaces implementation and every later phase runs as written.

This file is the contract. The reasoning behind each rule — incident history, arguments, and answers to "why not the obvious other reading?" — lives in `NOTES.md` beside it, keyed by these section names. Read a section's note before changing its rules or when applying them to a case the contract does not obviously cover. NOTES.md explains; it never overrides.

**First, `references/run-start.md`**: hand off to an installed skill that extends this one where that rule says to, then open this run's first output with the version line.

## Composed skills — all required

Each counts as available listed bare or under a `<plugin>:` prefix.

| skill | role |
|---|---|
| `implement-issue-core`, `create-pr` | implementation |
| `supervise-prs`, composing `repair-pr` (+ `resolve-pr-comment` for review fixes) | the PR's supervision, and its bounded repair passes: `ci`, `review`, or `finding` |
| `settle-and-merge`, composing `summarize-wave`, then `settle-outstanding-decisions` (while `auto-request-settle` is on) | settle, in that order, then the merge gate |
| `merge-stack` | any merge this run performs — required whenever the resolved `auto-merge` leaves the gate reachable; check at preflight where policy resolves, never discover at the gate |

- A required skill unavailable → return `BLOCKED` naming it. Never improvise a replacement workflow. A repository that never opted into `auto-merge` imposes no `merge-stack` requirement.
- `plan-merge-order` is deliberately never invoked: one PR has no ordering to rank (NOTES).
- Never schedule other backlog issues or broaden scope into another issue.

## Authority

- Invoking this skill authorizes implementation and PR creation for the supplied issue, unless the user says otherwise.
- It authorizes a merge **only** where the PR's own repository opted in via `auto-merge` in `.claude/agent-policy.json`. The key is shared with `backlog-orchestrator` deliberately — scoped to invariant 12's gate, not to the skill evaluating it — so a config predating this skill grants it too (NOTES).
- An invocation argument or caller can narrow `auto-merge`, never widen it, as `references/agent-policy.md`, *Precedence*, rules for every key it lists. Without the opt-in this skill merges nothing; everything else stays the user's separate `merge-stack` authorization.
- On an existing branch, invoking it authorizes pushing that branch, adding new commits to it — `review-loop`'s fixes, at most one a round, and fixes for a failing check, within `implementation-attempts` — and opening its PR: never rewriting its history, bar the base updates *Branch updates* makes once the PR is open (`references/agent-policy.md`).
- The issue's **full URL is canonical identity** everywhere. Short keys are display only, never durable state. With no issue, the brief stands in for it (*Phase 1, from an existing branch*).

## Policy and budgets

`references/agent-policy.md` owns the entire config contract — the file, per-PR resolution, precedence and fail-closed rules. Apply it from there; never restate it (NOTES: drift).

- Preserve exactly any caller-supplied repository, worktree, branch, base, dependency context, tracker, and budgets.
- Read the policy file (`references/agent-policy.md` names it, and *Fail-closed handling* its old-name fallback) **once, at run start, from the head of the repository's default branch** — never from the worktree this run writes, and never again afterwards.
- Keys consumed: `implementation-attempts`, `ci-repair-cycles`, `review-repair-cycles`, `finding-repair-cycles`, `repair-model-escalations`, `auto-merge`, `publish-triggers-review`, `auto-request-settle`, `ci-mode` (and its alias `minimize-ci-runs`), `review-defer-severity`, `branch-update`, `wake-idle-window`, `working-hours`. Ignore `concurrent-workers`, `concurrent-open-prs` and `new-issue-budget` — no single-issue meaning. **`ci-mode: integration-branch` applies here as `per-pr`, reported**: batching into an integration branch is `backlog-orchestrator`'s, and one issue has nothing to batch.
- **A caller's complete resolved policy suppresses the read**: use supplied keys as given, each with the source the caller resolved it from; omitted keys take the built-in defaults — except `auto-merge`, which takes **`false`**: an unmentioned permission was not granted.
- **A partial invocation override suppresses nothing**: read the file and merge the argument over it per key, by `references/agent-policy.md`, *Precedence* — which lists the keys an argument can only switch off. NOT: treating one argument as a resolved policy — that would hand a zero-repair-cycles repository two cycles because its owner narrowed something else (NOTES).
- **Resolved `auto-merge: true` opens the PR ready**: pass core the merge grant (`create-pr`, *Creating and verifying the PR*), unless `merge-stack` is unavailable. Where the repository's `CLAUDE.md` or `AGENTS.md` mandates drafts, classify the rule as that section does and report it at run start, never silently: an open-as-draft rule yields to the policy file; a stays-in-draft-until rule, or one that cannot be told apart, holds the PR as a draft, never published or merged — pass core a held-draft preference for it. Classify from the base's docs.
- Built-in defaults (absent file — the common case): implementation attempts **2** · CI repair **2** · review repair **2** · finding repair **2** · strongest-model repair rounds **1** · `auto-merge` **off** · `publish-triggers-review` **off** · `auto-request-settle` **on** · `ci-mode` **`per-pr`** · `review-defer-severity` **off** · `branch-update` **`rebase`** · `wake-idle-window` **45** minutes · `working-hours` **none**. Monitoring cap: **8 hours** where persistent monitoring is supported — an invocation property, not a policy key.

# Phase 1 — durable implementation

Invoke `implement-issue-core` with the canonical issue URL, every supplied constraint and the implementation-attempt budget resolved above — the input core knows its caller by (*Invoked as a primitive, or not at all*, there) — and `ci-mode: deferred` where it resolved so and the repository reads `supervise-prs/ci-modes.md`, *Deferred CI*, names show it has effect, the merge grant where `auto-merge` resolved `true`, and `review-loop: off` where the invocation gives it. Never hand-roll implementation here.

On `PR_OPEN`, the code is already durable remotely. Record: PR URL; branch/base; remote head SHA; tracker linkage verification; draft state as created; the review trigger's state and posted trigger comment id; implementation attempts used; and **every posting-identity entry core returned, under its `(transport, credential)` key** — never collapsed to one pair (NOTES: Posting identity).

On a terminal outcome (`BLOCKED` / `BLOCKED_EXTERNAL` / `FAILED` / `NEEDS_USER`), surface it — Settle still runs afterwards, since it consumes every terminal outcome. Read the result by these rules:

- **Preserve `BLOCKED` vs `BLOCKED_EXTERNAL`.** Externality changes who resolves the blocker, not whether the edge is real; both get the prose-edge classification below, and `BLOCKED_EXTERNAL` needs no frontier reasoning — only the blocker, its state, and its owner.
- **An outcome is a ranking, not the whole finding.** Core ranks coexisting blockers (in-scope > unverifiable prerequisite > external wait), so read every reported blocker and surface each one that needs the user — an unverifiable prerequisite can arrive under a `BLOCKED`.
- **A block on an unmet dependency is graph information — never retried.** Surface the blockers by canonical full URL. Pass on every source disagreement core reported, even on `PR_OPEN`: it is transport evidence and this is the only place it surfaces.
- **Classify prose-only blockers yourself** — no orchestrator exists here to do it, and an unclassified stale edge blocks the issue forever. Establish whether the relationship still holds, whatever state the referenced work is in (an open PR or out-of-base merge does not settle it):

  | prose-only blocker | action |
  |---|---|
  | still holds | the block stands as core returned it — report and stop |
  | no longer holds, or cannot be settled from the issues | `NEEDS_USER` with both readings and a recommendation — never a bare block |

  Classify **before** acting on any restack or base fix the worker named: restacking onto a dead edge makes the wrong base the next run's justification. Where the blocker's work exists but is unavailable (open PR, out-of-base merge, incomplete non-ancestry prerequisite), pass on what the worker named — that is actionable without touching the graph.
- **`NEEDS_USER` has two kinds; core says which — never infer from the blocker list:**
  - *unverifiable prerequisite* — ask the specific question (under a conductor, raised and pushed as a hold: `references/conductor-exchange.md`, *Pushes*), naming the blocker, the measure, and why it was out of reach. An answer ends the uncertainty; only a **yes** clears the blocker — and only that blocker: others core reported can still block a re-invocation. Frame it as deciding which state you are in, not as unblocking the work.
  - *unproven dependency view* — should not reach a standalone user (this skill supplies no readiness judgement); arriving here means a caller passed a READY through. The answer is to prove the view or drop the claim, never to re-assert readiness.
- **`PR_OPEN` with an unproven dependency view is the normal standalone case where core had no dependency read, or could not prove another repository in play.** Pass the caveat on in one line: the PR claims *no blocker was visible*, not *none exists*. Two strengthening paths, split by what the next run can observe (`settle-and-merge`, *Merge behavior*, owns the discharge): a dependency read existed with unproven visibility → a user-confirmed edge as dependency context is the known-true case that proves it for a repository boundary, and a successful native read of the issue's blocked-by list proves its own repository; no dependency read at all → no edge-level answer helps, and the discharge is the whole-view answer, or a run whose authenticated native read succeeds.
- **Report disagreements by kind, with direction:** a *visibility* disagreement (a source named an edge another lacked) means the transport may be partial — name the edge and the sources, and say the run's dependency view is unproven, never a generic mismatch line. An *availability* disagreement in the obsolete-constraint direction (caller asserted unmet; worker found it available) names the dependency and that the block rests on the caller's assertion — standalone, that caller is usually the user, the only one who can retire it.
- Strongest-model retry of implementation belongs to the surrounding session, never to this skill — no unbounded model-escalation loop. The bounded repair escalation below is a separate per-PR mechanism.

# Phase 1, from an existing branch

Where the invocation names an **existing branch** — work already committed, no PR yet — this replaces Phase 1. An issue URL is optional; with none, the **brief** — the work's source as the user gave it, a Slack permalink or their prose, verbatim — stands in for it wherever a later phase names the issue.

**Preflight, before anything is pushed or opened.** Return `NEEDS_USER` naming what failed — opening nothing and settling nothing — unless all hold:

- it is not the default branch, and has commits its base lacks — the base the invocation names, otherwise the default branch;
- no open PR has it as head. **Adopting an existing PR is not this entry's**: its spent counters are not 0;
- no tracked file has uncommitted changes: they are not the work, and this run neither commits nor discards them;
- it is not behind or diverged from its remote branch. Ahead, or never pushed → push it; never force-push.

Where the invocation names neither an issue URL nor that there is none, ask once — under a conductor, as a hold (`references/conductor-exchange.md`, *Pushes*): the answer is the confirmation `create-pr` requires before an issue-less PR (*Tracker-specific issue linkage*).

**Then invoke `review-loop`** on the pushed branch and its base, fetched fresh, unless the invocation gives `review-loop: off`, or says to add nothing to the branch, or the skill is not installed. Where the user turned the loop off, tell them that covers the review alone: a failing check is still fixed before the PR opens. Where they said to add nothing, that covers check fixes too, until the PR opens. Either way, tell them repairs within budget still push to the branch afterwards. **None of these holds the branch: it still ships, and the report says it was not reviewed, and why** — the loop off or not installed, no subagent to start, a reviewer that failed.

- **Scope is the issue, or with none the brief**: a change it doesn't cover is set aside as a follow-up, not made. One `implement-issue-core`, *Hard constraints*, keeps for the owner's approval, such as a workflow edit, is set aside as a decision. Read a linked brief first; where it can't be read, the scope is what the branch's own commits change, and the report says so.
- **The branch is the owner's, and so is their checkout.** The loop, the checks and `create-pr` work in the run's own worktree, a detached checkout of the pushed head, and every fix is pushed from there to the branch, so the owner's files and local branch are never touched. The loop adds at most one commit a round, and nothing this run does here rewrites a commit or force-pushes. Commit messages and tests follow `implement-issue-core`, *4. Implement with remote checkpoints*. Remove the worktree once the PR is open; a refused push keeps it.
- **Tell the owner what was added before anything merges**: print each commit, the loop's or a check fix, as it is pushed, by SHA with what it fixed, and before `create-pr` the whole list, or that there is none, that their local branch lacks them until they pull, and whether the branch was reviewed or, if not, why. A restarted run that can't tell which commits an earlier session added says so and lists the branch's commits. The next push to any conductor carries the same in part 1 of its report. It stays out of the PR body.
- **Before `create-pr`, and after the checks below, read the remote branch and its open PRs again.** Its head must be the last one this run pushed, or with none pushed the one the preflight left, and no PR may have it as head. Otherwise, or where a push was refused, open no PR: `NEEDS_USER`, naming both heads, what refused the push and the commit it held, settled as a Phase 1 terminal outcome is. A push this session's permission check refused is reported as `references/conductor-exchange.md`, *Reports*, says.

**Then, unless a push was refused, run the gate as `references/final-checks.md` says**, in that worktree, on the last head this run pushed, or with none pushed the one the preflight left. **A check that fails for the code's own reasons is fixed before the PR opens, whoever wrote the code**; a failure the branch causes is in scope whatever the issue or brief says:

- **Each fix is a new commit**, made and pushed as the loop's are. Iterate narrowly, then run the gate once more on the new head. Each such pass spends one of `implementation-attempts`; the work already on the branch spent none. A restarted run that can't tell how many were spent makes none.
- **Leave the code alone** where the fix needs the owner's decision or approval, and everywhere if the invocation says to add nothing to the branch. A check the base fails the same way isn't the branch's: leave it too, as a follow-up in the result.
- **What still fails doesn't stop the PR.** Each such check, bar one the base fails too, is a `DECISION` for the owner: the check, the commit it failed on, the question and the options, and nothing about any other check (`references/authored-write-form.md`). Its site is the line `create-pr` puts in the PR body. It stands until the owner answers it, even if the check passes later. Once the PR is open, CI's red on that check is supervised as any other.
- **An environment failure is that rule's**: an unconfirmed one opens no PR and is `NEEDS_USER`; a confirmed one that stays broken doesn't stop the PR, and goes in the structured result only.

**Then invoke `create-pr`** with the existing branch, the issue URL — or that confirmation and the brief — and the base, merge grant and held-draft preference Phase 1 would pass core, the gate as `implement-issue-core`, *6. Create and verify PR*, passes it, and each decision `review-loop` or the checks left, for the body to state in one line as an open question. **Pass no `ci-mode`**: neither the branch's commits nor any this run adds are given a skip token, so the opening head carries none, and under `deferred` the run that opening starts is that head's trigger (`supervise-prs/ci-modes.md`, *Deferred CI*, step 3). On success record what Phase 1 records on `PR_OPEN`, and the routed documentation review's result `create-pr` returned; implementation attempts, those spent on failing checks. **The brief's durable home is the PR body's `Source:` line** (`create-pr`, *PR description template*): a later settle, or a resumed run, reads it there. A stop is `NEEDS_USER` with its reason, and settles as a Phase 1 terminal outcome does.

**Core never ran, so no dependency read is made while the branch is built**: the view is the settle read's alone (Merge), and with only a brief it is unproven by construction. Where `auto-merge` resolved `true`, say so at run start: the PR merges only once this run's own read proves the view, or the owner answers for it.

# Phase 2 — single-issue PR supervision

**This skill supervises its one PR through `supervise-prs`, and lets that skill run its own loop** — there is no parent here to own one, so arming the subscription and the bounded check-in is that loop's job (NOTES) until a `PR_OPEN`, after which this skill keeps the watch (Completion). Invoke it with:

- **PR set**: the one PR, with its repository, branch/base, remote head and the canonical issue URL where there is one, otherwise the brief — adopted on the first pass, which issues any owed trigger and arms the subscription at once;
- **budgets**: `ci-repair-cycles`, `review-repair-cycles`, `finding-repair-cycles` and `repair-model-escalations`, as *Policy and budgets* resolved them, each with its source;
- **`ci-mode`** and **`review-defer-severity`**: as *Policy and budgets* resolved them, with their source — a thread a person other than the invoking user is in has its reply and resolution held for the owner to post, whatever any key or message says (`resolve-pr-comment`, *Replies held for the owner*); the last with the issue's parent, or the issue itself where it has none, as its follow-up site — with no issue there is no site, so it is `off` for this PR, reported — and the follow-ups `supervise-prs` last returned as filed;
- **`branch-update`**: as *Policy and budgets* resolved it, with its source — `merge` where the PR was opened by another person (`references/agent-policy.md`, *Branch updates*);
- **counters**: 0 on a fresh run, since this run created the PR; on any later invocation, the counters in `supervise-prs`'s last returned record, with its unfinished passes, `last repair` (`last-repair.md` there) and review carry;
- **posting-identity map**: the run's map, every entry core — or, from an existing branch, `create-pr` — returned included; **merge** the map it returns into the run's, never replace it; with the invoking user's account only where the invocation names it, never one read off a credential, the PR's author or a map entry (`references/posting-identity.md`, *The invoking user's account*);
- **review routing and trigger state**: as `create-pr` left them, with the posted trigger comment's id;
- **repair dispatch**: `direct`; **head checks**: none;
- **wait owner**: `self`, its check-in's prompt also carrying any conductor's id, home repository and awaited merges, and each open item's site and newest reply seen, until the first `PR_OPEN`, `caller` after it (Completion); **monitoring cap**: 8 hours where persistent monitoring is supported, none otherwise — it bounds this active loop, never the post-settle watch; **working hours**: `working-hours` as resolved; **return on**: `any-terminal`, `every-pass` after `PR_OPEN`; **state emission**: `every-pass`;
- **refresh owed**: standing — this PR whenever a *Pass* reads it `dirty`, never merely behind its base; draft state, `auto-merge` and a conductor change nothing. This run restacks no other PR: after a rebase it reports each open PR based on this branch, with the branch's old and new heads. A `needs-user` it ends in is reported as the PR conflicted, or as `supervise-prs`, *Finding repairs*, says where its pass found no conflict;
- **findings to repair**: none now — Settle hands one in when it un-settles (below).

**Every later invocation re-passes all of these**, with the counters and map `supervise-prs` last returned.

**This invocation is the user's instruction for this PR, and it overrides the platform's PR posture** (`references/platform-pr-posture.md`). The subscription `supervise-prs` arms turns the platform's Auto fix toggle on and brings a drive-to-green posture with its first wake; this run follows neither. Every wake is answered by `supervise-prs`'s loop — `subscription.created` included, by its first check of the PR — and a spent budget ends in the outcomes below, never in another repair push but the owner's *last repair, then stop* (`supervise-prs`, *Budgets*). The user hears the rule's one-time notice from `supervise-prs` as it subscribes (*Adopt*, step 3; the rule's *Saying so*); this skill does not repeat it, and its structured result records it.

Its outcome decides what happens next:

| `supervise-prs` returns | this skill |
| --- | --- |
| `finished` | settles, then keeps watching (Completion) |
| `needs-user` | settles — every terminal outcome does. Its outcome is **the pass's own result where a pass produced it** — `FAILED` returns as `FAILED`, `NEEDS_USER` as `NEEDS_USER` — and `NEEDS_USER` otherwise |
| `held`, `returned`, `unrepaired`, `merged` or `closed` | settles — that hold is surfaced, not a stall for the monitoring cap |
| `waiting` or `repairing` at the monitoring cap, or `cannot-watch` | returns the durable checkpoint (Completion) |

Keep the PR's policy line beside that skill's record: `Policy: budgets <source>; auto-merge <on|off> (<source>)`.

# Settle

The run settles when its one issue reaches a terminal state: the PR `finished` as `supervise-prs`, *Outcomes*, defines it — what that definition counts as surfaced holds the merge gate and never the settlement or a terminal outcome: `BLOCKED` / `BLOCKED_EXTERNAL` / `FAILED` / `NEEDS_USER`. With one issue in scope nothing waits behind its PR, so no settle here is partial. **Every terminal outcome settles, including one Phase 1 returned before supervision began** (NOTES: the failure outcomes carry the most decision-shaped material; the empty case gets `summarize-wave`'s one line) — bar an existing-branch preflight stop, which precedes the run (*Phase 1, from an existing branch*). Then run `settle-and-merge`, *The settle sequence*, over this one PR, passing it every input its *Inputs* names, as this skill supplies them:

- **PR set and scope**: scope, the canonical issue URL, or the brief; PR set, its one PR — or none, where Phase 1 returned before creating one — marked `created` where this run's core or `create-pr` result created it, never an adopted one, and `body unapproved`, with the body text this run last wrote to it and what its read-back showed, where that result says the body was not approved;
- **findings**: the worker and review findings the run produced, any repair pass's `FAILED` or `NEEDS_USER` result, a last repair's `NO_CODE_CHANGE`, each unfinished pass `supervise-prs` records (*Budgets* there), each finding or check `review-loop` set aside, and each check failure left as Phase 1 from an existing branch says, included, whatever outcome Phase 1 returned, the decisions as `DECISION` items;
- **held-reply records**: the held and mixed-thread records `supervise-prs`'s record holds, each held reply with its full text;
- **last repair, per PR**: each PR's `last repair` as `supervise-prs`'s record holds it (`last-repair.md` there);
- **review carry, per PR**: as that record holds it;
- **posting-identity map**; **own write ids**: the run's and `supervise-prs`'s record's, whether both complete;
- **resolved policy**: `auto-merge`, `publish-triggers-review`, `auto-request-settle`, `ci-mode` and `branch-update` — `merge` where another person opened the PR — resolved for its one PR (Policy and budgets);
- **ranking**: `caller translates` — nothing is ranked, since one PR has no ordering to rank. This skill runs the ruling translation below over the rulings handed back at its step 5 and passes back the translated action points;
- **dependency view**: what this run's own read gives (Merge), never core's completeness report; with no issue URL, unproven, no dependency read made;
- **freshness checks**: none apply — this skill runs no integration check and has no authority of its own to update a branch beyond *Branch updates* (`references/agent-policy.md`), so the stale-green re-check and the tool-bump rule do not apply, and `settle-and-merge` returns no refresh owed: Phase 2's standing one is the only one;
- **outstanding recovery refs**: none — this skill captures nothing, so `swarm`'s generic lifecycle decides;
- **un-settling**: nothing to pass; on a hand-back, Un-settling below governs, with the re-entry rule;
- **watch state**: where the run will return `PR_OPEN`, that the watch stays armed, what wakes it and how to stop it (Completion).

Its steps, in order, as this skill reads them:

1. **reconcile** tracker and remote state, mergeability included — everything after computes from durable truth, not this session's cache — and the PR body against its diff, whether or not `repair-pr` flagged drift: whether the body may be edited is that skill's *Merge behavior* (its step 1);
2. **invoke `summarize-wave`** (the scope, this PR, the findings above, its `last repair`) and **act on its action points before anything below** (its steps 2–3). A one-issue run is a wave of one; nothing in that skill reads differently at this size;
3. **request `settle-outstanding-decisions`**, seeded with the summary and passed the run's posting-identity map, unless `auto-request-settle` resolved off — and **merge every identity entry it returns into the map, all of them** (`references/posting-identity.md`). The option gates only the request; attendance is that skill's own precondition — an unattended settle gets its one-line decline, and the decisions stay at their durable sites, where under a conductor that step reads the owner's answers (its step 4);
4. **translate rulings into gate consequences** (below) when its step 5 hands them back, passing back the translated action points, then evaluate the merge gate where the repository opted in (its step 6; see Merge);
5. **return** — the summary and action points first, then the rulings or the decline (its step 7), then the run's field feedback (`references/field-feedback.md`).

**Re-entry rule: settle consumes terminal outcomes but never re-enters on one of its own.** An outcome the settle phase itself produced — a missing-skill `BLOCKED`, a spent-budget `NEEDS_USER` — **returns directly**, naming the step it stopped at, carrying everything the completed steps produced, and pointing at the durable sites for what the missing step would have covered. Provenance decides, not outcome type: a `BLOCKED` from Phase 1 settles; the same value from a settle step does not, and a settle-phase failure invented later inherits the test (NOTES: the two loops this breaks). Settling again *from step 1* after a repair is the phase's own instruction, not the loop — each pass consumes budget, so it terminates.

**Ruling translation.** The gate sees only outstandingness, so an untranslated ruling reads as clean — the adverse ones included (NOTES). Every ruling lands in exactly one of three outcomes; read the **consequence**, not the topic (a ruling about something else implies one of these here, or implies nothing and drops out with the report):

| the ruling… | consequence |
|---|---|
| requires nothing here to change — ratifies the documented default, the declined finding, the built-on assumption | retire its decision; the **only** outcome step 4 may treat as clean |
| changes this PR's disposition without its content — close it, hold it, leave the merge to the owner, sequence it behind other work | hold the gate exactly as a `MERGE_RISK` would. The run performs **no** disposition — it returns, gate held, the ruling and its next owner in the structured result |
| requires this PR's code to change | `IN_FLIGHT_FIX` — the run un-settles (below) |

- Translation only narrows: a ruling can hold or retire a constraint, **never open the gate** — a "merge it" ruling is recorded for `merge-stack`.
- Unruled — deferred, declined, never asked — is still outstanding; unruled is not clean, and the gate already refuses it.
- A free-text ruling that cannot be confidently placed takes the disposition row (NOTES: the misreadings are not symmetric).

**Un-settling** — a summary `IN_FLIGHT_FIX`, or a code-changing ruling; identical handling from either source, and **never a thread reserved for the owner with nothing able to dispatch it — questions and deferred repairs** (`summarize-wave`, *2. Action points*, which never emits one as an `IN_FLIGHT_FIX`). A thread carrying a recorded code-changing ruling un-settles as it always did: the ruling is the evidence and the finding path takes it:

- **re-invoke `supervise-prs` with every Phase 2 input and the finding as a finding to repair** — verbatim, the action point or the recorded ruling with its site URL, a choice of *last repair, then stop* marked `last`, with the id `settle-and-merge` gave for that ruling (*Budgets* there, which dispatches nothing on a mark without an observed id) — and merge the map it returns. That invocation returns as soon as the finding's pass has returned, whatever `return on` says; that skill dispatches the `finding` pass, counts the `finding-repair-cycles` cycle and re-triggers review where a pushed repair calls for it;
- a **pushed** repair or a **`NO_CODE_CHANGE`** → settle again **from step 1** — the re-run recomputes the summary, so the gate never sees evidence the repair invalidated, and re-asks nothing (a recorded ruling retires its question at discovery, bar one whose pass ended unfinished);
- **`needs-user`** — the finding budget already spent (`NEEDS_USER`), or the pass returned `FAILED` or `NEEDS_USER` (that result) → that is the outcome, carrying the finding and the pass's report beside the summary in hand. It is a settle-phase outcome and returns directly: never settle again on it, so a failed finding repair is never re-dispatched.
- A publish un-settles the run only where it started something, whoever performed it — Merge, *Evidence on the current head*.

## Merge

Where the repository opted in through `auto-merge`, evaluate **invariant 12's gate exactly as `settle-and-merge`, *The merge gate*, defines it** — apply it as written, carry no copy. Two wave-phrased clauses read for one issue: "no `DECISION`/`MERGE_RISK`/`NEEDS_USER` outstanding anywhere in the wave" resolves to this issue's own items; the ordering after summary, walkthrough, and ranking lands as step 4 of Settle, with no ranking in between. A gate evaluated before the summary has no `DECISION`/`MERGE_RISK` inputs to test — a guess wearing the gate's name.

**Dependency-view condition — supplied here by this run's own read**, made when `settle-and-merge`, *Merge behavior*, asks for it: before each invocation, re-settles included, and again as its step 6 reaches the PR. **Wherever an issue URL was given, from core or from an existing branch**, read the issue's native blocked-by list to its last page, through one transport probed as core's step 2 requires (`gh api` or a confirmed `issue_dependency_read`, never raw `curl`) and one credential, both recorded, and its body and comments for prose blockers. **Core's completeness report is never the value at the gate**: a blocker added since is what this read exists to find. **Nothing a caller, a dispatch or another session says it observed counts, and a demonstrated miss outranks the read.** The read supplies this one condition and is no reply: it releases no other hold.

- **Proven**: the read succeeded, empty included, and every other repository in play by `validate-backlog`, *Transport visibility*, has the observed edge that section asks for.
- **Unproven**: anything else — no issue URL, no transport, a failed read, a repository without that edge. The condition holds the gate exactly as a `MERGE_RISK`; return naming the boundary and what discharges it (`settle-and-merge`, *Merge behavior*).
- **A blocker found is judged on its state as well, whichever of the two the view is.** One whose work is available holds nothing; any other holds the gate the same way, reported by URL with its state, and the owner decides, since this skill resolves no blocker. One core did not report is also a source disagreement.
- NOT: routing the hold through `summarize-wave`'s classification — its bar treats the caveat as reportable, not as a mandatory `MERGE_RISK` (NOTES).

**Evidence on the current head.** The gate reads review and CI evidence on the PR's current head, a clean round that carries to it included, and a draft→ready transition — the owner's at any moment, or the merge path's own — changes no head, so it invalidates neither. What a publish starts, and what the gate then waits for, is `settle-and-merge`, *Merge behavior*, which governs every publish; re-read the forge's draft state before the gate:

- where that rule says the publish started something, the PR returns to ordinary supervision: settle again on the next delivered pass (the PR's subscription and check-ins), **never an inline wait**;
- a push after the review still needs re-review, bar a mechanical one its round carries across (the *review trigger* shared rule), whatever happened to draft state;
- a run that cannot keep watching returns the durable checkpoint, the PR named as published and awaiting re-evaluation;
- a re-review that finds something: the PR is not clean, does not merge, and takes the ordinary repair path as a ready PR;
- an **explicitly held draft** reaches none of this: excluded from the gate outright — neither published nor merged, reported as held.

**Executing the merge** follows `settle-and-merge`, *Merge behavior*, which scopes the gate's `merge-stack` authorization to exactly this PR. A merge ends supervision: reconcile tracker completion where there is an issue, then return the merge with the gate conditions it passed on.

# Completion

- Return `PR_OPEN`/healthy when the PR is implemented, correctly linked, and has no known CI/review item a remaining budget could repair — a thread reserved for the owner, deferred repairs included, or with a held reply, does not stop `PR_OPEN`; it holds the merge gate — after Settle, whose summary and walkthrough are the gate's own inputs.
- Return `MERGED` where the gate's merge completed.
- **Settling is not the end of the watch.** With persistent monitoring, the watch ends only on: the PR merged or closed, nothing armed for what follows a merge; `BLOCKED`, `BLOCKED_EXTERNAL`, `FAILED` or `NEEDS_USER`; a user stop; the monitoring cap, before `PR_OPEN`; or, after it, the 7-day deadline, or the wake budget where that rule's rest is not available (`references/wake-budget.md`, *A watch kept past a settled result*, *A resting run*), the stop reported with the PR still open. Then unsubscribe the PR and cancel the check-in (`references/platform-pr-posture.md`, *The watch ends with the run, not after it*); a user stop does so and returns the durable checkpoint (*A user stop still stops*, there). `supervise-prs` handing back to Settle ends nothing, and no conductor ever takes the watch over (`references/conductor-exchange.md`, *The watch after settling*).
- **`PR_OPEN` returns with the watch still armed**: a `finished` PR awaiting a human review or approval is `waiting` for the watch (`supervise-prs`, *Outcomes*). Keep the subscription, and replace `supervise-prs`'s check-in with **one** check-in on the cadence that rule sets — the only check-in from here on, and this skill the only supervisor. Each firing and each subscription wake runs one `supervise-prs` *Pass* with every Phase 2 input, `wait owner` `caller` and `return on` `every-pass`, its prompt carrying them, the count, the no-change preflight result, the 7-day deadline, this run's own write ids, each open item's site and newest reply seen, any conductor's id, home repository and awaited merges, and the posture line naming this skill. **A PR the settle's own reads show `dirty` gets that *Pass* at once, before the run rests.** **A human review or comment after settle is repaired by that Pass**, a pass in flight being the next event; when the PR is `finished` again, settle again from step 1, and the same check-in continues. Never re-invoke Phase 2 with `wait owner` `self`, and never arm a second check-in. A firing prints as `references/operator-output.md`, *Quiet turns*, says, where it meets that rule's definition.
- **Once the wake budget stops that check-in, or, where the invocation names a conductor session id, as soon as the run settles with nothing in flight, it keeps the subscription and only a deadline check-in** (`references/wake-budget.md`, *A resting run*, which says when, what the stop's report says, and where the rest is not available): one check-in at the 7-day deadline replaces the one armed, and each subscription wake runs that *Pass*. **Before that *Pass*, each wake's first act is that rule's read and liveness guard**: the posture line, this run's own write ids, each open item's site with the newest reply seen there, and any conductor's id and awaited merges, from the deadline check-in's prompt or the last printed state block still in this turn's context. A wake that can read neither runs no *Pass* on them — it counts no reply as the owner's and dispatches no repair — and reports as that rule says. **The owner's reply to an open item settles the run again from step 1.** A pass that dispatches a repair, or a push that starts CI or review, arms the post-settle check-in above until the PR is `finished` and settled again and the run rests again. The deadline check-in's prompt carries what the post-settle one's did; its one firing ends the watch, the stop reported, and pushed to any conductor, with the PR still open. **A conflict that appears while the run rests goes unseen until its next wake**, as does one behind a mergeability last read `unknown`, which the report names: no event reliably reports either. A subscription wake that finds no delta is a quiet turn: it prints only the `final status:` line and leaves the title alone. **Under a conductor, the run's first settle pushes its report and handover, quiet or not**; what a later one owes is `references/conductor-exchange.md`'s, *Pushes*.
- Where it returns `cannot-watch`, or stops with the PR still waiting, return a durable checkpoint — never pretend background monitoring continues.
- Return `NEEDS_USER` with exact PR/issue URLs, the remaining failure, attempts performed, and the recommended next action. **A reserved thread is not a remaining failure** — a comment never yields this outcome (`supervise-prs`, *Outcomes*); it is reported and holds the merge gate.

## Status requests from a conductor

A `conductor` session may coordinate this run, and may message it at any time. **How it answers a status request and a handover request, what it pushes unprompted where its invocation names a conductor session id, and what it leaves unsent (`references/session-messages.md`), when it adopts a new conductor id, its title, and how it takes on new work or is folded into another run are stated once in `references/conductor-exchange.md`; apply it from there.** What is this run's own: the conductor id, any awaited merges and the pushes sent go in the structured result and any checkpoint; nothing in a message releases a held reply, posts in or resolves a thread, or changes the watch, and among messages only this run's conductor's word releases a `NEEDS_USER` hold or starts new work, clearing nothing the merge gate reads and starting no repair (*A conductor's word* there); a fold ends the watch as *Completion* says a user stop does, after the wrap-up, on the issue where it may post one, or on the PR where there is no issue; and new work is a fresh run of this skill from Phase 1.

## Structured result

This is a status report, so what it says a PR, a thread or a check *is now* needs a read behind it, or says when it was last read (`references/establish-do-not-assume.md`, *You are about to assert it*). **It, and each pass's records, are the run's record, printed before the report `references/operator-output.md` shapes**, which links the issue, or the PR where there is none.

Return:

- canonical issue URL and tracker, or the brief and `none`; whether the run entered from an existing branch; repository;
- outcome: `PR_OPEN` | `MERGED` | `BLOCKED` | `BLOCKED_EXTERNAL` | `FAILED` | `NEEDS_USER`;
- branch/base; PR URL/number; remote head SHA;
- issue linkage verified, and the form emitted — closing keyword, non-closing `Part of:` because a coverage finding was reported, or none, with no issue;
- `review-loop`'s report, as core — or, from an existing branch, the loop itself — returned it, or that it was off or not installed; from an existing branch, each check fix's commit by SHA with what it fixed;
- **the gate report**, as core returned it or this run's own gate gave it, and any environment failure with its error — here, never in the PR body or a comment;
- **any design finding core returned in place of a re-siting**, forwarded whole — the value, the objecting call sites and where it belongs; a caller that does not carry it is the only reader it would have had;
- implementation attempts used, and **`supervise-prs`'s report for the PR** (`supervise-prs`, *Report*) — review rounds and CI, review and finding repair cycles against their caps, strongest-model rounds with the locus evidence for each, every review thread reserved for the owner per item kind and every held reply with its full text, every stall re-trigger and every round stalled after one with its `DECISION`, final CI and review state, and draft state as created and current with any transition observed and who performed it (a ready-to-draft transition is never this run's);
- **the supervision's provenance**: that the platform's PR posture was overridden, on the authority of this invocation as the user's instruction; what woke the run — subscription events by kind, the check-in, or both; the current check-in's id and next firing time, or that none is armed and why; **on `PR_OPEN`, that the watch is still armed, what wakes it — a human review or comment, a merge or close — and that telling the run to stop ends it**; and the toggle line for the PR — turned on by this run's subscription at a time and unsubscribed at a time, or still subscribed and why — never a claim that unsubscribing turned it off, and, where that effect is unknown, the instruction to switch it off by hand;
- the resolved policy actually applied — budgets, `auto-merge`, `ci-mode`, `review-defer-severity`, `branch-update` — each with its source (caller, repo config, built-in default), and every follow-up `supervise-prs` filed for a deferred finding, plus any policy file present but unhonourable (an unreadable file is authority the owner meant to grant and did not);
- the merge, where one happened: the gate conditions it passed on, whether the PR was published from draft on the way, and the tracker reconciliation;
- any edit to the published PR's body — what changed and why — or the drift left unedited, with its suggested replacement;
- the `summarize-wave` summary and action points, and the `settle-outstanding-decisions` report — rulings recorded, its one-line decline, or that `auto-request-settle` was off;
- the run's **full posting-identity map** — every entry observed by core, each repair pass, the walkthrough, and a gate-authorized `merge-stack` invocation, under its `(transport, credential)` key; carry all entries, `unestablished` where no authored write was read back (NOTES: why nothing may be collapsed);
- whether the blocker set's completeness was backed or left unproven, and on what boundary;
- the routed documentation review's result, exactly as core — or, from an existing branch, `create-pr` — reported it — round, status, and any findings with their evidence. It reaches `summarize-wave` through this line and nowhere else, and **no routed review** is a different state from **a routed review that found nothing**;
- dependencies checked and any source disagreements, exactly as core reported them — including on `PR_OPEN` (NOTES) — and the pre-settle read's transport, credential and result, each time one was made, returned here, to the caller, and written in no PR body, comment or commit (`references/authored-write-form.md`: no write reports verification); from an existing branch with no read made, none checked;
- blocker/failure details, including the dependency class each block was judged under;
- where a conductor coordinates the run: its session id and home repository, any id adopted and the message it came from, any awaited merges, the requests answered and the pushes sent (*Status requests from a conductor*);
- recommended user action when needed.
