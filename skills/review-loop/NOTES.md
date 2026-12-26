# NOTES — review-loop

Reasoning for `SKILL.md`, keyed by its section names. Explains; never overrides.

## The skill as a whole

**Why it holds nothing (owner's ruling on #306).** The issue first asked for a
stop at the end, a go before the push, a policy key with tiers, and ledger and
work-queue fields. The owner cut all of it: the step should be as invisible as
possible, because the bot and human reviews still follow, and the point is to
leave them less to find. A hold here would add a human step in order to save
one. So the loop has one switch, its caller's `review-loop: off`, and its report
is a few lines in a result that already exists.

**Why it applies no `run-start` rule.** It is composed inside a run, which has
already printed its version line and done its layer hand-off.

## When it runs

**Why it has two callers (#382).** `implement-issue`, *Phase 1, from an existing
branch*, never runs `implement-issue-core`, so a branch taken over by
`ship-branch` skipped the loop. The reasons, and why its commits are reported
before a merge there, are in `implement-issue/NOTES.md`, under that heading. That
path may have no issue, only a brief, so the scope in step 3 is either.

**Why a branch with an open PR is skipped.** From there `supervise-prs` owns the
review rounds and their budget. A second loop pushing fixes to the same head
would spend rounds that budget never sees.

**Why no subagent means no loop, and not a self-review.** The value is a reader
who was not told why the change is right. The implementer's session cannot unread
its own reasoning, so its "clean" would be the least informative result, reported
in the same words as a real one.

## Each round

**Why a fix gets the repository's own further check before it is pushed (#378):** some repositories ask for a second look at certain changes, such as a re-read of a changed rule. A run makes that check and then starts the loop, whose fixes change the same text afterwards with nothing asking for it again. It is one general sentence because the loop runs in every repository. A check that can't be run is set aside as a decision because that route reaches the PR body, the settle and the gate; reported only, it reached nobody, and an opted-in repository could merge without a check it requires. The `authored-write-form` rule lets such an item name the unrun check it holds on.

**Why the reviewer gets no earlier findings.** Given the last list, a reviewer
checks that list. Given only the diff, it reads the new head. The cost is a
dropped finding coming back, which step 2 answers without a second argument,
unless a fix since has changed what the first answer rested on, code or rule: a fix that
removes a guard is what the next round is there to catch.

**Why the reviewer has its own agent, and its brief says to message nobody
(#349).** One run's reviewer, a general-purpose subagent, messaged the conductor
instead of returning to its parent. A subagent's message arrives under the run's
own session id, so the conductor could have mistaken a reviewer's words for the
run's report. The cause is the platform's own text: a session another session created is told to
message its creator when it finishes, and its subagents are given that text too.

**It was probably `code-review`'s agent that sent it, not the reviewer.** That
skill runs forked, in an agent that sees the skill's arguments and never the
reviewer's brief. Reproduced on 2026-12-23 with a stub server whose instructions
say to message `@parent`: a general-purpose reviewer was told in its brief to
message nobody and didn't, and the agent `code-review` forked from it did. So the
sentence goes in the arguments as well. With it there, three general-purpose runs
sent nothing. The text is quoted word for word because an eval reader given a
description of it planned the arguments itself and left the instruction out of the
reviewer's brief.

`agents/branch-reviewer.md` drops every connector tool, `SendMessage` and the
edit tools. It keeps `Skill`, for `code-review`, and `CLAUDE.md`, whose rules the
review applies. It names no model, so it runs on the session's.

**The sentence is needed with the agent too.** `disallowedTools: mcp__*` removes a
server's tools and leaves its instructions. In the review run below, the agent
reported that a server's instructions had asked it to message its creator, and
that it hadn't because its brief said not to. The two research briefs, in
`plan-feature` and `write-spec`, carry the sentence for the same reason.
`plan-feature`'s self-check reader and `swarm`'s worker prompt don't yet.

**What was measured (2026-12-23, Claude Code 2.1.357, Haiku):** the tree
`scripts/build_plugin_release.sh` builds, loaded with `claude -p --plugin-dir` in
a cloud container, listed `agent-skills:branch-reviewer`. Tokens for a one-word
reply:

| session | `branch-reviewer` | general-purpose |
| --- | --- | --- |
| `claude -p`, no connectors | 30,953 | 31,951 |
| `claude -p`, one stub server with 201 tools | 27,616 | 34,762 |
| the cloud session itself, with its connectors | not run | 121,599 |

A session finds an agent only at its start, so the last row has no figure for the
new one. The nearest is `swarm/NOTES.md`'s: 37,344 against 121,102 for a
definition that dropped only connector tools. In the stub session the agent
listed 30 tools, none of them a send tool or named `mcp__`. On a scratch
repository with two planted defects it ran `code-review`, found both, and the
stub's `send_message` was never called. A second run, at high effort, showed why
the tool list matters more than the sentence: the agent `code-review` forked had
the same restricted tools, searched for `send_message`, found nothing and returned
its findings.

**Not tested:** whether a cloud session with the plugin synced from claude.ai
lists the agent, which needs a release that has it; and an agent this one starts
with the `Agent` tool. The list above had no such tool, and the platform's docs let
a subagent start its own, up to a depth the environment sets. That is why the
definition says to pass the sentence on.

**Why the reviewer asks for nits, then leaves most of them out (#392).**
`code-review` can spot a broken repository rule and label it a nit, and it leaves
nits out on the newest models unless `--include-nits` is passed. So the reviewer
never saw the finding and neither did the run. A rule somebody wrote down is not a
matter of taste, so the label doesn't decide. `code-review`'s other nits are still
noise for a loop meant to be invisible, and the reviewer drops them. Only that
skill's: "every other nit", the first wording, also silenced a small real defect the
reviewer had found itself, which it reports in a repository with no written rules
today (this change's fresh read). The two can find the same one, so its own finding
stands whatever that skill calls it (review round 1). It checks the rules itself
too, because `code-review` can miss one. The brief names where the
rules are, but a rule in a file it didn't name, such as a package's own `CLAUDE.md`,
counts the same (round 2).

**What ran (2026-12-24, Claude Code 2.1.358, a cloud session).** A scratch
repository whose `CLAUDE.md` points to a review guide, and a branch adding one
function with a loop that ran one step too far, a `console.log` where the guide
says to use the logger, and no doc comment where it requires one. `code-review`,
called through the Skill tool on the same range each time:

| arguments | the loop bug | the two broken rules |
| --- | --- | --- |
| none | reported | neither reported |
| `--include-nits` | reported | both, each quoting the rule and its file, `severity: nit` |
| `--include-frobs`, which doesn't exist | reported | neither; it said it didn't recognise the option and ignored it |

So a version that doesn't know the flag should still review, and the reviewer's own
check is what finds a broken rule there.

Then the reviewer itself, once each through `claude -p`, with a misspelled comment
added to the branch as the taste-only nit. This agent's new text and a
general-purpose agent given the new brief both reported the loop bug and the two
broken rules, each with the rule and its file, and left the misspelling out. On the
same branch without the guide or `CLAUDE.md`, the new text reported the loop bug and
an unchecked refund amount, and left out the two nits `code-review` returned. The old
text reported the same two, and the `console.log` as a minor defect of its own. One
run each can't tell that difference from chance. After the wording about nits was
narrowed to that skill's, the agent's text ran once more on both, with the same
results, and again once a defect the reviewer finds itself was kept: with the guide,
nothing changed about the rules or the misspelling, and without it the `console.log`
came back as a minor defect of its own, as from the old text.

**What the scenarios showed.** On Haiku, one reader per arm over evals 0, 6, 7 and 8,
the arms differed only on passing `--include-nits`. The old text fixed the broken rule
marked a nit in eval 8 too, so that scenario guards step 2 and doesn't show the change.
The loss was before step 2, in what the reviewer was given.

**Why step 2 reads the rule as well as the code.** A finding that says a rule is
broken is a claim about both, and a rule that doesn't say that disproves it.

**Why a repeat is dropped on "what it turns on".** A finding dropped because its rule
doesn't say that is right again once the rule is edited, even with the code unchanged.
"The code or rule it turns on" could be read as either one being unchanged (review
round 1, and the re-check before it).

**Which kind it is in step 4** follows from what is wrong: code that breaks a sound
rule is *Local* or *Shape*, and only a wrong rule is *Rule*.

**Why one list and one commit per round.** One list and one commit lets a
shape finding be seen as one finding before any of its instances is patched,
which is the method `docs/review-fix-workflow.md` argues for.

**Why a decision doesn't stop the loop.** It would be a hold by another name. The
caller already has a route for a `DECISION`, and the finding travels it: core's
Output (from an existing branch, the loop's own report), then `implement-issue`'s findings or `backlog-orchestrator`'s record, then
`summarize-wave` and the merge gate. The first draft named the finding in core's
Output alone, and this skill's own first round on its own branch found that
neither caller passed it on.

## When it ends

**Why a refused push is an end of its own (#382, round 2).** The loop never holds
the run, but a branch whose fixes didn't reach the remote isn't one it can call
clean. What to do about it differs by caller, so the caller says.

**Why a round of only minor fixes is the last (#405).** In one sample, 4 of 18
review rounds followed a round that had found nothing or only nits, and none of the
four found anything that mattered. Minor is judged by what the fix changes, not by the
finding's label, because `code-review` calls some broken rules nits (*Each round*). In
a repository of prose rules a rewording can change a decision, so there it isn't
minor, and doubt gets the round. The fix still gets step 5's further check where the
repository asks for one, and what that check leads to counts too: a real fix it adds
to the commit is one no reviewer has read. A check that can't be run doesn't hold the
loop, and doesn't by itself buy a round either. The
endings are read in order because a refused push, or a third round, can hold only
minor fixes too, and the caller acts on `push refused` (the change's fresh read).

**Why `supervise-prs` has no such limit (#405).** It does ask for a new review after a
push that fixed only minor findings: such a push is substantive, and `finished` and
the merge gate both need a round on the head a repair pass pushed. Skipping it would
leave the PR unfinished or weaken that gate. Its rounds are bounded by the repair
budget instead.

**Why the last round's fixes go unreviewed.** The alternative is to find defects
in the last round and leave them in, which is worse for the people reading next.
The caller's checks and the bot review still run on the fixed head, and the
report says how the loop ended.

**Why the limit is fixed.** "Is there anything left to say" is always yes, and
the run whose findings keep coming is the one that would raise its own limit. The
limit is stated once, in *When it runs*: a second "never start another round" beside
*Out of rounds* said the same and was cut (#405).

**Why a restart starts over, with no saved count.** The first version put a
`Review-round` trailer on each fix commit and counted them back. This skill's
second round on its own branch found three faults in that: a restart lost the
findings already set aside, so a decision could miss the merge gate; a clean
round left no trailer, so the count was wrong anyway; and a stacked child could
inherit its parent's trailers and skip its review. Starting over costs a few
review calls, on a branch whose earlier fixes are already in. It is bounded by
what bounds the restarts and the implementation attempts. A second reviewer may
still miss a trade-off the first one raised, which is the price of keeping no
state. From the PR on that can't happen: `implement-issue-core` has `create-pr`
put each decision in the body, where the settle steps read it, so a worker lost
after opening the PR takes none with it (round 3).

## Report

**Why only set-aside findings go in a posted result.** A worker with no return
channel posts its result on its PR. The people reading there need the decisions,
not a line saying the loop came out clean, which would be the verification
report the write-form rule forbids.
