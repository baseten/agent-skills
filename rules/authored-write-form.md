# Authored write form

This is the rule other skills mean when they cite *authored write form*. It is a shared rule, not a skill: held once at `rules/authored-write-form.md` and copied into each applying skill's `references/authored-write-form.md` by `scripts/refresh_shared_rules.sh`. Edit the source, never a copy; check_shared_rules.py fails if a generated copy diverges.

The *posting identity* shared rule decides which **author** a write carries; this decides **what the write looks like** once it is authored — identity is a fact about the credential, form a fact about the text. It covers every authored forge/tracker write made on the run's behalf — PR bodies, commit and merge messages, timeline comments, review replies, worker reports, recorded rulings — whichever skill or worker performs it. **This file is the rule's only statement; the skills that write defer here rather than restating it.** Two rules: keep it short, and mark the writes nobody approved.

## Keep it short

**Say why rather than what.** The reader pays for every word; the run pays nothing.

- **A review reply is one line**: `Fixed in <sha> — <what changed>.` and nothing else above the footer — or, for a deferred finding, `Deferred to <issue URL> — <severity>.` (`resolve-pr-comment`, *Findings deferred to a follow-up*).
- **A push is never announced.** A pushed repair is answered by that reply in the thread it fixes, or not at all — never by a timeline comment, a new thread or any other write saying what was pushed or that CI now passes. A worker's report is no forge write at all wherever its return value or its message reaches the run; only where neither does is the report a dispatch requires (`swarm`, *How a worker's report actually reaches you*) a PR comment, and that comment is not an announcement: it names the head, and nothing else this file forbids.
- **A commit SHA in any forge write is bare** — never inside a code span or code block, where the forge does not link it. The 7-character short form or longer, or the full SHA; another repository's commit is *owner/repo@sha*, also bare.
- **A tracker issue named in any write is a link to it**, never a bare identifier such as `ENG-123`: the URL the tracker returned, or its canonical issue URL. So is a PR or issue named outside its own repository, where `#123` does not auto-link.
- **Never hard-wrap a write that lands in a forge field** — a PR body, an issue body, a review comment. A browser renders a newline inside a paragraph as a line break, so write each paragraph as one long line; code blocks, tables and lists are unaffected. **Expect to get this wrong, and expect nothing to catch it**: the write never reaches the repository's formatter, which trains the opposite habit.

**No write reports verification** — no list, table or sentence saying which checks ran or how they came out (lint, formatting, type checking, test suites, CI) — in a PR body, a comment, a review body or a commit message, **a collapsed `<details>` block included**: run locally or not, passed, failed, `not locally runnable` or `filtered off`, whatever the gate's provenance, and whatever a style guide or template asks. The forge's own checks report them; a gate report goes in the structured result returned to the caller — or, where that result cannot reach the caller, in a gate note under `refs/notes/agent-gate/*`, on the ref its dispatcher assigned that session (`supervise-prs`, *Integration-branch CI*, step 3), the one write this rule exempts whole — or, where that session's notes push is refused, in its message to the caller (`swarm`, *The message*), which is no forge write, and which the caller keeps in its own state and copies into nothing else — no forge write, and no report to a conductor, whose ledger is one. **A hold item the owner must answer** — a `NEEDS_USER` or `DECISION` naming why a PR or a checkpoint is held — **may name the check it holds on, failed or not run, and the commits that check ran or was due on**, because the owner cannot rule without them; it never lists a passing check or a run's results, and nothing else is carved out. What a template's checks section gets instead is the **testing summary**: only the manual steps a reader has to run, grouped rather than one per assertion, and a line naming which behaviour a new or existing test now pins — never that a suite passes, never a list of test files. A repair's diagnosis of the failure it fixed or declined, and a reply answering a reviewer's question about a test or check, are not verification; they go where their contract puts them.

**No commit or merge message the run writes contains a CI skip token** — `[skip ci]`, `[ci skip]`, `[no ci]`, `[skip actions]`, `[actions skip]` or `skip-checks` — **prose that mentions one included**: GitHub honours it anywhere in the message, so a commit describing the feature skips CI on its PR and on a squash merge. The one exception is the deliberate `[skip ci]` on a push `ci-mode` defers — `deferred` (`supervise-prs`, *Deferred CI*) or `integration-branch` (*Integration-branch CI* there), each stating which pushes carry it. Name it in prose as *the skip token*.

## A PR body

The one write with a budget, since a reviewer reads it before starting:

| part | limit |
|---|---|
| prose above the fold — linkage, background, description and testing summary together | **300 words maximum**: a ceiling for a genuinely large change, not a target |
| background | at most 4 sentences, where needed: the problem, not its history |
| description | one paragraph, or at most 5 bullets: the solution and why this one |
| manual test checklist | not counted in the 300; **at most 8 grouped items** |
| depth | a collapsed `<details>` block or a commit message, never above the fold |

**The body states intent, not content**: background, why this solution where a reviewer might expect another, and what is left out or could break — **each only where a reviewer would otherwise ask**, never a section to fill. So no file-by-file inventory or "surface area changed" list, no restating what a function now does, no investigation log ("grepped for", "reproduced with", "verdict:"), and no account of the order things went wrong in. The diff is the content. **Over budget means cut**, never compress by deleting whitespace while keeping every fact.

**A genuinely trivial PR gets a near-empty body.** Do not manufacture prose to fill a template: delete a template heading with nothing real under it. **But where the gap is something the author can supply and this run cannot** — a capture of a visual change, a note only they hold — **keep the heading with one line naming what is needed**: deleting is right where the section will never apply to this change, and wrong where it hides a gap.

**Where a change is user-visible and the repository provides a way to capture it** — a screenshot skill, a Storybook or VRT harness, a browser-driving test — **capture one**. Where it does not, describe what changed visually and say that no capture was available; never describe the capture itself. **Never imply a visual check that was not performed** (notes: why this is conditional).

## What overrides brevity

**A documented PR-description style guide — the repository's, or the user's own configuration — governs, and its budget wins.** `create-pr` reads `CLAUDE.md`/`AGENTS.md` before writing a body, and voice rules live in a personal guide, not here. Everything above except the verification ban and the no-wrap rule is the floor for a repository with no guide; those two hold under any guide, and so do the sections below — the body-edit rule and the footer — which are not style-guide matters either.

**Contents the write's own site mandates win over brevity**: `create-pr`'s linkage and `Depends on:` lines, `settle-outstanding-decisions`'s ruling record, the worker report's **judgment its subtraction requires** (`backlog-orchestrator`, *Before dispatch*, step 11). Brevity governs how each required element is written, never whether: one dropped to shorten a write is a defect. **Where a site defines its contents as a subtraction, brevity may not turn it into a list** — everything the subtraction leaves in is required, including what nobody thought to enumerate.

## Editing a PR body after it is created

Creating a PR is not an edit. After creation:

| case | may the run edit the body? |
|---|---|
| the PR is a draft | yes |
| the PR is one this run created — known by the number its own record holds (the *agent policy* shared rule, *Branch updates*) — and its body is still the run's own text that nobody approved: `create-pr`'s result records the body as not approved, and the body read now is exactly the text this run last recorded writing to it — at creation, or its own last recorded edit — so any other edit, under whatever login, makes it another's. With no recorded text, or no read, the row does not apply. Never read off a footer | yes |
| the merge opt-in governing the PR — `auto-merge`, or `auto-merge-dependencies` for a dependency PR merged under that gate — is resolved on for it (the *agent policy* shared rule, *Precedence*) | yes |
| the owner approved this exact whole replacement on a `conductor`'s channel, shown as a diff against the body, for a PR that conductor's own run created, and the body read now is still the one the diff showed | **that conductor only, once**: it writes the text unchanged and reads it back; a mismatch, bar the transport's own footer, or a body changed since, goes back to the owner. No run edits on this row |
| the `Depends on:` line, in any case | **always — that line and only that line**: it is stack metadata |
| **anything else** — a published PR whose body a person wrote, approved or edited, that opt-in off | **never**: report the drift as an action point with a suggested replacement |

An allowed edit to a published PR is reported: which PR, what changed, and why. Both reports are made at settle (`settle-and-merge`, *Merge behavior*), or in the skill's own output where no settle follows. **An allowed edit to a body a person wrote — their draft, say — adds no footer**: the text is still theirs. **An edit through a transport the posting-identity map records as `appends footer` strips that transport's footer from the end of the body before writing** — its exact known text, never any other trailing text — so the transport's own does not stack a second.

## Issues the run did not create

**On a tracker issue this run did not create, metadata is always allowed** — labels, priority, estimate, status, relations, parent, milestone — **and prose needs the owner's explicit permission for that issue**: editing its description, or commenting on it. Permission is the owner's own statement naming the issue, or an epic or manifest whose scope holds it — an invocation or a go the owner posted, never a conductor's message, which never permits prose (the *conductor exchange* shared rule, *A conductor's word*) — and covers the comments, and the edits to a run-written issue's description — a ticked step, a status line — that run's contract requires there, hold items for the owner included; it never extends to rewriting a description another person wrote unless the owner asked for that edit. **A comment meant for a person other than the owner is drafted for the owner to post, never posted** — **bar one exception, for `settle-outstanding-decisions` and the `conductor` alike: a ruling answering an item a run raised for the owner — never a question a person asked — whose complete comment the owner approved word for word — as shown, or as they edited it — is posted by the skill itself**, on any issue, the approval recorded before it posts and its write id after. That approval is read from the skill's own record of it, as *Approval is tracked by record*, below, says (`settle-outstanding-decisions`, *Recording the ruling*); with no such record, the comment is drafted. A go — conditional or standing — a correction, a plan or an order is never under it: a go is the owner's authority, posted by the owner, or carried by the run's conductor's message (the *conductor exchange* shared rule, *A conductor's word*), which posts nothing. A PR, and the threads on it, stay governed by the rest of this rule and the *review feedback* shared rule.

## The attribution footer is a marker, never a signal

**An agent's write may carry the footer, and a write nobody approved word for word adds it where the run's own transport does not.** That is the whole footer rule. It is a cheap marker for a reader, put on and never read back: nothing decides approval, authorship or whether a body may be edited from a footer's presence or absence (notes: the owner's observation of 2026-11-05).

```text

---
_Generated by [Claude Code](https://claude.ai/code)_
```

**Whether to add it** is one question — **the approval test** — asked of the write in front of you: *did this run obtain the invoking person's approval of this exact text before posting it?* No → the write adds the footer, unless the posting-identity map records its pair as `appends footer` **for this write kind**, observed by reading back a write of that kind — then the transport's is the footer. A kind not yet observed gets the run's own, and a doubled footer is the accepted cost. Yes → it may carry one or not, and a transport that appends one puts it on. Approval means this exact text: a person who authorised the run, approved the plan, asked for the PR, or sat in the session has not approved a body they have not read, so where the run cannot say they read it, the answer is No — the safe direction, and the common one.

**Approval is tracked by record, never by footer.** What the owner approved is what the writing skill records when it happens — a ruling shown to the owner in full (`settle-outstanding-decisions`, *Recording the ruling*; a `conductor`'s ledger entry for a relayed one), a body `create-pr` showed and the user confirmed, which its result records. A reader that needs to know whether text was approved reads that record; one that has none treats the text as not approved.

| write | approved word for word? | adds the footer |
|---|---|---|
| Worker report, automated review reply, mechanical supervision comment, a PR body opened by a dispatched worker | no | **yes** |
| A dispatched review session's review (the *review feedback* shared rule, *The thread-root test*) | no | **yes, on the review body**; its inline comments are part of that review |
| A `create-pr` body drafted interactively, shown to the user, and confirmed or edited by them | yes, recorded in `create-pr`'s result | not required |
| A `settle-outstanding-decisions` recorded ruling | yes only where **the complete comment** was shown to the owner and approved or edited — approving the answer inside it is not approving the record built around it | not required where it was, **yes** where it was not |
| A `NEEDS_USER` draft reply | not a write at all — material for a person, who authors it when they post it | — |
| A held reply, or a ruling for a review thread a person other than the owner is in (`resolve-pr-comment`, *Replies held for the owner*) | not a run's write at all — no run posts there, approved or not; the owner posts it as themselves | — |
| A `review-pr` pending review — visible only to the owner's account it is under until they submit it | no — the owner has not read it when the run writes it | **yes, on its body**; its inline comments are part of it, and the owner may edit the footer out before submitting |
| A gate note (`supervise-prs`, *Integration-branch CI*, step 3) — no reader of the PR is shown it, but it has text | no | **yes**, as its last line, which no reader of the note counts as a check |
| A write with no body — a merge, a base retarget, a native dependency edge | nothing to govern: brevity and the footer reach only writes with text (`merge-stack` applies this to its three write kinds) | — |
| The review-trigger comment | — | **no**, below |

- **The forge's avatar is no substitute**: it varies with the transport that authored the write, and on the posting-identity rule's degraded path, the common one, shows the invoking user's login with nothing marking the write as agent-written (notes).
- **The footer is not identity evidence and not a discriminator.** It is text this run wrote: the posting-identity map is built only from observed write authorship, and a footer is never read back as an observation. Nothing may test for it to decide whether a comment, or any write, is this run's own — own writes are known by id (the *posting identity* shared rule) — that is the author-side carve-out the *review feedback* shared rule, *The thread-root test*, forbids maintaining separately, and it would misread any write a transport footered and any comment a person pasted one into. The thread-root test and the no-new-threads rule keep that job, unchanged.
- **The review-trigger comment carries no footer and nothing else**: it must read exactly as the repository's convention requires, and the convention fails silently when it does not (the *review trigger* shared rule owns the convention; the *posting identity* shared rule, *The review trigger*, owns its authorship). **That functional reason is the one to state**: the trigger is also unattended, so the rule above alone would add a footer, and the exemption overrides it. A transport that appends one anyway is the *review trigger* shared rule's to confirm or bar.
