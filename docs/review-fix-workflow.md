# Resolving review rounds on a prose contract

How to settle automated review (Codex, or any diff-scoped reviewer) on this repository in
fewer rounds. `CLAUDE.md` carries the binding rules, the classification and the sweep
checklist among them; this document is the reasoning and the incidents behind them.
`CLAUDE.md`, *Protected rules*, lists what no fix may weaken.

## The problem this addresses

Review rounds on `skills/*/SKILL.md` routinely reach ten or more. The cause is not reviewer
quality and not fix quality — it is that a finding on a prose contract is **not localized**,
while the reviewer reports it as though it were and the fixer patches it as though it were.

Three distinct mechanisms, each already documented in this repository from the round that
discovered it:

**1. Presence in a file is not presence at the decision point.**
The deleted contract checks existed because "two review rounds on this repo were
spent on exactly that — an exception written into a step body that a predicate had already
excluded the thread before reaching, and a `no-action` classification produced by one skill
that the skill between it and its recorder never forwarded." A rule in the wrong clause
reads as correct to a reviewer and to a grep, and is inert when executed.

**2. Restated rules drift, and the fix for one round introduces the next.**
`skills/swarm/NOTES.md`, *Releasing a worker*: "restating it in situ is how
successive versions of it came to disagree about the same worker — every review round the
section has had found one such disagreement, each introduced by the fix for the last." That
sentence is the ten-round phenomenon, diagnosed, in the repository's own words.

**3. A limitation stated only where it was observed leaves every rule written on its
negation standing.** Same file, *Blocked workers*: "those rules do not announce themselves —
this one was two sections away and phrased as a reassurance." A reviewer scoped to the diff
structurally cannot see it.

Mechanisms 1 and 3 are invisible to a diff-scoped reviewer, so they surface one instance at
a time, over successive rounds. Mechanism 2 is actively *created* by local fixing. Together
they guarantee that a fixer optimizing for "the flagged line now reads correctly" generates
the next round.

## Why the round is classified before anything is touched

`CLAUDE.md`, *Classify a finding before fixing it*, carries the classes and what each is
owed. The reasoning is that one of the three classes is invisible to the reviewer reporting
it.

A diff-scoped reviewer cannot report a **shape**: it sees N separate local defects, because
that is genuinely what the diff shows it. Fixing those N leaves the assumption behind them
intact, so round N+1 finds instance N+1 — which is the whole ten-round phenomenon in one
sentence. The class exists to be recognised on the reader's side, since it will never
arrive labelled.

Reviewing this PR produced the demonstration: rounds one, three, four and five were all one
shape — rule text outside the single source — arriving as eleven separately reported
defects across four rounds, two of which were closed by fixes that turned out to be
partial.

## The axis walk, for a shape finding

The method, and the evidence it works, are in `docs/invariant-12-gate-audit.md`: "Seven
Codex review rounds on PR #27 produced thirteen findings, ten of them on the merge path,
and all ten the same shape: an assumption the gate's author could make for
`backlog-orchestrator` that silently does not hold standalone. ... Each round discovered one
more missing supplier reactively. This audit walks the whole gate once instead."

`CLAUDE.md` states the walk. What the audit adds is why each part of it earns its cost:

- **The axis is a rule crossed with its consumers**, because that is the pairing an author
  cannot hold in their head — the gate was written for a world with a validated DAG and a
  wave-wide view, and every assumption that held there failed silently for the consumer
  that had neither.
- **Three answers per cell, not two.** "Supplied by a different mechanism" is the answer
  that keeps the table honest: collapsing it into "supplied" hides the drift risk, and
  collapsing it into "missing" produces busywork.
- **One pass over the whole column** is the entire saving. Ten of that audit's thirteen
  findings were one shape; reactively they were one round each.
- **The table outlives the fix**, which is what makes it a guard rather than a note: it
  tells the next change what it owes — "a new consumer of `auto-merge` owes this table a
  column before it ships."

## The consequence sweep

`CLAUDE.md`, *The consequence sweep*, defines the steps and their scope; this section
gives the reasoning for each. The steps are not repeated here — two copies of a checklist
is how the scopes come apart, which is what this document is about.

1. **Restatements** — the scope is the step's, at the pointer above. The history is the
   reason it is worth reading there rather than assuming it: this document assumed a
   narrower one on its first draft, review caught it, and the replacement wording was
   caught twice more for stating the boundary again in other words. Three rounds on one
   paragraph is the argument for looking it up.
2. **Inbound cross-references** — nothing proves a pointer is still *accurate*. A reference
   surviving a rule change while describing the old rule reads as true and is not.
3. **Negations** — the expensive class. They sit sections away from the change, read as
   reassurances rather than rules, and nothing links them to the limitation they assume
   away. Mechanism 3 above is exactly this.
4. **Decision point** — a rule in the right file and the wrong clause reads as correct to a
   reviewer and to a grep, and is inert when executed.
5. **Chain forwarding** — half of the deleted contract checks existed for this step, and
   the incident behind it says why: a `no-action` classification produced by one skill,
   which the skill sitting between it and its recorder never passed along. Nothing about
   either end looked wrong; the gap was in the middle, where nobody was reading.

**Why collapsing beats reconciling.** Restatement is mechanism 2's fuel, and a rule stated
once cannot disagree with itself — reconciling two copies leaves both, so it buys agreement
today and the next round's finding tomorrow. The repository already settled this for one of
its own rules: `skills/swarm/NOTES.md`, *Releasing a worker*, "Why the releasable test is stated once."

**Which restatements are legitimate.** A rule needed at two decision points is not a
summary. `swarm`'s *Releasing a worker* carries a pointer to the exception beside its "Two
things are never archived" paragraph, because the absolute is read there on its own
(`skills/swarm/NOTES.md`, *Remote worker session arguments*).

**Why the sweep is not widening.** A repair pass is told to make only the corrections it was
given. That forbids picking up a second finding. Making the other documents agree is
finishing the first one, since complete, for a prose contract, means nothing contradicts it.

**Why a recurring shape earns a guard.** A mechanical assertion or an eval scenario is the
only tier that binds without being read, so it is the one thing a later round cannot skip
past. `scripts/eval_reminder.sh` exists at the weaker end of the same idea and stays
advisory on purpose: "it cannot know whether a change needs a scenario, only that nobody
added one."

**Why the provenance matters.** The existing `NOTES.md` entries cite their origin ("Codex
round one on the PR that introduced this section"), and that is what stops a later fixer
re-deriving the alternative an earlier round already rejected. A note without its round
reads as preference rather than as a settled argument.

## Where the rules bind, weakest tier last

1. **`scripts/check_*.py` assertions.** Mechanical, run in CI, bind whether or not anything
   read them. Highest tier available — with one caveat this repository keeps paying for: an
   assertion resting on a natural-language heuristic can be green over the very construction
   it exists to reject, and a green check over a false claim is worse than no check, because
   it stops anyone looking. Each time, the fix was a fixture file pinning what must fire and
   why they run ahead of the checks they defend.
2. **`evals/evals.json` scenarios.** Pin a rule against the model actually applying it.
   Deliberately out of CI — model-graded, non-deterministic, and a required check built on
   them "goes red on sampling noise and teaches everyone to override it." Run on demand,
   comparing against the previous text.
3. **`CLAUDE.md`, reached through two filenames.** The skills are contractually told to
   read it by name (`implement-issue-core`, `resolve-pr-comment`, `create-pr`,
   `merge-stack`, and `backlog-orchestrator` for its resource inventory), and `AGENTS.md`
   points at it for agents whose convention looks for that name instead — Codex among
   them, which matters because Codex is the reviewer deciding whether a round ends.
   **Neither filename is loaded by every entry point**, so this tier reaches an agent only
   where its harness or its contract reads one of the two; it is also unchecked prose that
   no cross-reference check covers, so it is the tier that drifts. Method belongs here;
   anything mechanizable belongs in tier 1. (Codex raised the discoverability half of this
   on round one of the PR that added this document, against the commit before `AGENTS.md`
   landed.)

**Policy is not in this ladder.** `rules/agent-policy.md`, *The policy file*: policy that can authorize merges "is a config file and not prose — never a
`CLAUDE.md` paragraph", because "a `CLAUDE.md` paragraph gets interpreted, and interpretation
must not decide whether a run may merge." Budgets live in
`.claude/agent-policy.json` and their values are stated there only. `CLAUDE.md`
naming a budget number would be mechanism 2 applied to this very workflow.

## Why merged is read from the PR, never from ancestry

This repository squash-merges, so a merged branch's commits are not ancestors of `main`.
`git merge-base --is-ancestor` once called 41 branches live when 6 were.

## Why a pushed branch gets a draft PR at once

Two sessions once wrote the same PR-description rules here in the same week, in different
homes, because one of them had twenty-one files on a pushed branch with no PR. Neither could
see the other, and a third party found the collision while reading a CI event. The two edits
auto-merged clean, since they touched the same file in non-overlapping hunks, so the
repository would have stated one rule twice with nothing flagging it.

## Why an eval needs both arms

A reader given only the new text returns a clean sweep, which is the flattering direction
this fails in and teaches nothing. A reader that has seen `expected_output` or the
assertions is grading its own answer. A baseline committed to the tree would be a second
contract to maintain, which is why both arms come from git.

## Why the protected rules' evals are in a file

They were bare ids in `CLAUDE.md`, over 430 words that every session loaded and only a
reviewer choosing scenarios read, and nothing noticed an id or a home that no longer
existed. `scripts/protected_rules.json` keeps rule 8's ids by condition, as the list did.
`check_protected_rules.py` compares names: a home whose heading stands while its rule is
gone passes it, as it passed the removed cross-reference check (`README.md`, *Checks*). The
homes are in both places because an editor needs them in the list and the script needs them
beside the ids, so the check fails when the two differ.

## Why one fresh read, and what it does not replace

`CLAUDE.md`, *How a rule change is checked*, carries the steps. A rule change here once went
through an author's sweep, a contradiction pass, a blind audit that could repeat, a
two-reader comparison and a pinning round. They overlapped, and the last was stated as
required before merge while it was regularly deferred.

- **Two questions, because there are two ways to miss.** The first compares old with new and
  finds a clause that was lost. The second reads the rest of the repository against the new
  text and finds mechanisms 1 and 3, which a reviewer scoped to the diff cannot see because
  the contradicting text is not in it.
- **The reader is told nothing about the change** because one told what to look for returns
  it confirmed. `NOTES.md`, commit messages and reviews describe past losses, and
  `CLAUDE.md` as it is loaded today can state the very rule an old text lacked. Observed
  2026-12-23: a sub-agent of the built-in `Plan` type reported being given no `CLAUDE.md`,
  git status or session hook text; a general-purpose one is given `CLAUDE.md`
  (`README.md`, *Running the evals*).
- **The first question asks for every row, unranked.** The loss a reader is weakest at is a
  small clause that looks covered elsewhere: asked for a ranking, it files that one under
  minor, where the author passes over it. For a cut, the author's own list of conditions,
  made before editing, catches what the reader never listed.
- **The evals stay.** The same weakness is why the read can't replace them: a clause judged
  covered elsewhere can still make a run following the text act differently, and a scenario
  on that clause is what shows it.
- **One re-check, then stop**, because mechanism 2 has no last round: each fix to a section
  that keeps failing introduces the next finding, and the section is the problem.
- **An unfinished check is held by draft state, not by the merge gate**, on the owner's ruling
  of 2026-12-23. The gate is read by every repository, and it already refuses an explicitly
  held draft, so this repository's own rule is enough. A promotion convention ("mark it ready
  once the check is done") would not hold: the merge path publishes an ordinary draft itself.
  So the owner marks it ready.
- **A ready PR needs the other half**, because no run returns a PR to draft. There the
  re-read comes before the push, as part of verification. Until the push, the finding's
  thread or failed check holds the gate. A re-read that could not run leaves `repair-pr`
  returning `FAILED`, which resolves nothing. It stays owed because the next pass would
  otherwise find the change already on the head and resolve the thread without it.
- **One re-read per later push, never repeated after its own fixes**, on the same ruling.
  Repeating it would rebuild the loop the single re-check ended. It stands in for the evals
  too: the owner chose one re-read over running all the steps again.

## Model choice

The binding constraint on a shape finding is holding the whole corpus — every `SKILL.md`
and `NOTES.md` at once — in view while reasoning about consequences, not the edit itself.

`CLAUDE.md`, *Match the model to the finding class*, carries the rule. Two things make it
worth stating rather than leaving to judgement.

The escalation signal already exists in the repository and is well chosen:
`rules/repair-rounds.md`, *Escalation on evidence*, fires on "a
finding on a locus an earlier repair on this PR already wrote ... the signal that the
previous repair was shallow and the root was never understood." In a prose contract that
signal fires often — it fired three rounds running on the PR that added this document, both
times correctly diagnosing a shallow fix.

And the limits cut both ways. A stronger model cannot find a contradiction in a document it
was not given, so process precedes model. The strongest current models are also
prompt-sensitive in the opposite direction from older ones: prompts written for earlier
models are often *too* prescriptive and reduce quality, which is why the rule asks for the
whole task spec rather than a step list.

## Automating rounds on this repository

The skills here can drive their own repository's PRs, with three known mismatches.

**1. The review budget.** `review-repair-cycles` bounds unattended **pushed repair passes**
per PR — not review rounds. A round that produced questions, acknowledgements or nothing to
repair returns `NO_CODE_CHANGE` and consumes no cycle, so a PR can take many more rounds
than the cap without exceeding it: observed counts of six, six, three and six against a cap
of two exceeded nothing. **Do not raise the key from a round count**; reconcile it against
the cycles actually consumed. Its built-in default is stated in `backlog-orchestrator`'s own
defaults list and not repeated here. Exhaustion degrades safely rather than failing — repairs past the cap return as
deferred-repair `NEEDS_USER` **items** under a `NO_CODE_CHANGE` round, holding that PR's
merge gate and reaching the owner at settle, never as a `NEEDS_USER` outcome for the PR. So
the symptom is a stall that hands you the work, not a crash. This repository raises the key
in `.claude/agent-policy.json`.

That observed round count is the count of a **code reviewer's** rounds on prose, and it is
the measurement `review-docs` exists to make unnecessary rather than a target to budget for:
a reviewer with no oracle does not converge, so a bigger budget buys more rounds and not a
better document. The two bounds are not alternatives and do not reconcile into one — they
bound different loops and fail differently. `review-repair-cycles` bounds this run's repair
passes over review threads, and exhausting it yields deferred-repair `NEEDS_USER` items that
hold the PR's merge gate. `review-docs` bounds its own review rounds at two, and exhausting
them yields a decline that posts nothing and hands the residue to the author. Raising the
former buys nothing against the latter, and neither one is the other's ceiling.

**2. `resolve-pr-comment` is line-local by contract.** Its gather step reads "the referenced
files at the relevant lines to understand what each comment is asking for." For a code
review that is the correct scope; for a prose contract it is the shape that manufactures the
next round, and no budget increase touches it, because the limit is what the pass reads.
`CLAUDE.md`'s completion criterion is the counterweight, and the skill is contractually
told to read `CLAUDE.md` — though a criterion restated in the invocation is one the callee
cannot fail to load, which is the argument for belt and braces here.

**3. `auto-merge` is enabled here, so the gate is reachable.** For a documentation PR the
exposure is not a stalled run. It is the opposite: a fix that is right where it was made,
green on every check, merging while some other file still says the old thing — because no
deterministic check reads for meaning, and the evals that could are out of CI. `CLAUDE.md` states when to narrow the key for a run; what makes narrowing the only
available lever is the asymmetry the grant is built on — an invocation can close the gate
but never open it, because the repository's opt-in is the sole route to a merge.

**Why the self-editing case has no guard to rely on.** An orchestrated run told to change
the very `SKILL.md` it is following rewrites its own instructions mid-flight, and nothing in
the contracts prevents it — the config file is read
once at preflight and never re-read precisely so a worker's write cannot change the running
policy, but nothing extends that protection to the contract text itself. `CLAUDE.md` carries
the rule this reasoning supports.
