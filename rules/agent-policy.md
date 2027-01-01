# Agent policy

This is the rule other skills mean when they cite *the policy file* or `.claude/agent-policy.json`.

Shared rule. Edit `rules/agent-policy.md`, never a bundled copy.

It states the file's contract: where it lives, its schema, precedence, resolution, fail-closed handling and the merge permissions. Which keys a skill reads, and their built-in defaults, each reading skill states itself.

## The policy file

Personal and work repositories legitimately want opposite behavior from the same run — merge on settle versus leave every merge to the owner, a generous repair budget versus a tight one — so this policy belongs to the repository it governs, not to the run. A repository declares it in `.claude/agent-policy.json`, the one policy file every agent workflow in this repository reads — `backlog-orchestrator` and `implement-issue` read their budgets and `auto-merge` from it, and `npm-upgrade-orchestrator` reads its merge opt-in from it too. **`schemas/agent-policy.schema.json` indexes every key with its type, its default and which skills read it**; a file points at it with `"$schema": "https://raw.githubusercontent.com/baseten/agent-skills/main/schemas/agent-policy.schema.json"` so an editor, or an agent opening the file, can see what each key does.

**No key waives a gate condition**: `settle-and-merge`, *The merge gate*, is the gate's only definition (its *Merge behavior* says what to do with a request for one). **`ci-mode` (per PR, default `per-pr`) waives none.** `deferred` defers CI until the PR is quiescent (`supervise-prs/ci-modes.md`, *Deferred CI*) and narrows the stale-green re-check to file overlap inside the gate's own definition (`settle-and-merge`, *Merge behavior*), as the owner's opt-in. `integration-branch` batches a `backlog-orchestrator` run's PRs into an integration branch the run creates for itself, named from the `integration-branch-prefix` key (`supervise-prs/ci-modes.md`, *Integration-branch CI*): for a PR into that branch the gate's CI condition reads a local gate record and a merged-tip check, which the *CI and review verdicts* shared rule (*CI is green*) states and the gate cites, and the one PR from that branch into the default branch is gated on CI as any other. **`minimize-ci-runs` is the old name**: `true` resolves to `deferred`, `false` to `per-pr`. **`review-defer-severity` (per PR, default `off`) waives none either**: a finding it defers is resolved with its follow-up issue linked, so the thread is not open when the gate reads it (`resolve-pr-comment`, *Findings deferred to a follow-up*). Only the repository's file turns any of these on (*Precedence*). **`publish-triggers-review` (per PR, default `false`) adds a condition**: `true` makes a publish require a fresh review round before the gate opens (`settle-and-merge`, *Merge behavior*). It takes the ordinary precedence, since `false` still requires a clean review that counts for the current head.

Every key is optional, and an absent key takes its built-in default. One file carries every option the reading skills' defaults name as well as the merge policy, deliberately: a second option surface is exactly how two mechanisms drift apart.

**No key decides by author what is repaired.** Whether a review comment may be auto-fixed is decided by what it asks for, not by who wrote it, bar the invoking user's question-shaped change requests (`references/review-feedback.md`, *What may be auto-fixed*). **No key lets a run post in a thread a person is in**: no run posts there, not even a reply the owner approved (`resolve-pr-comment`, *Replies held for the owner*). A file that still sets `auto-fix-reviewers` or `auto-resolve-comments` carries a key the schema does not know, so it is ignored and reported (*Fail-closed handling*).

**It is policy that can authorize merges, so it is a config file and not prose** — never a `CLAUDE.md` paragraph, and never a project-level skill override (`rules/agent-policy-notes.md`: why neither mechanism works).

## Precedence

Two mechanisms override the built-in defaults, and the precedence is stated here and nowhere else: **an explicit invocation argument beats repo config, which beats the built-in defaults — for every key but these: the two merge permissions, `auto-merge` and `auto-merge-dependencies`, `ci-mode` with its alias `minimize-ci-runs` and the `integration-branch-prefix` it reads, `review-defer-severity`, and `branch-update`.** For the merge permissions the repository's opt-in is the only route to a merge, exactly as the merge gate states for `auto-merge` (`settle-and-merge`, *The merge gate*): an invocation argument can switch either off for a run, narrowing its gate, but never on — an invocation cannot open one. Without the exemption, an invocation could authorize merges in a repository that never opted in, which is precisely what the merge gate exists to prevent. **`branch-update` is the same shape**: an invocation can set it to `merge`, never to `rebase`, because `rebase` is the value that licenses a force-push (*Branch updates*). **So is `ci-mode`**: an invocation can switch it to `per-pr`, never to another mode, because `deferred` narrows the merge gate's stale-green re-check, and `integration-branch` grants merges into its branch (*Merge permissions*); `integration-branch-prefix` is the file's alone. **So is `review-defer-severity`**: an invocation can lower it toward `off` — `P2` to `P3` included — never raise it, because a deferred finding no longer holds the gate.

## Resolution

**Policy resolves per PR, from the repository that PR lives in.** A run can span repositories — a `backlog-orchestrator` run's manifest in one, PRs landing in several — and per-repo difference is the entire point, so there is no run-wide policy read once from the manifest's repo. In a `backlog-orchestrator` wave where one repository carries a config and another does not, the first repository's PRs follow its file and the second's follow the built-in defaults, in the same run, at the same settle. One config, resolved once and applied run-wide, would do the opposite of what the file is for: work-repo rules on a personal repo's PRs, or the reverse.

Keys scope to different objects, and each resolves from the repository that owns its object: a per-PR key from the PR's repository, a per-issue key from the issue's. A reading skill whose keys also scope to the run states where those resolve from.

A skill that starts a run — `backlog-orchestrator`, `implement-issue`, `npm-upgrade-orchestrator`, `conductor`, and `resolve-pr-comment`, `walk-owner-steps`, `write-spec` and `plan-feature` invoked by a person — reads the file at the run's preflight — its start, where it has no separate preflight — once per repository in the run's scope, from the head of that repository's default branch as the run finds it at start — and never again during the run. **This file can authorize merges, so it is owner-authored configuration, and a run must never honour a version written by one of its own workers**: not from a worker's branch, not from a PR, not re-read after a mid-run merge moves the default branch. The policy governing a run is the one in the repository state it started from; a config change takes effect at the next run's preflight. A restart's preflight is a fresh read — that is the restart re-deriving from durable truth, not a worker write leaking in. A skill a run invokes — `settle-and-merge`, or `implement-issue` under a caller that passes its resolved policy — uses the policy its caller resolved and does not read the file itself.

## Fail-closed handling

**The old file name still counts.** The file was `.claude/backlog-orchestrator.json` before it was shared; where `.claude/agent-policy.json` is absent and that one exists, read it and report the old name.

**An absent file means the built-in defaults, unchanged.** The file is opt-in, and absence is the common case.

**A file that is present but cannot be honoured fails closed**: resolve it as below and report it in the checkpoint output, never guess at what it meant.

| what cannot be honoured | resolves to |
|---|---|
| the whole file, because it does not parse | the built-in defaults for that repository, except `branch-update`, which resolves to `merge`; reported as unreadable |
| a key the schema does not know (`schemas/agent-policy.schema.json`, `$schema` itself excepted), so a misspelled `auto-merge` produces no merges | ignored; the key it misspells takes its built-in default |
| a value of the wrong type, or outside its key's enum, for any key but `branch-update`, however close it reads: `"ci-mode": "integration"` and `"review-defer-severity": "P1"` grant nothing | that key's built-in default |
| a `0` for `concurrent-open-prs` or `concurrent-workers`; a `conductor-clear-at` outside 50000–1000000; a `wake-idle-window` outside 15–240 minutes; a `conductor-fallback-minutes` outside 10–240; a `working-hours` whose form or time zone cannot be read, or whose start and end are equal | that key's built-in default |
| inside an object key (`manual-steps`, `spec`, `feature-plan`), a field that fails any of these tests, or one the object does not know | that field's default |
| a `branch-update` value of the wrong type or outside its enum | `merge`, not the built-in `rebase`, which licenses a force-push |
| `minimize-ci-runs: true` beside a `ci-mode` other than `deferred` (`false` beside any mode is no disagreement: it only names the default) | `ci-mode: per-pr` |
| an `integration-branch-prefix` that would make a run's branch an invalid ref name, one `git check-ref-format --branch` rejects, or the repository's default branch, where a merge into it would be a merge into the default branch under the wrong permission | `ci-mode: per-pr` |

Nothing needs a guard beyond these: no stray key or bad value ever zeroes a budget.

**A key the schema knows but the reading skill does not read** — `auto-merge-dependencies`, say, which only `npm-upgrade-orchestrator` reads — is ignored, not reported: the file is shared, so every reader sees keys that belong to another.

Report the resolved policy per PR in the checkpoint output, with its source — invocation argument, repo config, or built-ins — so an auto-merge is visible in the record before it is a surprise.

## Branch updates

**`branch-update` (per PR, `rebase` or `merge`, default `rebase`)** says how a run brings a stale PR branch up to its base, or restacks a child onto its parent outside `merge-stack`. It governs branch updates only, never the merge method.

- **`rebase`**, the default for every PR the key applies to (below), rebases onto the base and pushes with `--force-with-lease=<branch>:<the head recorded before the rebase>` — never a bare lease, never `--force`.
- **`merge`** merges the base in, for a repository that configures it.

**What a rebase rewrites and drops:**

- **The lease protects commits pushed after the recorded head.** Commits already on a branch the key applies to are rewritten, by the owner's ruling, which is why another person's PR merges instead.
- **A repair commit the rebase drops as already upstream needs no record**: a rebuild of the counters looks for it on the head the force-push replaced (`supervise-prs`, *Adopt*).
- **A rebase runs with `--no-keep-empty`**, so an earlier trigger's empty commit is not carried.

**A stack's parent is rebased first and its open children restacked after:**

- a child another person opened, by merging its parent's new head in;
- each other child with `git rebase --onto <parent's new head> <parent's head recorded before its rebase> <child>`, once that old head is confirmed an ancestor of the child, each child's lease pinned;
- whatever rebases a parent returns its old and new head to the caller, which restacks before the next merge.

**How the push is classified:**

- **A clean rebase is a mechanical push, as a clean merge is; a conflicted one is classified exactly as a conflicted merge is** (the *mechanical pushes* shared rule, which `supervise-prs` applies), though a head a repair pass pushed gets its own round either way (the *CI and review verdicts* shared rule, *A review is clean*).
- **A conflicted update — rebase or merge — is made only by a dispatched `repair-pr` pass or the caller's own restack conflict fix.** Anywhere else the update is not made and the PR is reported conflicted.

**A refused force-push — a mode that blocks them — is never replaced by a merge.** Only once one is refused, the first row that fits decides:

| the refused push | the run |
|---|---|
| is a refresh riding with another repair | returns the refresh unmade, unasked (`repair-pr`, *Recovery / checkpointing*) |
| is in a subagent or a workflow agent, where nobody can answer | holds the update and reports it |
| is in a session whose own invocation names a conductor | reports `blocked: permission`, asking here only where that send fails twice (*conductor exchange* shared rule, *Reports*). The line that report gives, typed here by the owner word for word, is the approval, for that one retry |
| is where the owner can answer in this session, through a structured question tool — their own session, or a worker session they can open, the one question a dispatched worker asks (`swarm`'s worker template; `backlog-orchestrator`, *Implementation worker contract*, item 8) | asks before reporting, once, as below |
| is anywhere else: nobody can answer, or there is no structured question tool | holds the update and reports it |

**The question** goes through the platform's structured question tool (`AskUserQuestion` in Claude Code): its header the PR number, naming the branch, the head the lease pins and the new head, with two options, never a merge:

- **Force-push (Recommended)** — push with the recorded lease;
- **Hold** — leave the branch as it is.

**For this question, the Force-push option chosen — never a free-text answer — is the in-session approval the mode needs**, and an approval relayed from another session never is. Retry the same command once, never with different flags, never `--force` and never a bare `--force-with-lease`. **In every case the outcome is reported**: the pushed head, or held. A lease rejected as stale is not retried in that pass: the head is re-read and adopted as a head move, and the next pass decides.

**Who authored the PR decides whether the key applies.** It does for a PR authored by the invoking user, one a run created, and one a `Bot` authored. **A PR another person opened is updated by merging the base in, whatever the key says**, so their local branch is not rewritten under them. Authorship is the PR author the forge reports, observed as the *posting identity* shared rule requires and never read from content; **a PR a run created** is one whose number that run's own record holds — its `create-pr` result, or a resumed run's state block or checkpoint — never inferred from its body, title or branch name; an author whose type cannot be established, or the invoking user's account where the invocation names none, counts as another person, so the PR merges.

**Beyond that, two exceptions, and only two:**

- **never force-push a branch another session is actively pushing to** — a live worker's, a repair pass in flight: wait until it is done and released (`swarm`, *Releasing a worker*), then update it by its effective value; never merge instead of waiting;
- **the run's own integration branch keeps merging the default branch in** (`backlog-orchestrator`'s `integration-branch.md`), because every open PR of its batch is based on it; the PRs into it rebase like any other.

## Merge permissions

**`auto-merge`** — whether the merge gate can open for this repository's PRs. `false`: the run never merges a PR into the default branch, and nothing else unless `ci-mode: integration-branch` grants it below. `true` permits a merge only through the gate `settle-and-merge`, *The merge gate*, defines — the key is the opt-in the gate requires, never a bypass of its other conditions. This file is the only place `true` can come from (*Precedence*). Resolved `true` — or `auto-merge-dependencies` for a dependency PR under its gate — it also permits editing a published PR's body (the *authored write form* shared rule, *Editing a PR body after it is created*). Execution mechanics live in `settle-and-merge`, *Merge behavior*.

**One grant covers every consumer of this key, `implement-issue` included, and that is deliberate.** The permission is scoped to the *gate*, not to the skill that evaluates it: `auto-merge` does not say "this orchestrator may merge", it says a PR this owner's agentic workflow produced may merge **when the whole gate holds** (`settle-and-merge`, *The merge gate*, is its only definition, and its *Merge behavior* owns when it is evaluated). Every consumer defers to those for all of it rather than carrying a copy, so a run that satisfies the gate is not riskier because a different skill drove it (`rules/agent-policy-notes.md`: why not per-consumer keys). What the invocation-override exemption guards *is* a real distinction, and it stands: an argument's authority comes from whoever composed the prompt, a committed file from someone with write access to the repository.

**`ci-mode: integration-branch` is the one other merge grant, and it is narrower**: it lets the gate open for a PR whose base is the integration branch its run created, and for nothing else — never the default branch, so the PR from the integration branch into the default branch merges only under `auto-merge`, and is otherwise the owner's. Like `auto-merge`, it is the opt-in the gate requires and bypasses none of its other conditions; unlike it, it permits no body edit (the *authored write form* shared rule, *Editing a PR body after it is created*). Its read-by is `backlog-orchestrator` alone (`supervise-prs/ci-modes.md`, *Integration-branch CI*).

A config written before a consumer existed grants that consumer too, from the moment the skills are reinstalled. An owner who wants no autonomous merging at all sets both `auto-merge` and `auto-merge-dependencies` to `false` and leaves `ci-mode` off `integration-branch`; an invocation argument narrows any of them for a single run, `ci-mode` by switching it to `per-pr`.
