# Notes — read-less

Reasoning for `rules/read-less.md`. Deliberately *not* bundled into each skill:
the audience is a person editing the rule, who has this checkout.

**Why this rule exists (#403, from the measurements on #394):** whatever a session reads stays in its context and is read again on every later call. Several of the sampled workers opened by printing files of 1,000 to 2,500 lines in full, and in most workers more than half of the tool output came from results over 20,000 characters. 7 of the 15 workers in one sample compacted at least once.

**Why it is this short, header included:** its point is a smaller context, and every word is paid once per skill that carries it. So it leaves out the paragraph the other rules open with, and its reasons are here. Keep it under about 150 words: a case one skill meets belongs in that skill.

**Why the last two bullets are part of the rule and not a note beside it:** both are where saving context does harm. A skill or a diff under review read in part gives a confident wrong answer. A log cut before its result was seen reads as a pass, the failure the *absence is not a verdict* shared rule describes. The pipe is named because it is the usual way to cut output: without `pipefail`, `<check> | tail` exits 0 whatever the check did. So does `<check> > file; tail file`.

**Why the survey is of code:** a supervising run makes its own reads of PRs and issues, and never dispatches an agent to make one (the *watch and read* shared rule, *Reading on a change signal*). That rule also says when a log or a diff is worth opening at all; this one says how much of it to read then.

**What the fresh read corrected (2026-12-26, #403):** the first text sent output to "a file", and one left in the checkout makes a worker's tree dirty or gets swept into a commit. It listed too little to read whole, leaving a long instructions file or shared rule to be searched. And it called any check unread whose exit status the reader had not seen, which a worker's gate record never shows. Limiting that to checks the session runs itself, and naming what must be read of one, dropped CI's logs and made an outage's every failure owed a read. So the last bullet went back to the issue's own, simpler test: whether the output was cut before its result was seen. The summary is named because a run that skipped its suite, or a filter that matched no test, exits 0 with no failure to find.

**Why the file is uniquely named, and the subagent messages no session (branch review, 2026-12-26, #403):** `swarm`'s subagent workers share one container and are given the same words, so two of them writing `test.log` in one temporary directory would read each other's results. And a subagent holds its parent's send tool and the platform's instruction to message the session that created it, so an orchestrator could take a survey's message for the worker's report (`swarm/NOTES.md`, *Countermanding the worker's ambient supervision posture*, #379).

**Why "a rule or skill":** the bullets are pasted into the prompts of workers whose own skill says what to read, such as every version in an upgrade's range, and a prompt can override a skill.

**What it leaves to other rules:** a subagent's conclusion is a claim like any other, so whatever is posted from it needs a read first (the *establish, do not assume* shared rule).

**Why paging stops at "nothing is absent" (branch review, #403):** "to the last page" alone would page a whole history to learn the newest run's result, against *watch and read*'s cheapest read. Only a claim that something isn't there needs every page.

**Where the pointers sit:** in the first few thousand tokens of `implement-issue-core`, `repair-pr` and `supervise-prs`, because only about the first 5,000 tokens of a skill come back by themselves after a compaction. Why `swarm` pastes the bullets instead is in `skills/swarm/NOTES.md`, *Countermanding the worker's ambient supervision posture*.
