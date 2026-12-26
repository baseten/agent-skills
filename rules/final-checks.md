# Final checks

This is the rule other skills mean when they cite *final checks*: which checks run before a PR opens, on which toolchain, how often, and what a broken environment does to their results. **The gate**, below, is that set of checks.

**It is not a skill and nobody invokes it.** It is a shared rule, held once at
`rules/final-checks.md` and copied into each skill that applies it by
`scripts/refresh_shared_rules.sh`. A skill reads its own
`references/final-checks.md`, which works after `bootstrap.sh` has
installed only that skill's directory, and travels with the skill if it is
moved into a plugin. Edit the source, never a copy; check_shared_rules.py fails if a generated copy diverges.

The skill applying it says at which of its steps the gate runs, and what to do about a check that fails for the code's own reasons.

## Which checks gate

**The gate is not the list in `AGENTS.md` or `CLAUDE.md`.** Those describe it and
drift from it: a repository's workflow carried an OpenAPI drift check that
appeared in neither, and two PRs reached CI red on a step no worker had been
told to run.

**Two different questions, two different sources, and only the second is about
merging:**

- **What runs** comes from `.github/workflows/*.yml` — the jobs and steps that
  execute on a pull request.
- **What gates** comes from the branch's protection or ruleset — the required
  status checks. A workflow file cannot answer this: a repository may require a
  subset of its jobs, or require a check produced by an integration that has no
  workflow at all, and neither is visible in the YAML.

Read the protection or ruleset for the base branch and take its required checks;
where that is unreadable, fall back to the workflow's check steps and **say that
the gate set is unproven** rather than presenting it as established. A check
failing on the default branch across untouched files may gate nothing — one such
was classified a merge risk and would have held a clean merge — and a name that
sounds required is not one until a source says so (`references/establish-do-not-assume.md`, of which the gate is the configuration case).

**Where a caller supplied the gate, use it and do not re-derive.** A parent that
resolved it once per repository has already paid for the read, and two
derivations that disagree is a defect nobody will notice.

## From a required check to a command

**A required check is a status context, not a command.** Protection and rulesets
name contexts — `ci / typecheck`, `coverage/project` — and nothing in them says
how to produce one locally. Map each required context to the local command that
produces it, using the workflow file as the map: the job or step whose run
reports that context is what to run — **all of it**: every step of that job that
runs repository code or checks, not only its test command, and every job it
`needs`.

- **An aggregating or verdict job's own steps** — guard scripts, partition
  checks, a change-set resolver's tests — are part of its context: a gate of a
  required `test` job's shards passed while CI failed `test` on a guard script
  the aggregate ran.
- **A step that only publishes or uploads with CI's credentials** is recorded as
  such.
- **A step or needed job that cannot run** makes that part `not locally
  runnable`, the context carrying it beside the other parts' results, never
  wholly unrunnable for it.
- **A required context with no local equivalent** — an external integration's
  check, anything that needs the PR to exist — is never silently dropped: carry
  it with the outcome `not locally runnable`, which is a different claim from
  `passed` and from `failed`, and forward it as that.

## CI's own filters

**Apply CI's own filters to the set, per change.** A required context, or a part of one (a job it `needs`, a step), that CI would not run for this change is recorded `filtered off`, naming the workflow or job and the filter, and not run. That is either:

- **a workflow none of whose `pull_request` and `pull_request_target` triggers the change's files trigger** by their `paths` or `paths-ignore`, read as `references/ci-and-review-verdicts.md`, *Path filters*, reads them. **The change's files are the PR's whole diff, its head against the merge base with the PR's base (`git diff <base>...<head>`), never one push's diff.** Another trigger's filters are not CI's for a PR; a workflow with neither trigger is never `filtered off`, since no PR filter excluded it, and a part it produces runs;
- **a job the repository's change-set tooling** (a change-detection job gating it through `if`, the script CI selects jobs with) **would skip for those files**.

**It fails closed as that section does**: a workflow file, filter or change-set result unreadable or unreproducible locally — tooling CI runs against a base other than the PR's included — a workflow file the change touches, or filters differing between base and head each mean the part runs. `branches` filters are not applied: they exclude the base the gate stands in for under `integration-branch`, and a stacked PR's base, which it leaves for one whose checks it owes. So a docs-only change runs only what the filters still select — the format check, say. Filtering a caller-supplied gate is not re-deriving it.

**`filtered off` is never `passed`.** Under `per-pr` the merge gate reads CI, which applies the same filter, and a required context whose whole workflow is filtered off never reports there, the hold *Path filters* names. So report it with its workflow and filter in the returned result, with the gate report, never in a forge write, rather than waiting for the PR to find it. Under `integration-branch`, *CI is green* there reads the record.

## The toolchain CI runs

**Run the locally runnable part of the set not filtered off under the toolchain CI runs** — the repository's engines field or
version files, and every runtime the workflow pins beyond them: a browser (a
`CHROME_BIN`, a setup action, the runner image's preinstalled one, read with the
test harness's own executable resolution), a database or service image. Install
CI's version where the session can; where it cannot, the run is on the wrong
toolchain, an environment failure, and the whole gate re-runs in a session that
has it (*After an environment failure*). Only where no session the run can use matches
it is the check `not locally runnable`, naming both — `browser mismatch (CI:
Chrome 155, session: Chromium 1194)` — and never passed. A container whose
runtime differs is an environment failure, not a code one, and the gate run on it
says nothing about the code.

## One run, on the final head

**Run the gate once, on the final head**: before a PR opens, the one pushed and reported; on an open PR or an integration branch, the head the skill applying this rule names. A fix after it makes a new head, which gets one more run.

**Record each check's outcome with the head SHA and the toolchain it ran at** — a check passed before a later commit passed at that earlier head, not the pushed one.

## After an environment failure

**The stop below is only for a run about to open its own PR.** On an open PR, or at an `integration-branch` full-tier checkpoint, a failure nobody has confirmed as the environment's counts as a code failure (`references/ci-attribution.md`, *The environment hypothesis*); at that mode's preflight, `backlog-orchestrator`'s `integration-branch.md`, *The gate, in two tiers*, decides.

**A mass failure across files with nothing in common is an environment hypothesis before it is a code one** — `references/ci-attribution.md`, *The environment hypothesis*, states the test, and it applies to a local run exactly as to a CI check: the tell is in the error rather than the assertion, so check the infrastructure precondition before reading a single test, and the signature raises the hypothesis without settling it, so confirm it independently — the service's own health, or whether the default branch fails the same way — where you can. **Where you cannot confirm it either way, stop and say so** — report the suspected environment failure with the error, its breadth, and what you could not check, and never re-run it in hope. Thrashing against a healthy codebase and returning a bare `FAILED` on one are the two outcomes this exists to prevent, and both look like a verdict.

**A confirmed one is cleared by a re-run, once per head**, once the environment is healthy or the checks have moved. What it covers depends on the cause:

- **an outage** — a service the gate needs went down: the checks that failed **and every check that passed but uses that service**, since a suite can skip what it cannot reach and still pass. A check uses the service where its job or command declares or starts it — a workflow `services:` entry, a container or compose step, a setup script bringing it up — or where the repository's configuration ties its suite to it: a test setup, config file or environment variable naming the service's host, port or URL. **Cannot tell, it re-runs**;
- **a container too slow to finish**: the checks it failed; a check that finished, finished;
- **a toolchain or runtime differing from CI's**: the whole gate, where the toolchain matches, since the mismatch voids every result that session produced, passes included.

**Failing again the same way, or with the environment still broken and nowhere else to run it, report it as the environment failure, with the error.** A check due that re-run that never got it is recorded `not run`, even one that had passed. **If the outage came back during the re-run, report that the same way, whether or not anything failed, and record every check that passed in that re-run `not run`**: there is no second re-run. A re-run that fails for another reason is a new failure, judged as one, and a toolchain no session can match is `not locally runnable` instead (*The toolchain CI runs*). **It doesn't stop a run about to open its own PR**: the PR opens, and the report goes in the run's result, never in the PR body or a comment. CI's own run decides the check, or, for a PR into an `integration-branch` run's branch, its local gate. On an open PR, or at a full-tier checkpoint, the skill applying this rule says what follows.
