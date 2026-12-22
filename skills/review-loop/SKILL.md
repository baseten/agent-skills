---
name: review-loop
description: Internal — invoked by implement-issue-core before its final checks. Review a pushed branch before its pull request exists, fix what the review finds, and repeat for at most three rounds, asking nobody anything. A sanity check that leaves less for the bot and human reviews that follow. Not for a branch that already has an open PR, nor for reviewing someone else's.
---

# Review Loop

A reviewer that knows nothing of how the change was made reads it; this session fixes what is real; the caller carries on. **It never holds the run**: no question, no go, no approval, and nothing here stops the PR being opened.

`NOTES.md` holds the reasoning. It explains; it never overrides.

## When it runs

The caller gives the branch, pushed, and the base it will merge into. **The limit is three rounds**, and nothing raises it.

**Skip the loop, saying why in the report**, where the branch already has an open PR (its review is `supervise-prs`'s), or where this session cannot start a subagent: a session reviewing its own work with its own reasoning in view is not this check.

## Each round

1. **Review.** Start a fresh subagent, a new one each round. Its brief holds only the checkout's path, the base and head to diff (`git diff <base>...<head>`), and where the repository keeps its review rules (`CLAUDE.md`, `AGENTS.md`, a review guide). It never holds the issue, your reasoning, or an earlier round's findings. Ask it for defects only, each with its file and line and what goes wrong, using the `code-review` skill where it has it, and to change and post nothing. A reviewer that fails or returns nothing readable is not a clean round: try once more, then stop as `not reviewed`.
2. **Drop what isn't real.** A finding is a claim: read the code it names before accepting it (`references/establish-do-not-assume.md`). Drop one the code disproves, one that is only wording or taste, and one an earlier round dropped, each with its reason.
3. **Set aside what isn't yours to fix**: a product or security trade-off, a change outside the issue's scope, or one your caller's contract forbids. Leave the code alone and report it as a decision. The loop goes on with the rest; whether the caller must stop for it is the caller's rule.
4. **Sort the rest into one fix list before editing anything.** *Local*: one place is wrong, so fix it there. *Rule*: a rule is wrong, so fix it and everything that now contradicts it. *Shape*: one assumption fails in several places, so find every place and fix them together, never only the ones reported.
5. **Fix the whole list in one commit** ending with the trailer `Review-round: <n>`, and push it as your caller's contract says to push.

## When it ends

- **Clean**: step 4's list is empty. Nothing is left to fix, whatever steps 2 and 3 took out.
- **Out of rounds**: round 3's fixes are pushed, and no commit after the head round 3 read is reviewed again, a second implementation attempt's included. Never start another round because findings kept coming.

**A restart counts the rounds from the branch**: the highest `Review-round` trailer in `<base>..<head>` is the last round done. At the limit, the loop is over. What an earlier round set aside is not on the branch, so the report says it may be missing.

These rounds are their own count. They spend no implementation attempt and no repair cycle, and nothing left over from those buys another round.

## Report

Return this to the caller. The loop posts none of it; it travels in the caller's result, wherever that goes:

- one line: the rounds run and how it ended (`clean`, `out of rounds`, `not reviewed`, or `skipped` and why);
- each finding set aside in step 3, as a decision: the question, its file and line, and a recommendation. The run raises it as it raises any other;
- each finding dropped, with its reason, in a line.

Opening the PR, its bot review and its human review follow as they would have anyway. A clean loop is evidence for none of them.
