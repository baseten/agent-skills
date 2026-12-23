# NOTES — review-skill

Reasoning for `SKILL.md`, keyed by its section names. Explains; never overrides.

## What this reviews, and what it replaces

**Why a third reviewer rather than widening `review-docs`.** They differ in the
oracle, and the oracle is the whole review. `review-docs` checks claims against a
codebase at `path:line`; a contract makes no claims about a codebase, it makes a
reader decide. Their finding taxonomies follow from that and share nothing:
`FALSE_PREMISE` has no analogue here, and `SHAPE` has none there. What they do
share is termination, which is why that left as a rule rather than either skill
absorbing the other.

Issue #93 proposed a thin orchestrator over review and repair primitives. This
skill is review only, deliberately. `repair-pr` already owns bounded repair and
already takes a finding set; a second repair primitive would restate its budgets
where they could drift.

## Establish what changed for a reader

**Why the arms come from git and never from a committed copy.** A baseline in the
tree is a second contract to maintain, and the one that goes stale is the one
nobody is reading. `CLAUDE.md` states this for the method generally; it is
repeated here only as an instruction to the script, which is where it is acted on.

## Which scenarios to run

**Why the scoped run is the default and the full corpus the request (#282).** The
section used to run a skill's whole corpus, and every declared consumer's whole
corpus for a rule change. On the large skills that was 100–160 scenarios a round
per arm, the most expensive step in a contract PR, and most of them pinned
sections the change never touched. Callers narrowed it in their prompts instead,
and a prompt override is lost at compaction and lost again in a repair pass's
brief. So the cheap run is now what the contract says, and the expensive one is
what a caller has to ask for, which is the direction that survives a lost prompt.

**Why a protected rule's pinning list joins the default.** Those scenarios are the
ones `CLAUDE.md` already requires before a protected rule's text change merges, so
leaving them out of the review's default would only push the same round onto
someone who remembers it. `CLAUDE.md`'s eval-budget defaults said that round runs
once over the batch, proposed to the owner with an estimate, never unasked. A
repository-wide contradiction pass on #282 found the two documents disagreeing on all
three. The round runs in round 1 only, so it stays once per PR and never per fix
iteration, and the batch path stays for a caller that says the round runs over its batch
later.

**Why only the owner's word starts that round (review round 1 on #282).** The first fix
for that contradiction made routing a protected-rule change here the ask. Neither
document said who routes, and the round that review came from was itself dispatched by an
orchestrator. So an agent's routing would have started the round with no estimate and no
owner word, and the cost gate `CLAUDE.md` set would have depended on who happened to
route the PR. For protected rule 1 that round is about 56 ids across 12 corpora: 24
readers, 2–4M tokens at `CLAUDE.md`'s per-reader figure. The reviewer offered two
shapes: start the round only on the owner's own invocation or routing, or tie the
default to a repository routing configuration. A narrowed form of the first was taken:
the owner's own invocation, or a brief naming the round, but not routing alone, even
the owner's, since a routed brief that says nothing about the round cannot be told
apart from an agent's. A routing
configuration says where a review goes, not who pays for it, and a key that ran the
round for any caller would restore the defect for every orchestrator at once. No such
key exists either, and a new policy key is a change of its own. The owner's word reaches
a dispatched review in one form: a brief that asks for the round by name. A caller
writes that only on the owner's word, as an orchestrator does when the owner told it to
run protected-rule PRs' pinning evals in the per-PR round. A silent dispatch leaves the
round named as not run, with the estimate the owner needs to start it. That is where
`CLAUDE.md` already put the decision. **Why round 2 never runs it, even when the owner
asks after round 1:** round 2 raises no new findings on text round 1 read
(`rules/prose-review-round-budget.md`), and a pinning round is a fresh reading of that
text, so its findings would have no round to land in. It runs outside the review once
the owner starts it, on the path `CLAUDE.md` keeps for a round no review carried; a
repository-wide contradiction pass on round 1's fix found the gap. Scenarios:
review-skill #8 (a silent dispatch), #9 (a brief naming the round, and the owner asking
only at round 2).

**Why the corpora list names the pinning evals' corpora separately.** They usually sit
in skills the change never touched (protected rule 1's list spans twelve), so
the two change-shaped cases above them could never reach them. The same pass found a
reader following those cases literally would run only the edited skill.

**Why choosing the ids is the reviewer's judgement and not a script.** Nothing in
`evals.json` keys a scenario to a section, and a script matching scenario prompts
to section prose is the prose-grepping check `CLAUDE.md` forbids. The selection is
reported, so a reader of the review can see what was left out and question it.
If `evals.json` gains a token naming the sections a scenario pins (a `pins` field,
say), a script can take the selection over.

**Why a doubtful scenario runs.** Leaving one out is unrecoverable within the
review, since an unrun scenario reports nothing, while running one extra costs a
scenario's share of a batched reader.

**Why the notes above still speak of a round before merge (#346).** `CLAUDE.md` now runs
a pinning round per batch, and an owed one holds no merge of its own. What starts one
inside a review, and that round 2 never does, is unchanged.

## Comparing the arms

**Why a disagreement is read twice (#346).** One reader per arm is noisy: in the round
that measured the `supervise-prs` cut, ten scenarios regressed on the first reading and
not on the second, with the text unchanged between the two. A disagreement reported off
one reading sends the author to fix text that did nothing. It costs one more run of that
scenario on each arm. Scenario: review-skill #10.

## What is a finding

**Why `UNPINNED` is a finding at all**, given it names no defect in the change:
because the alternative is a reviewer arguing about behaviour with nothing to
settle it, which is the loop this repository has already paid for. Issue #93's
ordering is `bug → failing eval → repair → passing eval`, and a change whose
behaviour no scenario covers cannot enter that ordering at step one. Reporting
the missing scenario is cheaper than discovering its absence in round two.

**Why `SHAPE` is called out in the taxonomy rather than left to `CLAUDE.md`.**
The classification exists in `CLAUDE.md` and was still missed on a live change:
one assumption about where reasoning lives arrived as three separate findings
across three rounds, and each was patched where it landed. A reviewer that can
name the shape is the cheapest place to stop that, because it is the one holding
all the instances at once.

## The rounds

**Why this skill's report carries no revision marker**, where `review-docs`'s
does. A marker is a promise that the named commit was read, and the budget rule
governs certifying one. This review's consumer is a person deciding whether to
merge a contract change, not a gate reading a freshness line; adding a marker
would create an obligation with no reader and a way to be wrong with no benefit.

## When to reach for a real task run

**Why `skill-creator` is named here and not made a dependency.** It answers a
question the scenario corpus cannot — whether the model behaves better, judged
blind — and its baseline for an existing skill is explicitly the previous
version. But it needs test cases and a human in the loop, so making it mandatory
would price out the common case, which is a two-paragraph contract edit.

The capability-based wording is load-bearing rather than polite. An earlier
session concluded `skill-creator` was the wrong instrument here, having
generalised from its trigger evaluator — a separate subsystem that never reads
`evals.json`. A skill that silently skipped it would have made that mistake
permanent and invisible; one that reports what it could not run makes it a line
in a report someone can question.
