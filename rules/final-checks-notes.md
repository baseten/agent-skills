# Notes — final-checks

Reasoning for `rules/final-checks.md`. Deliberately *not* bundled into
each skill: a copy of this per consumer would be design history with no reader,
and the audience for it is a person editing the rule, who has this checkout.

Moved here with the rule itself when it was split out (#383), from `implement-issue-core`, *Final local verification*, and `create-pr`, *Before creating the PR*. "This contract", "this section" and "the worker" in the moved entries are core's, as they stood when the entry was written.

**Why this is a shared rule (#383):** core held the full text and `create-pr` a short version of it, for callers that pass no gate record. A branch from `ship-branch` got the short one, with no word on the toolchain or a broken environment, and the short one kept drifting: the review of PR #368 found it had lost a fail-closed case core states, change-set tooling that compares against another base. It is a rule and not a skill (the owner's ruling, 2026-12-24) because core's other steps have one caller. `backlog-orchestrator`, which derives the gate for its workers, and `supervise-prs`, which runs it, carry it too: both pointed into core for text that has moved.

**What stayed with the skills (#383):** core keeps `review-loop`, the commit and push before the checks, and what a failure costs. A failing check's cost is left out of this rule because the callers differ: core, and `implement-issue` on a branch it takes over (#395), fix within an attempt budget, and `create-pr` holds none and may be on a branch the owner is still working on.

## Which checks gate

**Why the documentation's list is never the gate:** it is prose about a configuration, written once, by someone, and never revalidated against it.

**Why the gate has two sources and not one (round 1, Sept 2026):** the first
version of this derived the gate from `.github/workflows/*.yml`, which answers
*what runs* and cannot answer *what gates*. A repository may require a subset of
its jobs, or require a check from an integration with no workflow at all, and
neither is visible in the YAML — the required set lives in the branch's
protection or ruleset. Reading the wrong source produces a gate that is confidently
wrong in both directions: steps the worker runs for nothing, and a required check
nobody ran.

The fallback says *unproven* rather than presenting the workflow's steps as the
gate, because a gate set asserted without its source is the thing this section
exists to stop.

## From a required check to a command

**Why a required check is mapped rather than run (round 2):** the fix above made
the derived set correct and left it unrunnable. Protection and rulesets name
status contexts, not commands, and one of them is an external integration with no
workflow file — the very case that made the second source necessary. So the
workflow file comes back as the *map* from context to local command, and a
context with no local equivalent carries the outcome `not locally runnable`. That
is a third value on purpose: collapsed into `passed` it is a lie, and dropped from
the set it re-creates the gap.

## CI's own filters

**Why the gate runs once, filtered as CI filters it (owner's feedback on an integration-branch run, Oct 2026):** workers ran the repository's full API suite while iterating, on every repair, and again after each environment flake; a docs-only fix went through a full API run that CI's path filters would never have started. The gate exists to predict the CI run, so running what that run would skip predicts nothing — why iteration is narrow is `implement-issue-core`'s note. So the derived gate runs once on the final head, and a confirmed environment failure re-runs what it failed and, after an outage, what used the service that failed (below). Applying the filters reuses the *Path filters* reading rather than restating it, so the local gate and the forge read one filter the same way, failing closed in the same places: an unreadable filter, a changed workflow file or filters that differ between base and head mean the check runs. `branches` filters are left out because under an integration branch every workflow excludes the very base the gate stands in for. `filtered off` is its own outcome rather than `passed` for the reason `not locally runnable` is: collapsed into `passed` it lies, and dropped it re-creates the gap. Under `per-pr` a required context whose whole workflow is filtered off is reported rather than merely recorded, because the forge will hold the PR on it (*Path filters*), and the worker is the first to know (pre-push contradiction pass).

**Why a derived gate filters as CI does, and carries the per-pr hold (PR #198,
round-2 contradiction pass):** a directly-invoked `create-pr` derives the gate
`implement-issue-core` would have, so it applies the same filter test, failing
closed where the workflow files cannot be read. Filtering off a required context whose
whole workflow CI skips leaves the forge holding the PR on a status that never
comes; core reports that hold beside its gate report, and a direct invocation
said nothing — the round found the duty stated only in core. So `create-pr`
returns it the same way, never in the body.

**Why `branches` filters stay out has two reasons in the text (#395):** the rule gave only the integration branch's, while *Path filters* counts `branches`, so under `per-pr` a reader could take the exclusion for an oversight. A stacked PR's base is the other: it changes when the parent merges, and the checks the filter kept off are then owed.

**Why the filter reading travels with the rule (#345):** `create-pr` once pointed
only at `implement-issue-core` for it and ran every check "where that reading is
not at hand". A reader holding that skill alone could take this to mean the other
skill's text was missing, and run a check CI would skip. The reading is a shared
rule, so every skill that carries this one carries it too, and failing closed is for
what it was meant for: a workflow file, filter or change-set result that can't be
read or reproduced. The rule names the workflow file as #345's text did, though
*Path filters* already covers it. `branches` filters stay out for `create-pr` as
well: *Path filters* counts them, and applied here they would skip every check on a
stacked child (review round 1). A stacked PR can also reproduce locally the result of
change-set tooling that compares against another base, and still get the wrong
answer, which is why that case is named.

**Why a workflow with no PR trigger is never `filtered off` (final pre-merge audit of #198):** the filter clause read "a workflow none of whose `pull_request` and `pull_request_target` triggers fire", and a `merge_group`-only or `push`-only workflow satisfies it vacuously. A required context from one — a guard script the per-PR tier ran before this change — would then be recorded `filtered off` and excluded from the record's green, opening the integration-branch gate over a required check nobody ran. *Path filters* only filters a workflow off on a `branches`, `paths` or `paths-ignore` match, so the clause now says the same: no PR trigger, no PR filter, and the part runs. Pinned by implement-issue-core#23.

## The toolchain CI runs

**Why the gate names its toolchain (Oct 2026, a web-app run):** the container ran Node 22 where the repository required 24, and a local gate there reports on a runtime CI never uses. Under an integration branch the local gate is the PR's only gate, so a result from the wrong toolchain would gate a merge on nothing. Treating the mismatch as an environment failure routes it where a dead service already goes.

**Why the toolchain is CI's, browser included, and a check is the whole job (an integration-branch PR, Oct 2026):** both full-tier checkpoints passed locally and the integration PR's CI failed twice. First, CI launched the runner's preinstalled Chrome 155 via `CHROME_BIN` while every gate session used Playwright's bundled Chromium 1194; Chrome's `Math.exp` differs from Node's in the last bit, values interpolated into shader source changed a content hash, and the app fell back to a live render — reproduced locally only after installing Chrome stable and pointing the suites' executable variable at it. The old text named only version files, so a session with *a* browser counted as passing. Second, with that fixed, only the aggregating `test` job failed: it also runs the repository's guard scripts, and `path-rules` rejected a package script one PR had added. The gate had run the shards and nothing of the aggregate's own steps. Each failure cost an ~85-billed-minute run; the point of the gate is to predict that run.

**Why the sentence on a differing runtime stands on its own (#383, the fresh read):** the move had merged it into the sentence on a session that can't install CI's version, so a run on the wrong runtime in a session that could have installed it was no longer called worthless there. Core's old text states it separately, with no condition, so its two sentences are back as they were. A first rewording as one sentence narrowed it again, from toolchain to runtime, which the re-check found.

## One run, on the final head

**Why the final head is defined for each kind of run (#383, the fresh read):** in core the words were literal. Here `supervise-prs` also reads them for an open PR, and `backlog-orchestrator` for an integration-branch checkpoint, and each names its own head, so the bare words read as not covering those runs, or as overriding when they happen.

**Why each outcome names the head it ran at (Oct 2026):** under an integration branch a worker's passes stand as the PR's gate record without being re-run (`supervise-prs/ci-modes.md`, *Integration-branch CI*, step 3), and a record attaches to a head. A worker that ran the suite, then committed a fix, has passes for a tree that no longer exists; without the SHA the report would read as covering the pushed head.

## After an environment failure

**Why the environment rule is in the contract and not only in a dispatch prompt (round 2, Sept 2026):** it was first written as dispatch-prompt content, which reaches a worker only on the orchestrated path — `implement-issue` invokes this skill in its own session, with no dispatch prompt, so every other route got nothing, at the one step that actually runs the suite. The two sibling craft rules were already here; this one was the odd one out. And the confirmation it pointed at is CI-shaped — unrelated branches and the default branch failing the same job — which a pre-PR worker in an isolated worktree cannot run, so the rule named a move the reader could not make. Hence the worker's own move where confirmation is unavailable: stop and report the suspicion with its evidence, because thrashing and a bare `FAILED` both read as verdicts on the code.

**Why the stop is only for a run about to open its own PR (#383, review-loop rounds 1 to 3):** the text was core's, whose worker has no PR yet. `supervise-prs` carries the rule now, and its own step says an unconfirmed failure is the PR's red, as the *CI attribution* rule does, so unscoped the two would have answered one failure two ways. Round 2 found the same at a full-tier checkpoint, which also comes before a PR opens: `integration-branch.md` re-runs only a confirmed environment failure and bisects any other. Round 3 found the section's last clause, that an unconfirmed failure is reported and not re-run in hope, sitting outside the stop it belongs to and so outside its scope; it is now part of that sentence. The `integration-branch` preflight fits neither case: a failure that may be the environment's holds dispatch, on the owner's ruling of 2026-12-26 (`skills/backlog-orchestrator/NOTES.md`, *Integration-branch mode*).

**Why the re-run after an environment failure is narrowed only for an outage, and bounded (pre-merge audit on PR #198):** "re-run only the checks it failed" assumes the failure says nothing about the checks that passed. That holds for a dead service on CI's toolchain only for checks that never used the service (below), and fails for a toolchain or runtime mismatch, which the paragraph after it already says makes the session's gate say nothing about the code: a typecheck and one browser shard passing under the wrong Chromium, the failed shard re-run elsewhere, would record green over two results CI never produced — that integration PR again. So a mismatch re-runs the whole gate where the toolchain matches. The re-run is once per head, as `supervise-prs` bounds its own, because a service the suite itself kills would otherwise loop. The same audit fixed three readings of the filter test: the change is the PR's whole three-dot diff, never one push's, since a docs-only repair push read as the change filters off the suite the PR's earlier commits need; only the `pull_request`/`pull_request_target` trigger's filters are CI's for a PR, since a `push` trigger's `paths` say nothing about what a PR runs; tooling CI runs against another base cannot be reproduced for this PR and so runs; and the per-pr report goes in the returned result, never a forge write (`references/authored-write-form.md`). The round-2 re-audit moved that report inside the gate report's Output line: as a separate line it fell outside the one subtraction `backlog-orchestrator` makes when a remote worker posts its result on its PR, so it would have been posted. It also read "`pull_request` or `pull_request_target`" as either trigger excluding the change, when CI runs the check if any PR trigger selects it.

**Why an outage's re-run takes the passes that used the dead service too (owner's ruling on PR #198's round-2 audit):** the round-2 audit found that re-running only the failed checks keeps a pass the outage may have produced — an integration suite written with `skipIf(!redisReachable)` reports `passed` with Redis down, having run nothing, and the record goes green over it. The owner chose to re-run every passed check that uses the service that failed, over pinning the risk or narrowing only where the checks share no service. "Uses" is defined by what a reader can see — the job or command declares or starts the service, or the repository's configuration names it for the suite — because a definition a reader cannot apply is a narrowing a reader will apply loosely; and it fails closed, so a check whose use cannot be told re-runs. A format or typecheck step that starts nothing and names no service keeps its pass, which is the cost the narrowing was asked to save. A container too slow to finish is not an outage: a check that finished there finished, so only the failed ones re-run. A toolchain mismatch still re-runs the whole gate.

**Why a confirmed environment failure that stays broken doesn't stop the PR (#395, the owner's ruling of 2026-12-25):** the rule said to report it and not whether the PR opens. The cause is known not to be the code, and CI has its own environment, so holding finished work for this container's gains nothing. An unconfirmed one still stops, since it may be the code. It is reported in the run's result only, because no forge write reports a check's outcome and there is nothing here for the owner to answer. "Still broken and nowhere else to run it" is there because the re-run waits for a healthy environment, and one that never comes back would leave the run waiting for good. "The same way" is there because the clause now lets a PR open: a service that comes back and shows a failing assertion has found a code failure (review-loop round 1). A pass that was due the re-run and never got it is recorded `not run`, because a suite the outage made skip still reads `passed`, and a worker's record is taken without being run again (round 2). The same goes for a pass from the re-run itself where the service went down again: the suite may have skipped its tests a second time, and the record would keep it with only the failed check run afterwards (PR #408, review round 1). It takes every pass in that re-run, with no exception for one that finished before the service dropped, because the first run makes none either and every check in the re-run uses the service or might. It is reported even where nothing failed, or the caller would see `not run` with no cause. It covers only a run about to open its own PR: `supervise-prs` and a full-tier checkpoint each say what a second failure does there, and both raise it to the owner, since no CI follows a gate that stands in for it.
