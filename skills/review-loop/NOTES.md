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

**Why a branch with an open PR is skipped.** From there `supervise-prs` owns the
review rounds and their budget. A second loop pushing fixes to the same head
would spend rounds that budget never sees.

**Why no subagent means no loop, and not a self-review.** The value is a reader
who was not told why the change is right. The implementer's session cannot unread
its own reasoning, so its "clean" would be the least informative result, reported
in the same words as a real one.

## Each round

**Why the reviewer gets no earlier findings.** Given the last list, a reviewer
checks that list. Given only the diff, it reads the new head. The cost is a
dropped finding coming back, which step 2 answers without a second argument.

**Why one list and one commit per round.** One list and one commit lets a
shape finding be seen as one finding before any of its instances is patched,
which is the method `docs/review-fix-workflow.md` argues for. It also gives a
restart something to count.

**Why a decision doesn't stop the loop.** It would be a hold by another name. The
caller already has a route for a `DECISION`, and the finding travels it: core's
Output, then `implement-issue`'s findings or `backlog-orchestrator`'s record, then
`summarize-wave` and the merge gate. The first draft named the finding in core's
Output alone, and this skill's own first round on its own branch found that
neither caller passed it on.

## When it ends

**Why the last round's fixes go unreviewed.** The alternative is to find defects
in the last round and leave them in, which is worse for the people reading next.
The caller's checks and the bot review still run on the fixed head, and the
report says how the loop ended.

**Why a second implementation attempt gets no new rounds.** The count belongs to
the branch, so that failing the checks can't buy three more. The report says
what went unread, and the bot review reads the whole diff.

**Why the limit is fixed.** "Is there anything left to say" is always yes, and
the run whose findings keep coming is the one that would raise its own limit.

**Why the count lives in a commit trailer.** A restarted session has the branch
and may have nothing else. A count kept in the session is one a new session
resets. Findings set aside are not put there: a commit message is public, and one
of them may be a security gap. So a restart can lose them, and says so. A clean round leaves no commit, so a restart after one reviews again,
which costs a round and changes nothing.
