# merge-stack — design notes

Companion to `SKILL.md`. That file is the contract; this one holds the reasoning, keyed by section. Read a section's note before changing its rules or when applying them to a case the contract doesn't obviously cover. Nothing here overrides the contract.

## Why base/head is authoritative and `Depends on:` is not

The base/head relationship is what Git and GitHub actually merge against; the body line is prose a human (or an earlier run) wrote and may be stale, wrong, or unedited after a retarget. Merging follows branches. The line earns its keep as a discovery aid — it locates candidate PRs cheaply and cross-checks the derived edge — but an edge that exists only in the body and not in the branch topology is a documentation bug to report, never a merge order to follow.

## Parent-before-child

Merging a child while its parent is open merges the child into the parent's **feature branch**, not into the intended integration branch — the child's work "lands" somewhere that may itself be rewritten, squashed, or closed, and the integration branch never receives it as reviewed. Requiring the parent merged and the child restacked first means every merge lands where the reviewer believed it would.

## Why the ancestry check precedes every rebase

`rebase --onto <new-base> <old-parent-head> <child>` replays exactly the commits after `<old-parent-head>`. If the parent branch was force-rewritten after the child forked, the recorded old head is no longer in the child's history: the range then includes obsolete parent commits reachable only from the child, and the rebase replays them as if they were the child's own work — force-pushing another PR's abandoned commits into the child's diff. The `merge-base --is-ancestor` check is the cheap proof that the recorded boundary is real. When it fails, a merge-base with the rewritten parent is **not** the boundary either: the last commit the rewritten parent's history and C's history share can be only their integration-branch ancestor, and rebasing from there replays the same abandoned parent commits the check exists to keep out of C. The true boundary is the tip of the parent lineage C actually forked from — the line between parent-owned and C-owned commits — which only independent evidence can establish (the parent head recorded when C was created, the parent PR's own timeline, commit-by-commit ownership), confirmed by the ancestor test before any rewrite. Hence stop-and-report rather than guess.

## Why the `--onto old-parent-head` form and not a plain retarget

After a squash merge, the integration branch contains a new squash commit rather than P's original commit IDs. A plain retarget (rebase onto the new base without excluding the old parent range) would therefore treat P's original commits as unmerged and make them reappear in C's diff. `rebase --onto new-base old-parent-head child` selects only the commits after the old parent head and replays exactly those onto the merged base — the child's diff stays the child's work.

## Why restacking recurses through every descendant

Rewriting C changes C's head SHA, so any D based on C now has an obsolete ancestor chain: restacking only the direct child leaves grandchildren containing commits that no longer exist on any parent branch. The old-head → new-head propagation must run through every descendant path or the leak the direct-child rebase prevented simply reappears one level down.

## Why status is refreshed after every rewrite

A rebase can invalidate approvals or rerun CI, so the status a PR had before its restack says nothing about whether it may merge now. Merging the next node on stale pre-rebase status is how a red or unapproved PR lands; the refresh after every rewrite is what makes entire-stack mode safe to run unattended.

## Why the merge message is written explicitly

**A default for every repository, with or without `minimize-ci-runs` (#179):** a squash merge's default message concatenates the PR's commit messages, and under the key those carry `[skip ci]` — so the merge commit would skip CI on the base, the one run nothing defers. Writing the message explicitly, without any skip token, keeps base CI unconditional; it costs nothing where no PR commit carried one.

## Why a closing keyword holds a merge (2026-12-22)

The incident, and what GitHub documents, are in `rules/authored-write-form-notes.md`, *Closing keywords*. The read sits here because every merge the skills make goes through this one, the gate's and a direct request's alike, and because a body can change after a settle read it. Only messages the merge would land are read: a squash message is written here, so the branch's own messages never reach the base. A squash made by hand is different, and the shared rule's closing-report sentence covers it. Where the method lands them, the choice is the owner's: a pushed commit isn't rewritten to fix its message, and picking a squash unasked would be inventing a method.

The re-read after the merge is there because that incident took a while to trace. The closed PR's own timeline names what closed it, and the first search covered only commit messages.

## Failure and recovery

Remote branches and GitHub PR state are the durable record; a resumed session's memory of "what step I was on" is not. Rediscovering actual bases and head SHAs first — and stopping when state is ambiguous — is what prevents replaying a rebase against a branch that was already rewritten, which would rewrite it a second time and corrupt the very diffs the first pass preserved.

## Output

**Why the identity read-back is per write kind through each pair:** a merge, a base retarget, and a body edit are distinct write kinds a platform may author differently, and one stack operation routinely performs several through the same (transport, credential) pair. Reading back only a pair's first write would return the merge author while silently losing the retarget or body-edit author — and later operations would then consume the wrong kind's evidence. The full rule lives in `rules/posting-identity.md`.

**Why each rebased branch is reported with its heads and its conflicts (#351):** a child's clean review carries across the restack only on the run's own record of that push. This skill makes the push and its caller reads the review, so a report naming only the branch left the caller to infer the rest from the forge, and the stacked child the carry was written for would have failed closed.

## Why brevity reaches only the body edit

`references/authored-write-form.md` applies to every authored write, and this skill makes three kinds. Two of them — a merge and a base retarget — author no body at all, so brevity has nothing to govern there. That is true of brevity alone: a merge message is text this skill writes, and the rule's skip-token and closing-keyword parts bind it. This section and *Output* once said the whole rule stopped at the body edit, which contradicted the merge step (the first item of #337).

The body edit is the case that matters, and it narrows brevity rather than applying it. A descendant PR is frequently a person's, and the retarget touches their body. Shortening it would be editing their prose. So the restriction is stated at the edit itself (*Update `Depends on:` after parent merge*) and not only in the Output section that names the rule: a worker reading the general rule and then the edit step has to meet the narrow version last, or it reads the two as a conflict and picks one.

**Whether the edit is made at all (#163, owner's rulings 2026-09-30):** always. The write-form rule limits body edits after creation to a draft, the unapproved, unedited body of a PR the run created, or a PR whose merge opt-in (`auto-merge`, or `auto-merge-dependencies` for a dependency PR under that gate) is resolved on, and exempts the `Depends on:` line, which is stack metadata the run may always update. So this edit is made on every descendant, including on a direct invocation, and only reported where the PR is published — which keeps the worked examples and a rerun's rediscovery consistent with the body a rerun finds.

## A refused lease push (#217, #268, 2026-12-22)

The contract said to push with a lease and never what to do when the session's permission mode refuses it, and "never ask again for each mechanical step" could be read as forbidding the question *Branch updates* prescribes. That line is about steps the invocation authorised; a refusal is the platform's, and only an answer in the session lifts it.

## Dropped `Repair-Pass:` ids (#345)

`rules/agent-policy.md`, *Branch updates*, asks every rebase to record a branch's `Repair-Pass:` ids first, but it speaks of rebases outside this skill, and nothing here did it. `supervise-prs` counts a PR's repair cycles from those ids. One missing with no push record naming it recovers `unknown`, which counts as spent, so a restack could end a PR's repair budget early.

**What ran (git 2.43.0, a scratch repository, 2026-12-23):** C, stacked on P, held repair commits `c-pass-1` and `c-pass-2`, and the change in `c-pass-1` had also landed on the base. After P's squash merge, `git rebase --onto main <old P> c` printed "dropping … patch contents already upstream" for the first, and only `c-pass-2` was left. Read over `main..c`, the ids before the rebase also included P's own `p-pass-1`, which `--onto` leaves out on purpose. So the range starts where the rebase does: read from the base, every restack would report the parent's ids as dropped, and so would `P_HEAD_OLD` after P was rewritten, since C still holds the abandoned commits. **Why each id carries its trailers:** the rebuild counts passes per `Repair-Type:` and escalations by `Repair-Model:`, and this is the last step that can read them (review round 1).
