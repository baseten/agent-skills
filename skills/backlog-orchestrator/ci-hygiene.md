# backlog-orchestrator — the CI-hygiene preflight

Part of `backlog-orchestrator`'s contract, read at a run's first preflight for each repository whose `ci-mode` resolved `deferred` or `integration-branch` (`supervise-prs`, *Deferred CI*, *Integration-branch CI*), before the first parallel wave. `SKILL.md` points here from *Mandatory validation preflight*. Its rules assume `SKILL.md` has been read. The reasoning is in `NOTES.md`, under *Mandatory validation preflight*.

## What must be there

Read the workflow files on the base:

- PR-only `concurrency` with `cancel-in-progress`;
- `timeout-minutes` on every job that runs steps. A job calling a reusable workflow (`uses:`) cannot take one, and is satisfied by the called workflow's jobs carrying theirs;
- heavy jobs kept off PRs that touch none of their inputs, by `paths` filters or by a change-detection job whose outputs gate them through job-level `if` — either satisfies it. Never propose it for a job whose check branch protection requires by name: a filter would leave that check blocking every PR it skips (the *CI and review verdicts* shared rule, *Path filters*).

**Any missing → hold dispatch into that repository**, with a `NEEDS_USER` proposing a one-PR fix to the owner — what is missing, in which workflow, and the change — and the options to dispatch once the fix lands or without it. Only a choice `SKILL.md`, *Arming the wait when nothing is in flight*, accepts releases the hold. The run never makes the fix itself (`implement-issue-core`, *Hard constraints*, on workflow edits).

## What CI costs

Report this from the workflow files and, where readable, recent run history. It is never a hold by itself:

- jobs per run, and estimated billed minutes per run: each job's minutes rounded up, summed;
- each scheduled workflow, with its cadence and estimated monthly cost;
- each `pull_request` trigger not limited to the branches the mode needs. Under `integration-branch`, a filter excluding the run's branch drops the token from every PR into it, so propose one;
- the minutes billed by runs `cancel-in-progress` cancelled;
- `workflow_dispatch` runs, by actor and branch, with their minutes: a dispatch satisfies no required check on a PR, so each was spent for nothing a merge needed;
- each workflow that deploys on a push to the default branch.
