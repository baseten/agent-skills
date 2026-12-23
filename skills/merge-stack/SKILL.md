---
name: merge-stack
description: Safely merge one PR, a prefix of a stacked PR chain, or an entire same-repository PR stack, then rebase/restack every affected descendant so merged parent commits do not leak into child PR diffs. Discovers stack structure from actual PR base/head relationships and machine-readable `Depends on:` metadata. Use when asked to merge a stacked PR, merge part of a stack, merge through a PR, or merge an entire stack.
---

# Merge Stack

Safely merge stacked pull requests while preserving clean child diffs.

This file is the contract; the reasoning behind its rules lives in `NOTES.md` beside it, keyed by section. NOTES explains; it never overrides.

A stacked PR is represented durably by ordinary GitHub PR base/head relationships. A child PR may also include this machine-readable line near the top of its body:

```text
Depends on: https://github.com/<owner>/<repo>/pull/<n>
```

The base/head relationship is authoritative. `Depends on:` is human-visible metadata and a discovery aid; never trust it when it contradicts the actual PR base (NOTES).

## Authority and default scope

Invoking this skill authorizes the merges required by the requested mode and the force-with-lease pushes / PR-base updates required to restack affected descendants. Never ask again for each mechanical step.

Never merge more PRs than the requested mode permits.

Supported modes:

1. **Merge this PR** — default when given only one PR URL. Merge exactly that PR, then restack all open descendants above it. Never merge descendants.
2. **Merge through PR X** — merge the unmerged ancestor chain from the stack root through X, in dependency order, restacking after each merge. Leave descendants above X open and correctly rebased.
3. **Merge entire stack** — only when the user explicitly asks for the whole stack. Merge every reachable PR in dependency/topological order.

If the request is ambiguous between one PR and the whole stack, choose mode 1.

## Preconditions

All PRs in one stack must belong to the same repository. Cross-repository issue dependencies are not Git stacks and are out of scope.

Before making writes:

- determine the exact repository from the supplied PR;
- read `CLAUDE.md` / `AGENTS.md` for merge conventions;
- discover the repository default/integration branch;
- fetch the target PR and all open PRs that are ancestors or descendants in its stack;
- inspect each PR's state, draft state, head branch/SHA, base branch/SHA, mergeability/check state, body, and `Depends on:` line;
- fetch every involved head/base branch locally so old commit objects remain available even if GitHub deletes a branch after merge;
- require a clean working tree or use isolated temporary worktrees.

Never depend on `.git/gh-stack` or native GitHub Stack metadata.

## Discover the stack

Build a directed graph where parent -> child when the child's PR base branch equals the parent's PR head branch.

Use `Depends on:` to cross-check and to help locate candidate PRs, but validate every metadata edge against actual base/head branches.

For each open PR record at minimum:

```text
number
url
head branch
head SHA
base branch
base SHA
Depends on URL, if present
state / draft / checks / mergeability
```

Detect and stop on the affected path for:

- `Depends on:` pointing to a PR whose head is not the child's base;
- cycles;
- multiple parent PRs claiming the same child base relationship;
- a child whose base branch is not available;
- cross-repository `Depends on:` metadata;
- a branch used by unrelated open PRs where rewriting it would affect work outside the requested stack.

Fanout is valid: one parent may have multiple direct children.

## Parent-before-child rule

Never merge a child PR while its parent PR is still open.

For `merge through` or `merge entire stack`, always process the graph in parent-before-child topological order. A child can be considered for merge only after its parent has merged and the child has been successfully restacked onto the parent's former base (NOTES: what merging out of order does).

## Readiness before each merge

Immediately before merging a PR, refresh its GitHub state. **A verdict attaches to the commit it was computed on, and the head moves** (`references/ci-and-review-verdicts.md`, *A verdict attaches to a commit*, and *CI is green*): a CI result naming a SHA other than the current head is no signal, nor is a review whose round does not carry to it (*A review is clean* there), and an empty rollup is not a green (`references/absence-is-not-a-verdict.md`). This skill applies that rule's CI-green and verdict-attaches-to-a-commit halves only; its review half is not a condition here — whether a merge needs a review is the repository's protection to decide — so a user-authorized merge is never refused for lack of an automated-review summary.

Never bypass repository protection. Stop that PR if it is:

- draft;
- closed;
- failing required checks;
- blocked by unresolved required review/change requests;
- reported unmergeable/conflicted;
- based on another still-open stack parent;
- otherwise prohibited by repository policy;
- set to close something by a stray closing keyword in its title, its body or a commit message the method would land (`references/authored-write-form.md`, *Closing keywords*).

Reword the title or body where that rule allows it; otherwise hold the PR and give the owner the replacement. **Never rewrite a pushed commit for it**: a squash message written here omits it, but where a merge commit or rebase would land it, hold the PR, naming the commit and what it would close, until the owner chooses a squash or says the close is meant.

A blocked node stops only descendants that depend on it. In an entire-stack fanout, independent sibling paths may continue when safe.

Use the repository/user's requested merge method. If none is specified, follow repository conventions/settings; never invent a different method merely to simplify restacking.

## Core operation: merge one node and restack descendants

For a PR P being merged, snapshot **before the merge**:

```text
P_HEAD_OLD = P's current head SHA
P_HEAD_BRANCH = P's head branch
P_BASE_BRANCH = P's base branch
```

Also snapshot the current head SHA of every descendant before rewriting begins.

Merge P through the available GitHub integration (`merge_pull_request` / equivalent) or `gh` when available. A merge the forge refuses — for its method, or on a rule — is reported with the method and the refusal, never retried by another method.

**Write the merge's commit message explicitly** wherever the method writes one: a squash or merge message carries no stray closing keyword and no skip token (both `references/authored-write-form.md`), so CI on the base runs after a merge wherever the base's workflows trigger on a push — an integration branch's do not, by its preconditions. Never accept a default that concatenates the PR's commit messages, which carry the token where the PR's CI was deferred or not owed (`supervise-prs`, *Deferred CI*, *Integration-branch CI*). **A PR whose commits carry a skip token is never rebase-merged**: a squash or merge commit with that message, whatever method would otherwise apply. Invoked standalone, with no supervising caller, trigger CI once on each restacked descendant whose head carries the token, by *Deferred CI*'s trigger (`supervise-prs`) — never on a PR into an integration branch, which runs no CI (*Integration-branch CI* there).

After GitHub confirms the merge:

1. fetch `origin/<P_BASE_BRANCH>` and verify it now contains the merged result according to GitHub;
2. identify each direct open child C whose base was `P_HEAD_BRANCH`;
3. rebase each child and then recursively restack its descendants;
4. re-read what P's title, body and commits named, and report any the merge closed by mistake, with its closing event; never reopen it.

### Rebase a direct child

**A child another person opened is not rebased** (`references/agent-policy.md`, *Branch updates*, which decides authorship from the forge — an author whose type cannot be established, or an invoking user's account the invocation does not name, counts as another person). **Never force-push a child another session is still pushing to**: wait until it is done and released, then restack it. For a child another person opened, merge `P_BASE_BRANCH` (or, for a grandchild, its parent's new head) into it, push plainly, and retarget as below; every other child is rebased as follows.

For direct child C, preserve:

```text
C_HEAD_OLD = C's head SHA before rewrite
C_PASS_IDS = the distinct `Repair-Pass:` ids on C's own commits, <old-parent boundary>..<C_HEAD_OLD>,
             each with its commit's other `Repair-*` trailers; the boundary is the one the rebase
             below starts from: P_HEAD_OLD, or the proven one where that is not C's ancestor
D_HEAD_OLD = each grandchild D's head SHA before its rewrite
```

Then rebase only C's own commits, dropping P's now-merged commits:

```bash
git fetch origin
git checkout <C_HEAD_BRANCH>
git reset --hard origin/<C_HEAD_BRANCH>
git merge-base --is-ancestor <P_HEAD_OLD> <C_HEAD_BRANCH> || echo NOT_ANCESTOR
```

**Before rebasing, verify `P_HEAD_OLD` is actually an ancestor of C's current head.** If the check fails, `P_HEAD_BRANCH` was force-rewritten after C forked: stop and report the path as blocked instead of rebasing; restacking must resume from a proven old-parent boundary — the tip of the parent lineage C actually forked from, separating parent-owned commits from C's own, established from **independent evidence** (the parent head recorded when C was created, the parent PR's own timeline, commit-by-commit ownership) and confirmed by the same ancestor test — never from the recorded `P_HEAD_OLD`, and never from a mere merge-base with the rewritten parent, which can resolve to the integration-branch ancestor and replay the abandoned parent commits still in C's history as C's own (NOTES: what rebasing from a wrong boundary force-pushes into C's PR).

Only once ancestry is confirmed, proceed:

```bash
git rebase --onto origin/<P_BASE_BRANCH> <P_HEAD_OLD> <C_HEAD_BRANCH>
```

Equivalent isolated-worktree commands are preferred when other work is present.

This exact `rebase --onto new-base old-parent-head child` form is required (NOTES: why a plain retarget leaks P's commits into C after a squash merge).

If rebase conflicts:

- never guess through semantic conflicts;
- abort the rebase;
- leave the remote branch untouched;
- report the affected path as blocked;
- never merge any descendant of that child.

After a clean rebase:

```bash
git push --force-with-lease=<C_HEAD_BRANCH>:<C_HEAD_OLD> origin <C_HEAD_BRANCH>
```

Never use an unconditional `--force`, and never a bare `--force-with-lease`: a
background fetch can advance the remote-tracking ref a bare lease checks, and
then it protects nothing. **A push this session's permission mode refuses** is
handled as `references/agent-policy.md`, *Branch updates*, says of a refused
force-push, the question it asks included; the stack below C waits.

**Then read the ids again, over `origin/<P_BASE_BRANCH>..<C_HEAD_BRANCH>`: each of
C_PASS_IDS no longer there is a dropped id**, and is returned with the push,
its recorded trailers beside it (*Output*): a budget is counted per type, and the
model says whether an escalation was used. The rebase drops a commit already upstream, trailer included, but the
repair pass it records was still spent, so its id stays counted
(`references/agent-policy.md`, *Branch updates*). A dropped id stops nothing. The
ids below the boundary are P's, and are never reported as C's.

Then update C's PR base from `P_HEAD_BRANCH` to `P_BASE_BRANCH` using GitHub MCP/API.

### Update `Depends on:` after parent merge

After retargeting C:

- if `P_BASE_BRANCH` is the head of another still-open parent PR, set C's line to that PR's full URL;
- otherwise remove C's `Depends on:` line entirely.

Preserve the rest of the PR body exactly. **This edit changes the `Depends on:` line and nothing else** — it does not shorten the body, which is not this run's text (NOTES). It is the authored-write-form rule's `Depends on:` exception (`references/authored-write-form.md`, *Editing a PR body after it is created*), so it is always made, and reported where the PR is published.

### Recursively restack grandchildren

Rewriting C changes C's head SHA. Any child D based on C must be rebased from **C's old head** onto **C's new head**, while keeping its PR base branch as C's branch:

```bash
git checkout <D_HEAD_BRANCH>
git reset --hard origin/<D_HEAD_BRANCH>
git merge-base --is-ancestor <C_HEAD_OLD> <D_HEAD_BRANCH> || echo NOT_ANCESTOR
```

As with the direct-child rebase, confirm `C_HEAD_OLD` is actually an ancestor of D's current head before rebasing. If it is not, stop and treat that path as blocked rather than rebasing from an unproven boundary.

```bash
git rebase --onto <C_HEAD_NEW> <C_HEAD_OLD> <D_HEAD_BRANCH>
git push --force-with-lease=<D_HEAD_BRANCH>:<D_HEAD_OLD> origin <D_HEAD_BRANCH>
```

Record D's `Repair-Pass:` ids and their trailers before the rebase, from the boundary it starts from (`<C_HEAD_OLD>` above) to `<D_HEAD_OLD>`, and return each id missing from `<C_HEAD_NEW>..<D_HEAD_BRANCH>` after it, as for a direct child.

Its `Depends on:` URL remains C's PR URL because the logical parent PR has not changed.

Continue recursively through every descendant path — restacking only the direct child leaves grandchildren containing obsolete ancestor commits.

## Fanout example

Before:

```text
main
  -> A
      -> B
      -> C
```

After merging A:

```text
main
  -> B
  -> C
```

B and C are independently rebased with:

```text
--onto origin/main <old-A-head> B
--onto origin/main <old-A-head> C
```

Both PR bases become `main` and both lose `Depends on: A`.

## Linear stack example

Before:

```text
main -> A -> B -> C
```

After merging A:

```text
main -> B -> C
```

B is rebased from old A onto main. C is then rebased from old B onto new B. B's `Depends on: A` is removed; C continues to say `Depends on: B`.

If mode is `merge through B`, refresh B's checks after restacking, merge B, then rebase C from old B onto main and remove `Depends on: B`.

## Entire-stack mode

For `merge entire stack`:

1. discover the full reachable stack first;
2. snapshot its topology;
3. repeatedly choose currently root-most mergeable PRs — where the caller's `ci-mode: deferred` has effect, those touching files disjoint from the merges before them first, and refresh only the next to merge, never every sibling a merge left stale (`settle-and-merge`, *Merge behavior*, states it for the gate's merges; `supervise-prs`, *Deferred CI*);
4. merge one node;
5. fully restack its remaining descendant subtree;
6. refresh checks/mergeability for any PR that may be merged next;
7. continue until all requested nodes are merged or a blocker is reached.

A rebase can invalidate approvals or rerun CI. **Never merge the next PR on stale pre-rebase status** — refresh GitHub status after every rewrite and obey repository requirements.

## Partial-stack mode

For default `merge this PR`, first verify all stack ancestors are already merged / absent. If the supplied PR still targets an open parent PR, stop and explain that parent must be merged first; never silently expand scope.

For `merge through X`, ancestor merges are part of the explicit request. Merge only the ancestor chain through X. Restack everything above X but leave those descendants open.

## PR body metadata format

The canonical stack metadata line is exactly:

```text
Depends on: <full parent PR URL>
```

It belongs near the top of the PR body immediately after issue relationship lines such as `Closes:`, `Resolves:`, or `Part of:`.

There must be at most one `Depends on:` line because a Git branch has one direct base branch. Multiple issue dependencies belong in issue metadata, not in the PR stack-parent field.

## Failure and recovery

GitHub and remote branches are durable state. If the session dies mid-operation, rerunning this skill must first rediscover actual PR bases and remote head SHAs rather than assuming the previous step completed.

Before retrying a partially restacked branch:

- compare remote PR base/head with expected topology;
- check whether the old parent was already merged;
- inspect whether the branch was already force-pushed;
- avoid replaying the same rebase twice.

If state is ambiguous, stop rather than rewriting a branch twice.

## Output

Every authored forge write this skill makes — the merges themselves, and the retargeting and body edits on descendant PRs — follows the posting-identity rule stated once in `references/posting-identity.md`, using the map the caller passes rather than resolving an identity of its own. **Of the authored-write-form rule (`references/authored-write-form.md`), only the brevity part is limited to the body edit, and the restriction on it is stated where that edit is made** (*Update `Depends on:` after parent merge*) (NOTES). Read back the **first write of each kind** through each (transport, credential) pair — a merge, a base retarget, a body edit are distinct write kinds a platform may author differently, and one stack operation routinely performs several through the same pair — and report every observation alongside the result below, one entry per pair carrying each kind observed there; `unestablished` for a kind with no read-back write (NOTES: what reading back only a pair's first write loses).

Report:

- requested merge mode;
- PRs merged, in order;
- merge method used;
- descendant branches pushed, rebased or merged into, each with its head before and after, and whether it applied without conflict or how each conflict was resolved (a review carries across it only on that record, once the caller has applied the rest of `references/mechanical-pushes.md`'s test: `references/ci-and-review-verdicts.md`, *A review is clean*);
- PRs retargeted;
- posting identities observed, keyed by (transport, credential), per write kind observed through each pair;
- `Depends on:` metadata changed, naming each published PR edited;
- remaining stack topology;
- CI/review blockers or rebase conflicts;
- closing-keyword holds and mistaken closes;
- whether the skill can be safely rerun to continue.
