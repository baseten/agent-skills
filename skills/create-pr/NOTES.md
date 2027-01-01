# create-pr — design notes

Companion to `SKILL.md`. That file is the contract; this one holds the reasoning behind its rules, keyed by section. Read a section's note before changing its rules or when applying them to a case the contract doesn't obviously cover. Nothing here overrides the contract.

## Coverage findings and linkage form

A closing keyword is a **claim** that merging this PR completes the issue, and GitHub acts on that claim whether or not it is true. A PR shipping against a coverage finding — a declared dependency satisfied on paper (closed, merged, correctly linked) whose capability turned out absent, leaving acceptance criteria stubbed, disabled, or omitted — would, under a closing keyword, auto-close an issue nobody finished. The tracker then reads complete over work that was never done, and the gap survives only in a PR body nobody re-reads. Half-finished work must not reach a terminal state by default.

The non-closing form is the *same test* as the general linkage rule, read the other way: "`Part of:` alone is insufficient when the implementation issue should auto-close on merge" — and a coverage-finding PR's issue **should not** auto-close, because it is not finished. Reporting which form was emitted matters because the caller reconciles completion against it rather than assuming a close.

Scope this narrowly: it applies to a **recorded** coverage finding, never to a PR whose author merely feels uncertain — otherwise every hesitant worker degrades its linkage and nothing auto-closes anymore.

On Linear and other trackers, the same rule holds through a different mechanism (do not apply the workspace's completion automation), and where you cannot tell whether the integration transitions the issue on merge, saying so beats assuming it will not.

## Automated review trigger

The rule and its reasoning — the convention, documentation-review routing, the trigger comment's account and text, and when review is triggered again — moved to `rules/review-trigger.md` and `rules/review-trigger-notes.md` (#142), because `backlog-orchestrator`, `implement-issue` and `npm-upgrade-orchestrator` issue triggers under it too, and the last of them on PRs that never pass through this skill. What stays here is what only this skill does: the first trigger after creation, and the deferred trigger a caller can request.

**Why the Output forwards the routed skill's result whole.** On a documentation-only routed PR no trigger comment is posted, so the comment-kind identity evidence this skill's Output otherwise supplies has no source — and the routed skill posts the comment that would have supplied it. Summarizing its result away also breaks the producer→recorder chain into `summarize-wave`, which is where its findings become action points and reach the merge gate at all.

## The PR body's brevity

The brevity rule lives in `references/authored-write-form.md`; what is local here is which of this skill's elements survive it. All of them do — the linkage line, `Depends on:`, and the `Part of:`/`Blocked by:` pair with its unmet-criteria section — and they have to be named rather than left to inference, because each exists to prevent a specific failure a shorter body would reintroduce: an orphan PR, a lost stack edge, an issue auto-closed over work nobody finished. The elements that brevity is actually aimed at are the ones nothing requires: the implementation narrative, the restated issue, the log of what was tried.

**Why an issue-less PR carries a `Source:` line (Oct 2026):** with no issue, the brief is the only scope a later settle has, and a run's own state does not survive a session boundary. The body is where `Chartered scope:` survives for the same reason, so the brief lives beside it. A permalink or a one-sentence gist, never the prose verbatim: it is a pointer to the scope, not a copy of it, and the body budget still applies.

**Why `Chartered scope:` is written only on request, and hidden (owner's ruling, 2026-11-23):** it used to go on every PR opened for an issue, visibly, under the linkage lines. Only `backlog-orchestrator` reads it — `implement-issue` passes `supervise-prs` no scope check — so on every other PR it was a machine line in the first thing a reviewer reads, which the owner, asked, did not recognise having asked for. The caller that reads it now asks for it (`charter`), and it goes in an HTML comment: the raw body is where adoption reads it, and the raw body keeps a comment. A missing charter already degrades safely — the check reports itself unavailable — so a PR without one loses nothing. `Source:` stays visible: it is the issue-less PR's linkage, and a reviewer wants it.

**Why a template's headings are no longer required contents (same ruling):** listing them beside the linkage lines contradicted the write-form rule, which deletes a heading with nothing real under it, and the stronger statement won in practice — runs kept every heading and filled it. Required contents are what something downstream reads; a heading nobody reads is not one.

## Why body approval is mode-dependent, and why this skill is where it splits

Every other deferral site makes writes of one kind: a repair pass's replies are never read before posting, a walkthrough's rulings always are. This skill is the only one that authors the same artifact both ways — a PR body opened by a dispatched worker, which nobody has read, and a PR body this skill showed to the user and created after their confirmation or edit, which its author owns. So whether the body was approved is a real branch here, and the confirmation step under *Creating and verifying the PR* is exactly the evidence that decides it. Where the run cannot say the user read the body, the answer is No.

**Why approval is returned rather than marked by the footer (owner's observation and ruling, 2026-11-05):** the body's footer used to be the record of this split — present on a worker's body, absent on an approved one — and the body-edit table read it back. The cloud MCP transport appends the footer to every write by itself, so an approved body could not be posted without one and the footer could not mean *unapproved*. The split is now returned as `body approved`, which the caller forwards to settle.

## Why the output reports identities per write kind, even under one (transport, credential) pair

The PR's creation and the trigger comment are distinct write kinds a platform may author differently under the same pair — an app-scoped token attributes most endpoints to the user and some to the app. A merged single answer would overwrite one observation with the other, and the trigger comment's entry is the only comment-kind evidence the caller's next trigger selection can use. Filed under a composite key but reporting only the transport, an entry cannot be merged into the caller's map at all. The invoking-user entries are reported too because they are exactly what trigger selection needs — a single-valued output would force the caller to lose either the distinct path for later writes or the invoking-user path for later triggers.

## Why the as-created draft state is reported

No supervising workflow promotes a draft on its own judgement (`rules/draft-state.md` owns that rule, including where a repository's own convention instructs promotion), but each tracks as-created beside current state, and the held-draft and publish-as-step-of-merging rules need the distinction this field carries: a workflow cannot tell a PR this run drafted from one a human drafted unless this skill says so. This skill itself ends at creation and never changes draft state.

## Why a merge grant opens the PR ready (#190)

Where the gate can merge a PR, the merge path publishes it anyway, so a draft only postpones a publish to the moment it can cost a wait. Opening it ready removes that step. Only a grant the caller resolved from the policy file does this, because the file is what can authorize a merge; this skill never reads the file itself. A docs rule mandating drafts is an as-created rule, not a hold, so the grant wins and the caller reports the disagreement. An explicit draft preference is a hold and wins over the grant. The code-owner request the forge may make on a ready PR is named here, where it happens, so it is not mistaken for a reviewer request the run made.

## Substantive vs mechanical pushes

The test and its reasoning moved to `rules/mechanical-pushes.md` and `rules/mechanical-pushes-notes.md` (#140), because `review-docs` applies it too and pointed up into this skill for it. The re-trigger rule that applied it here moved to `rules/review-trigger.md` (#142), which cites the test; this skill now carries it only through that rule.

## Why an unlinkable PR stops rather than ships

An implementation PR that cannot be linked to an exact issue would be an orphan the recovery and completion machinery cannot see — restart logic, completion semantics, and coverage reconciliation all key on the linkage. The ad-hoc exception exists only after the user confirms there is no issue. A caller may relay that confirmation (Oct 2026, for `implement-issue`'s existing-branch entry, which asks for it when the invocation is silent): what matters is that the user, not a workflow, decided the work has no issue. A workflow that merely lacks an issue URL has no such confirmation and still stops — that is the orphan the rule exists to prevent.

## Before creating the PR

**Why the claim check is applied here and not left to the bundled reference (round 12, Sept 2026):** a reference sitting in a skill directory and cited nowhere near the write is a reference nobody reads. This skill composes the two artifacts every reviewer and the owner read first, in one step, under one confirmation — so the check is stated at that step. The **title** is included on purpose: it is composed in the same breath as the body and shown for the same confirmation, and a claim moved into it would otherwise escape by getting shorter.

**Why the verification goes in the output rather than in the body:** the write-form rule keeps the audit trail out of the body, correctly, which means a read performed here leaves no trace anywhere unless the output carries it. Without that field the caller either repeats the read or trusts the claim, and the rule's own requirement — say so where you verified what you could have assumed — has nowhere to land.

**Why this skill derives the gate the same way rather than reading the
documentation list (round 1, Sept 2026):** a directly-invoked `create-pr`, or one
whose caller omitted the gate, would otherwise build a gate report from
`CLAUDE.md`/`AGENTS.md` — complete against a list that describes the gate and
drifts from it. A report complete against the wrong source is worse than none:
it reads as evidence that the gate ran. (That report was a body table until
issue #158 moved it to the output: `rules/authored-write-form-notes.md`.)

**Why the derivation sits before the body and not in `# Output` (round 2):** it
was first written where the gate report is described, which is after the checks have
run, the body has been drafted and the PR has been created. A direct invocation
therefore ran the documentation list, created the PR, and only then met the rule
saying not to — so the rule was unreachable by the path it existed for. A
derivation that decides what to run belongs where running is decided.

**Why the checks themselves are a shared rule now (#383):** this section held a
short version of core's, which had drifted from it. A direct invocation, or a
branch from `ship-branch`, now gets the whole text, the toolchain and
environment rules included. What stays here is what only this skill does: it uses
a caller's record, never derives a second one, and derives before the body. The
fallback "where that reading is not at hand, nothing is filtered off" went,
because the reading is bundled; filters that can't be read still mean the check
runs. The reasons are in `rules/final-checks-notes.md`.

**Why this skill fixes no failing check, and asks about one (#395):** it has no
attempt budget, and on a direct call the branch may be one the person is still
working on. It said nothing about a check that failed, so a reader could open the
PR over it in silence. A direct call already waits for the person to confirm the
title and body, so the failure is put to them there. A caller that does fix them
passes its record, and by then has decided the PR opens.

**Why the output carries an environment failure (#383, the fresh read):** the
shared rule tells its reader to stop and report one that can't be confirmed, and
to report one that comes back after its re-run. This skill gained both with the
rule, and its output had a line for neither, so a stopped run had nowhere to say
why no PR exists.

**Why a `ready_for_review`-only required check keeps the draft, and why an unclear docs rule is a hold (#190 blind audit):** opened ready, the PR never publishes, so a required check only a publish starts would never run and the gate could never open; as a draft, the merge path's publish fires it. A docs rule that a PR stays in draft until something happens is a person's decision to hold it, which no merge grant overrides, and a rule that cannot be classified is read as the hold because publishing a PR someone meant to keep back cannot be undone, while holding one costs only the owner's time.

**Why *Path filters* is cited by path at the ready-or-draft choice (#383, the re-read after the rebase over #368):** the gate paragraph no longer cites it, so this skill carried the rule only because `rules/final-checks.md` does. This choice reads it too, so it is cited and declared here, and a later cut to the other rule can't take it away unnoticed.

**Why unreadable means draft, and why the draft rule is read from the base (#190 narrow audit):** *Path filters* counts an unreadable workflow as matching, which fails closed for missing CI but fails open here: a `ready_for_review`-only workflow nobody could parse would go undetected and the PR would open ready with a check that never runs. So opening ready needs every base workflow read and the required set proven. The draft rule is read from the base, and its hold also travels as the caller's held-draft preference, because the head is the PR's own text and could edit away the hold that governs it.
