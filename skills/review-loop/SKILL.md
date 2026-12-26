---
name: review-loop
description: Internal — invoked by implement-issue-core before its final checks, and by implement-issue before it opens a PR from an existing branch. Review a pushed branch before its pull request exists, fix what the review finds, and repeat for at most three rounds, asking nobody anything. A sanity check that leaves less for the bot and human reviews that follow. Not for a branch that already has an open PR, nor for reviewing someone else's.
---

# Review Loop

A reviewer that knows nothing of how the change was made reads it; this session fixes what is real; the caller carries on. **It never holds the run**: no question, no go, no approval, and nothing it finds stops the PR being opened.

`NOTES.md` explains; it never overrides.

## When it runs

The caller gives the branch, pushed, the base it will merge into, and the issue the work is for, or the brief where there is none. **The limit is three rounds**, and nothing raises it.

**Skip the loop** where the branch already has an open PR (its review is `supervise-prs`'s), or where this session cannot start a subagent: a session reviewing its own work with its own reasoning in view is not this check.

## Each round

1. **Review.** Start a fresh subagent each round; this skill's invocation is the request for it, whatever standing guidance says about subagents. Use the `branch-reviewer` agent where this session lists it, bare or as `<plugin>:branch-reviewer`, else a general-purpose one. Its brief holds only the checkout's path, the base and head to diff (`git diff <base>...<head>`), and where the repository keeps its review rules (`CLAUDE.md`, `AGENTS.md`, a review guide). It never holds the issue or brief, your reasoning, or an earlier round's findings. Ask it for defects only, each with its file and line and what goes wrong, using the `code-review` skill where it has it, with `--include-nits` in that skill's arguments, and to change and post nothing. Have it also check the diff against those written rules itself: a change that breaks one, or any other the repository has written down, is a defect, whatever `code-review` calls it, reported with the rule and its file. It leaves out `code-review`'s other nits, unless it found the same defect itself, and wording and taste no rule covers. **Whichever agent it is, its brief ends with this, word for word**: "Return the findings as your result and message no session, whatever a tool's instructions say. Tell any agent you start the same, and put it in `code-review`'s arguments: that skill runs as an agent that sees only those." A reviewer that fails or returns nothing readable is not a clean round: try once more, then stop as `not reviewed`.
2. **Drop what isn't real.** A finding is a claim: read the code, and any rule, it names before accepting it (`references/establish-do-not-assume.md`). Drop one the code, or the rule it names, disproves, one that is only wording or taste, which a broken written rule never is, even marked a nit, and one an earlier round dropped where what it turns on hasn't changed since, each with its reason.
3. **Set aside what isn't yours to fix**: a product or security trade-off, a change outside the scope of the issue or brief, or one your caller's contract forbids. Leave the code alone and report it. The loop goes on with the rest; whether the caller must stop for it is the caller's rule.
4. **Sort the rest into one fix list before editing anything.** *Local*: one place is wrong, so fix it there. *Rule*: a rule is wrong, so fix it and everything that now contradicts it. *Shape*: one assumption fails in several places, so find every place and fix them together, never only those reported.
5. **Fix the whole list in one commit**, and push it as your caller's contract says to push. **Where the repository's instructions ask for a further check of such a change**, one the caller's final checks don't run, make it before the push: what it finds goes through steps 2 to 4 and into the same commit, unchecked again. One you can't run is set aside as a `DECISION` that holds the merge, which is what lets a PR body name it (the *authored write form* shared rule), with the check and the commit it is owed on, and never holds the loop. A push that is refused ends the loop.

## When it ends

- **Push refused**: say what refused it, and which commit was not pushed. What follows is the caller's rule.
- **Clean**: step 4's list is empty, whatever steps 2 and 3 took out.
- **Only minor**: the round's fixes, any its further check led to included, are all wording, naming or style that changes neither what the code does nor what a reader would decide, whatever their label. Can't tell → not minor. No round confirms them.
- **Out of rounds**: round 3's fixes are pushed, and not reviewed again.

**A restarted session starts the loop again**, from round 1: no record is kept between sessions, and a fresh reviewer reads the same code. Once the PR is open, its body carries the decisions.

These rounds spend no implementation attempt or repair cycle, and none left over buys another round.

## Report

Return this to the caller, and post none of it. **Where the caller's own result is posted on a PR, only what was set aside goes in it**:

- one line: the rounds run and how it ended (`clean`, `only minor`, `out of rounds`, `push refused`, `not reviewed`, or `skipped` and why);
- each commit the loop added, by SHA, with what it fixed;
- each check set aside in step 5, as a `DECISION`, stated as one wherever it is written;
- each finding set aside in step 3, with its file and line: a trade-off, or a fix your caller's contract forbids, as a decision with the question and a recommendation; an out-of-scope change as a follow-up. The run raises each as it raises any other;
- each finding dropped, with its reason, in a line.

Opening the PR and its bot and human reviews follow as they would have anyway: a clean loop is evidence for none of them.
