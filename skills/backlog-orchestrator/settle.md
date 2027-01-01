# backlog-orchestrator — the settle steps

Part of `backlog-orchestrator`'s contract, read at every settle, a partial one included, and before this run records, files or reports an owner step. `SKILL.md` points here wherever a settle or an owner step comes up; its *Settled wave* holds the settled predicate and step 8, which follows these. A section named here without a file is `SKILL.md`'s, unless it is below. The reasoning is in `NOTES.md`, under *Settled wave* and *Owner steps are recorded, filed where the repository opts in*.

## Steps 1 to 7

On reaching settled:

1–7. run `settle-and-merge`, *The settle sequence*, over this run's PR set, passing every input its *Inputs* names, as that table describes each. This run's values, where the table leaves them to the caller:

   | input | this run passes |
   | --- | --- |
   | **PR set and scope** | the manifest/scope and this run's PRs, which may be none, where every issue blocked before creating one. `created` where this run's record holds the PR's number from a worker's `create-pr` result, never an adopted one; `body unapproved`, with the body text this run last wrote to it and what its read-back showed, where that result says so, as a dispatched worker's always does |
   | **findings** | the worker and review findings the run produced, any repair pass's `FAILED` or `NEEDS_USER` result, a last repair's `NO_CODE_CHANGE`, and each unfinished pass `supervise-prs` records (*Budgets* there) |
   | **held-reply records**; **last repair, per PR**; **review carry, per PR** | as `supervise-prs`'s record holds them, the held and mixed-thread records both, each held reply with its full text |
   | **posting-identity map** | the run's map |
   | **hold retirement records** | the write ids the state block's own write ids tag as retirement records (`swarm`, *Blocked workers*), never an item's own id |
   | **own write ids** | the state block's own and every PR's supervision record's, incomplete at a site where either is |
   | **resolved policy** | as this run's preflight resolved it, with `auto-merge` off wherever *Model and skill policy* made the gate unreachable, `branch-update` `merge` for a PR another person opened, and `ci-mode` with whether it has effect in that PR's repository — under `deferred`, whether `supervise-prs` recorded its overlap narrowing as having effect too; under `integration-branch`, the branch, whether its integration PR is open, whether merges into it are stopped by an observed refusal and the item raised, each PR's local gate record, and the per-PR tier's commands with the toolchain CI runs, for the merged-tip check (`integration-branch.md`) |
   | **ranking** | step 5 ranks, with each cross-branch collision this run found, marked independent where `artifact-collisions.md`, *Resolving a collision*, showed it, and the held issue set — anything classified `NEEDS_USER` for a resolved premise |
   | **dependency view, per PR** | this run's own re-read of the PR's issue, whenever `settle-and-merge`, *Merge behavior*, asks for it, through the transport and the boundary proofs the validated preflight established — never that preflight's or a frontier advance's blocker list, nor the worker's report. A blocker the DAG lacks is also evidence about the graph (read `graph-evidence.md`); a prose edge this run classified as stale is no blocker. A failed read is passed as unproven, and so is `dependency transport unavailable`: proceedable for dispatch, not discharged for merge |
   | **freshness checks** | the stale-green re-check and its tool-bump rule apply, with authority to update a branch where the repository's checks run against the branch alone; for the overlap case under `ci-mode: deferred`, wherever the mode has effect; and, under `ci-mode: integration-branch`, for a PR into the branch whose merged-tip check failed. The integration check under *Cross-branch artifact collisions* is passed with its result, the head SHA of every branch it integrated, and the check itself |
   | **outstanding recovery refs, per PR** | those the four-state ender under *Checkpoint compliance* leaves outstanding |

   On a hand-back, *The summary can un-settle the run* and *A settle finding is the third repair shape* govern.

   In the same pass as its step 1, **run the supervision loop's step 11, its release reconciliation**, so a run never settles holding containers for work already on the remote. Take each merge it reports as a frontier-advancing event (*Frontier advance on merge*), passing the restacks it made to `supervise-prs` as caller pushes, and each refresh owed it returns as that input (`settle-and-merge`, *Merge behavior*).

   Then, **under `ci-mode: integration-branch`, open the integration PR** where `integration-branch.md`, *The integration PR*, says it is due, which un-settles the run; and **post or update the checkpoint comment** (*The checkpoint comment*);

## Owner steps are recorded, filed where the repository opts in

**Where the repository opts in (`manual-steps.issues`, off by default), this run files every owner step it identifies** — from a worker's report, a PR body, `summarize-wave`'s action points, a ruling — **as a `[Manual]` issue under the repository's manual-steps epic, in the form `references/manual-step-issues.md` states**, once the step is known and at the latest in the settled step after the summary. A worker only records the step in its report. **The PR body, the state block, the closing report, a status reply and a wrap-up then link the issue rather than carrying its steps** — a PR body already carrying them is edited only as the *authored write form* body-edit rule allows, its drift otherwise reported with the replacement. Where the repository has not opted in, nothing is filed, and the closing report and any status reply carry each step in that form. No secret is written anywhere.

## The summary can un-settle the run

Branch on what `summarize-wave` returns before ranking:

| action point | effect |
|---|---|
| `IN_FLIGHT_FIX` | the wave is **not settled**. Return that PR to supervision, dispatch the fix as a `finding` repair within the finding budget, or one marked `last` whatever the budget once this run has observed its choice by id (*A settle finding is the third repair shape*), and re-test the settled conditions before ranking |
| `MERGE_RISK` | still settled, but the ranking must carry it. Pass it to `plan-merge-order`, and raise it as a `NEEDS_USER` **item** where it blocks a merge decision outright — never an outcome for the PR, and a deferred repair already is such an item; a body drift never is one, since it holds only its own PR (`summarize-wave`, *2. Action points*) |
| `DECISION` | ruled at the settled step (`settle-and-merge`, *The settle sequence*, step 4); unruled, pass to `plan-merge-order` and surface as `NEEDS_USER` — it gates a human, not the run; a stalled review round's or a closing-keyword `DECISION` is surfaced as that `DECISION`, never as a `NEEDS_USER`, since it holds only its own PR (`settle-and-merge`, *The merge gate*) |
| `NEW_ISSUE` | report it; no effect on settlement, nor on ordering **unless the item carries an ordering consequence** — a follow-up that must land before one of this wave's PRs is also a `MERGE_RISK`, and takes that row too |
