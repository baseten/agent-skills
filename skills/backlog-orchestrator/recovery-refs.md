# backlog-orchestrator — ending a recovery ref

Part of `backlog-orchestrator`'s contract, read once a recovery ref exists for one of this run's issue branches: before reconciling, ending or deleting it, before a restart classifies its issue, and before its PR reaches the merge gate. `SKILL.md` points here from *Checkpoint compliance*, which *Durable remote state and restart*, *Lost worker / workflow recovery* and *Settled wave* cite. Its rules assume `SKILL.md` has been read. The reasoning is in `NOTES.md`, under *Checkpoint compliance*.

## The four-state rule

**A recovery ref is dropped only once a durable carrier the run will actually read holds its contents.** This rule replaces the reachability ender of `swarm`, *The recovery ref's lifecycle*; the rest of that lifecycle — redundancy, release-time reconciliation, which ref is this run's and how one is deleted — applies as written, so a `checkpoints/` branch is known by the commit this run recorded, never by its name.

| PR state | ender |
|---|---|
| **open** | Reconcile the capture into the branch, then **verify its commit is an ancestor of the branch head, and delete the ref.** The new head voids the PR's CI and review evidence, so the PR re-enters ordinary supervision and is re-evaluated on a later pass. Until the reconciliation lands, the ref is outstanding and the gate excludes the PR. |
| **none yet** — a worker returned `BLOCKED` or `FAILED` before creating one | The worker is as released as any other (`swarm`, *Releasing a worker*). Reconcile as `swarm`'s release-time reconciliation says, then verify and delete as above. The branch is a carrier the run reads, so a redispatch picks the work up. |
| **closed without merging** | As for no PR: reconcile, verify, delete, the issue not complete — and **report it**, since a person usually decided against that work. The closure is never authority to discard the capture. |
| **already merged** | `NEEDS_USER`, naming the issue, the merged PR and the ref. **That issue is not complete**, whatever the merged PR implies, and is not reconciled to complete while the ref is outstanding. **Branch reconciliation is no fix**: nothing reads a merged PR's branch again. Never open a follow-up PR automatically: the capture is a WIP snapshot of unknown completeness, and no review saw it. **Delete nothing** until the owner decides; the ref is the only copy. |

**A delete the remote refuses** is handled as that lifecycle says: **only a ref that is this run's there, and that its check passes for, stays ended**, the check re-run and the delete retried at each later enumeration, and the ref reported for the owner to delete. **Where that re-run finds the PR merged since and its branch gone, it reads the merged PR's head, which the forge keeps** (on GitHub, `refs/pull/<n>/head`), in the branch head's place, for the ancestor check and for `swarm`'s same-content redundancy alike. A ref either ends there ended before the merge, so it holds nothing back, and the issue completes on its other evidence.

**Every other ref that still exists is outstanding**: one neither check ends takes the *already merged* row, and a `checkpoints/` branch no record matches is never ended here.
