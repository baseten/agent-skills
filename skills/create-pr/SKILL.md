---
name: create-pr
description: Create a GitHub pull request following repo conventions and any explicit base branch supplied by an orchestrator. Ensures tracker-specific implementation linkage, records direct stacked parent PRs with `Depends on:`, verifies the created PR, and triggers the repository's automated review convention when requested by the calling workflow.
---

# Create a GitHub Pull Request

## Task

Create a pull request: $ARGUMENTS

This file is the contract; the reasoning behind its rules lives in `NOTES.md` beside it, keyed by section. NOTES explains; it never overrides.

Determine `owner/repo` from the current git remote. Determine the default branch from the repository — never hardcode `main`.

## PR base branch

- A user/caller-supplied required base **takes precedence over the repository default branch**. Validate it exists in the same repository; if it does not, **stop** — never fall back.
- No explicit base → the repository default branch. Call the result `<pr-base>`.

## Detect a stacked-PR parent

A non-default base is not automatically a stack parent (long-lived integration branches exist). Precedence:

1. caller supplied a parent PR URL → fetch it and verify its head branch is exactly `<pr-base>`;
2. otherwise search open PRs in this repository for one whose head branch is exactly `<pr-base>`;
3. exactly one → it is `<parent-pr>`;
4. none → `<pr-base>` is an ordinary integration base; add no stack metadata;
5. ambiguous → **stop** rather than writing incorrect metadata.

A parent PR must be in the same repository — cross-repository dependencies are scheduler/tracker relationships, never Git stack parents.

## Before creating the PR

Read `CLAUDE.md`/`AGENTS.md` for branch conventions, PR templates, draft/full rules, tracker linkage, and review-trigger conventions.

**That read does not supply the gate.** Where the caller supplied the check set and its outcomes, use them and do not re-derive. Where no caller did — a direct invocation, or a caller passing none — derive the set here, before running anything and before drafting the body: the base branch's required status checks, falling back to the workflow's check steps and marking the set unproven, mapping each required context to the local command that produces it, carrying a context with no local equivalent as `not locally runnable`, and one, or a part of one, CI's filters would not run for this change as `filtered off`, by the test `implement-issue-core`, *Final local verification*, states: the `paths` and `paths-ignore` filters of its `pull_request` and `pull_request_target` triggers, read against the PR's whole diff as `references/ci-and-review-verdicts.md`, *Path filters*, reads them, or the repository's change-set tooling. `branches` filters are not applied, a workflow with neither trigger is never filtered off, and it fails closed: where the workflow files, a filter or a change-set result cannot be read or reproduced here, the PR changes the workflow, its filters differ between base and head, or the tooling CI runs compares against a base other than the PR's, the check runs; under `per-pr`, a required context whose whole workflow is filtered off never reports on the PR, a hold the forge will keep, so it goes with the gate report in the returned result, with its workflow and filter, never in the body (where the caller is `implement-issue-core`, it derives the set the same way in its *Final local verification*, and passes it). **Never from the `CLAUDE.md`/`AGENTS.md` list read above** — that list describes the gate and drifts from it, so a run built on it is complete against the wrong thing and the gate report then states that completeness as compliance. Run the locally runnable part not filtered off before opening the PR unless the caller explicitly documents that final verification was already completed by `implement-issue-core`, and hold the set and its outcomes for the gate report under Output.

**Under `ci-mode` `deferred` or `integration-branch`**, where the caller passes it on, the head the PR opens on carries `[skip ci]` in its commit message, so opening it runs no CI (`supervise-prs`, *Deferred CI*, *Integration-branch CI*) — under `integration-branch`, unless the caller passes the repository's `pull_request` triggers as excluding the branch, when nothing runs to skip (*Integration-branch CI*, step 1). The integration PR itself is the exception: its caller opens it on a head carrying no token, since its opening run is the one CI run it gets.

**Branch naming**: follow documented repo convention; otherwise preserve the current branch — never invent a convention. An existing branch a caller passes is preserved whatever the convention: it is already pushed.

# Tracker-specific issue linkage

Every implementation PR is unambiguously linked to the exact canonical issue URL it implements. Determine the tracker from that full URL.

| tracker | linkage |
|---|---|
| GitHub Issues | a GitHub-recognized closing keyword with the **full canonical issue URL** (`Closes: https://github.com/acme/repo/issues/123`; `Fixes:`/`Resolves:` where repo convention requires). `Part of:` alone is insufficient when the issue should auto-close on merge — and is exactly what you emit when it should not (coverage finding, below) |
| Linear | preserve the **full Linear issue URL** near the top of the body and follow the workspace's documented linking convention, preserving any recognized identifier in title/body. Never invent GitHub `Closes:` semantics for a Linear issue — completion automation is workspace-specific |
| other | follow documented integration semantics; with no reliable convention, retain the full canonical URL and report that automatic status transition cannot be guaranteed |

If an implementation PR cannot be linked to an exact issue, **stop** rather than creating an orphan (NOTES). Ad-hoc PRs with no tracked issue are the exception only after the user confirms there is no issue — directly, or through a caller passing that confirmation as the user gave it (`implement-issue`, *Phase 1, from an existing branch*), never a caller's own judgement that there is none.

## A PR shipping against a coverage finding links but does not close

When the caller reports a **coverage finding** — a declared dependency satisfied on paper whose capability is absent, leaving acceptance criteria stubbed, disabled, or omitted — a closing keyword would auto-close an issue nobody finished (NOTES). For that PR:

```text
Part of: https://github.com/acme/repo/issues/123
Blocked by: https://github.com/acme/repo/issues/131
```

- `Part of:` instead of any closing keyword; `Blocked by:` naming the prerequisite issue the finding produced; a body section stating which acceptance criteria are unmet and why.
- The issue stays **open**; closing it is a human decision once the gap is filled, never a side effect of this merge.
- On Linear and other trackers: keep the canonical URL and do not apply the workspace's completion automation; where you cannot tell whether the integration will transition the issue on merge, say so rather than assuming it will not.
- **Report which form you emitted**, so the caller reconciles completion against it rather than assuming a close.
- Scope narrowly: a **recorded** coverage finding only — never a PR whose author merely feels uncertain (NOTES).

## The integration PR

**An integration PR** (`backlog-orchestrator`, `integration-branch.md`) **implements no one issue**: it carries the linkage line of every issue in its batch — the closing form where that issue's merged PR fully implemented it, `Part of:` otherwise — and names each batch PR the run did not create. Those lines are required contents and survive the body budget as linkage lines do; nothing else in it may push it past that budget. Its gate is the full tier the caller ran and passes, never re-derived here.

# PR description template

Tracker relationship line(s) first. Immediately after them, if `<parent-pr>` exists, exactly one:

```text
Depends on: <full parent PR URL>
```

Then a blank line and the normal description/template. `Depends on:` always means the direct Git stack parent PR, never tracker issue dependencies.

**Anything the title or the body claims about existing code needs a read behind it before the PR is created** (`references/establish-do-not-assume.md`, *You are about to assert it*) — both are read by every reviewer and by the owner, and a remembered blast radius renders identically to a checked one. **The title is included deliberately**: it is composed in the same step and shown for the same confirmation, and a claim moved from the body into the title would otherwise escape the check by getting shorter.

**The body is short and states intent rather than content** — the authored-write-form rule stated once in `references/authored-write-form.md`, including its 300-word budget, what the body must not contain, and *Closing keywords*. Apply it from there rather than restating it. **Whether the body was approved is decided here, and this skill is where it actually splits**: a body opened by a dispatched worker was not, and a body this skill showed to the user under *Creating and verifying the PR* below and created after their confirmation or edit was — that confirmation is approval of this exact text, which is the whole condition. Where the run cannot say the user read the body, it was not. **The approval is recorded in the output** (`references/authored-write-form.md`, *Approval is tracked by record*). Its consequences at this decision point: the linkage lines, the `Depends on:` line where there is one, and — **on a PR for an issue, where the caller passes the `charter` flag, a `<!-- Chartered scope: … -->` comment** with one or two sentences from the issue, after the linkage and `Depends on:` lines — and on one opened with no issue a one-line **`Source:`** — the brief's permalink, or its gist in a sentence, where the caller passes one — are **required contents** and survive the budget, as are the `Part of:`/`Blocked by:` pair and its unmet-criteria section under a coverage finding. A template's headings are not: the write-form rule keeps or deletes each. **The `CLAUDE.md`/`AGENTS.md` read above is where a repository's or user's own PR-description style guide is found** — read it before drafting the body, not after, and where one exists it governs the body's shape and its budget wins over the floor. Run its edit pass if it has one.

# Creating and verifying the PR

- **Open the PR ready, not as a draft, where the caller passes a merge grant for it** — its repository resolved `auto-merge: true`, or it goes into the run's integration branch under `ci-mode: integration-branch` — **unless a required check comes only from a `ready_for_review` trigger**, read from the base's workflow files as the *CI and review verdicts* shared rule, *Path filters*, reads them, `types` included: opened ready, that check would never run. Then open a draft, and the merge path's publish fires it. **Open ready only where every base workflow file parsed and the required-check set (*Before creating the PR*) is proven**; an unreadable workflow or an unproven set opens a draft. Otherwise the merge path's publish is a no-op. A caller whose gate is unreachable — `merge-stack` missing, say — passes no grant.
- **Classify a docs draft rule before applying the grant, from `CLAUDE.md`/`AGENTS.md` on the base**, never the head, which the PR can edit. One that PRs open as drafts yields to the grant, its conflict reported at the caller's preflight. One that a PR, or a kind of PR, **stays in draft until** something happens is a hold, and so is one that cannot be told apart: open a draft, held (the *draft state* shared rule), never published or merged, and report it. An explicit draft preference also holds the draft. **Opening it ready can make the forge request code owners' reviews**: that is the forge's act (`references/review-trigger.md`), and this skill still requests no reviewer itself.
- Otherwise draft/full behavior follows repo docs; otherwise work repos default to draft and personal repos to full. Explicit caller/user preference wins.
- **The `Chartered scope:` line is what makes a later ratchet check possible, and it is only truthful now.** One or two sentences from the issue, written at creation while the scope is still uncontested. A supervising run compares each repair push against it (where the run is `backlog-orchestrator`'s, its *PR promotion and central supervision*); recorded later it would be written from the diff and could only agree with it, and the body is where it survives a session boundary that a run's own state does not. Only on `charter`, and hidden, since no reviewer reads it (NOTES).
- **Report the as-created draft state** — supervising workflows need it to tell a run-drafted PR from a human-drafted one, and this skill never changes draft state after creation (NOTES).
- Use GitHub MCP in remote/web environments; `gh pr create --base <pr-base>` locally when available.
- Directly invoked by a user → show proposed title/body and confirm before creation. Chained from an authorized implementation workflow → no second confirmation.

After creation, fetch/read the PR and verify:

1. head/base are correct;
2. canonical tracker linkage is present exactly as intended, **in the intended form** — a closing keyword only where the issue is fully implemented, `Part of:` plus `Blocked by:` where a coverage finding was reported. A PR that links correctly but closes an issue it only partly implements passes a linkage check and still ends the issue's life. No stray closing keyword;
3. `Depends on:` is correct when stacked and absent when not.

**Do not report success before verification.**

# Automated review trigger

By default, implementation workflows expect this skill to trigger the repository's documented automated review after the PR is created and final implementation state is pushed. `references/review-trigger.md` decides which convention that is, what the trigger is and from which account — including a documentation-review convention invoked rather than posted, and the fallback when that skill is unavailable — and when review is triggered again; apply it from there, and do not restate it here.

- Every other authored write this skill makes — the PR itself, its body, any other comment — follows `references/posting-identity.md` (availability test included) and `references/authored-write-form.md` without exemption.
- A caller may explicitly request a **deferred review trigger** (e.g. an intentionally early WIP draft): create/verify the PR but do not trigger until the caller later requests it.

# Boundaries

This skill ends after PR creation, verification, and the review trigger. Later review fixes belong to `repair-pr`/`resolve-pr-comment`; long-lived event supervision belongs to the invoking orchestrator.

# Output

Return:

- PR URL; canonical issue URL + tracker, or `none` with the confirmation relied on; PR base branch; parent PR URL when stacked;
- issue linkage verified: yes/no, **and the form emitted** (closing keyword, or `Part of:`+`Blocked by:` for a coverage finding);
- **the gate report**: every check with its outcome and the head and toolchain it ran at, and where the set came from, from the set held since *Before creating the PR* — the caller's, or the one derived there. It is built from that set and from nothing else; a report assembled at this point from whatever is to hand is the failure the derivation exists to prevent, arriving one step later. Under `per-pr`, it carries each required context whose whole workflow is `filtered off`, with its workflow and filter (*Before creating the PR*). **It is returned here and never written into the body or any comment** (`references/authored-write-form.md`). A report with a check missing is incomplete, not short — and a caller that accepts it has moved the discovery of a skipped step from itself to CI;
- **for each claim about existing code carried in the title or body, the artifact read to settle it** — or that it was posted marked unverified, with what would settle it. The body carries the claim and never the audit trail (the write-form rule), so without this the read leaves no durable record and the caller either repeats it or trusts it;
- draft state as created (draft/ready) and what decided it (merge grant, repo docs, caller preference, default);
- **body approved: yes or no, with the body text as written and as its read-back showed it** — yes only where the user was shown this body and confirmed or edited it before creation; the body-edit table reads both;
- review triggered/deferred and how, with the posted trigger comment's id — and **where the convention was a skill invocation rather than a comment, that skill's returned result in full**: the round it ran, its findings by class with the actionable count, its declined/completed status, and the posting-identity observations it returned. Forward them; do not summarize them away. On a documentation-only routed PR this skill posts **no** trigger comment, so the routed skill's entry is the run's only comment-kind evidence and the bullet below has none of its own to report;
- **the posting identities observed, one entry per `(transport, credential)` pair written through, carrying both halves of its key plus the write kind observed** — the PR's creation and the trigger comment reported **separately**, even where they share a pair: a platform can author the two kinds differently, and a merged answer overwrites one observation with the other (NOTES). Report invoking-user entries too, and `unestablished` where a write was not read back — the trigger comment's entry is the only comment-kind evidence the caller's next trigger selection can use.
