# swarm — capturing a worker's work, and the recovery ref

Part of `swarm`'s contract, read before capturing a worker's uncommitted work, and wherever a
recovery ref exists or a rule asks about one. It needs a checkout the parent can reach, so a
capture never happens on tier 2.

## Capturing without racing the worker

**Live worker**: build the commit **ref-neutrally** and push it to a **recovery ref**, with the
tested script beside this skill:

```bash
scripts/checkpoint-capture.sh <worktree> <issue-branch> <worker-head-sha> <issue-owned-paths-file> [remote [recorded-capture]]
```

- **It moves nothing the worker holds.** Never stop, reset or clean up anything it shares, never
  `git add` in its index, and never push to its branch, which has one writer while it lives. Do
  not make the worker fetch and reconcile instead.
- **It writes one of two names**: `refs/checkpoints/<encoded-branch>`, or the branch
  `checkpoints/<encoded-branch>` where the remote refused that ref or the branch already has one.
  It replaces a `checkpoints/` branch only at the commit passed as `[recorded-capture]`, so
  **record each commit it prints**, which is the capture's id, and pass the branch's last one
  back.
- **`<issue-owned-paths-file>`** lists, one per line, the paths the task's own work touched: never
  secrets (`.env`, credentials, keys), generated output, build artifacts or unrelated files, and an untracked file only when
  the task created it. Leave out a path whose ownership is unclear, and report it.
- **There is no substitute.** Where the script is unavailable, or exits non-zero with anything but
  3, nothing was secured: raise `NEEDS_USER`. Status 3 found nothing to capture and pushed
  nothing: re-check what looked uncommitted, and never count the work secured on it.
- Run `scripts/test-checkpoint-capture.sh` after any edit to the script.

**Wedged worker**: stop it first, on the evidence any redispatch needs and at the cost of that
task's lost-worker budget, then commit normally onto its branch.

A snapshot that caught a file mid-write is a WIP checkpoint, never the branch's final state.

## The recovery ref's lifecycle

**A recovery ref ends once its content is on the remote**: its commits are reachable (`SKILL.md`,
*Releasing a worker*), or the worker's own pushed head carries the same content for every captured
path. Until then it is reported, never deleted. That is the ender for this skill invoked directly
and for `npm-upgrade-orchestrator`. A caller that keys its ender on PR state replaces the
reachability half, and the rest here still applies: `backlog-orchestrator`'s is its four-state
rule (`recovery-refs.md`). Either way a ref is dropped only once a durable carrier the run will
actually read holds its contents.

**Every rule that enumerates, reconciles, ends, deletes or reports a branch's recovery refs reads
both names, each known its own way:**

| ref | this run's when |
|---|---|
| under `refs/checkpoints/` | by its name: the namespace is this mechanism's own |
| a `checkpoints/` branch | only while its remote head is a commit this run recorded writing there, in run state, the caller's state record or a handover — never by its name, shape or content (`references/posting-identity.md`) |
| a `checkpoints/<encoded-branch>` branch for one of this run's branches, at a commit no record matches | **not this run's**: never reconcile, end, replace or delete it. Raise `NEEDS_USER` naming the branch and its head, for the owner to say whether it is a capture. Until they answer it counts as outstanding; an answer that it is this run's is the record, at that head |

Delete a `checkpoints/` branch only at its recorded commit, leased on it:

```bash
git push --force-with-lease=refs/heads/checkpoints/<encoded-branch>:<recorded-commit> <remote> :refs/heads/checkpoints/<encoded-branch>
```

**A deletion the remote refuses** leaves the ref ended, not outstanding, only where it is this
run's as above and its ender's verification passed on the head it was checked against. Report it
for the owner to delete, by name and commit; what verified it goes in the session's report, never
a forge write. Run state does not carry that, so every later enumeration, a restart's included,
re-runs the verification and retries the delete first.

**A released worker's ref is outstanding, and the parent reconciles it at release**, whatever the
outcome: into the worker's branch, or pushed *as* that branch where none exists. Nobody else will:
lost-worker recovery and the blocked-worker archive never run for a worker that returned.
