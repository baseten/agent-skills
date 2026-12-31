# upgrade-npm-dependency — design notes

Companion to `SKILL.md`. That file is the contract; this one holds the reasoning behind its rules, keyed by section. Read a section's note before changing its rules or when applying them to a case the contract doesn't obviously cover. Nothing here overrides the contract.

These rules were derived from upgrading thirteen packages across major versions in one repository. Every rule below exists because its absence cost something on that run.

## The opening line

**Why the file is read again after a compaction (#353, 2026-12-31):** only about the first 5,000 tokens of a skill come back, and this one is longer. `skills/supervise-prs/NOTES.md`, *The opening line and the section order*, has the reasoning and how the size was counted. Room for it came from a shorter pointer to this file and a remark that a version number says little about an unaudited bump, which the description says.

## Why the phase order is load-bearing

The contract fixes research → audit → tests → bump, and the fixed point is that **tests precede the bump**. This is not stylistic sequencing.

A test written after a migration encodes the behaviour the migration produced. If the migration introduced a defect, the test passes and enshrines it. A test written against the prior version, proven green there, then executed unchanged, tests a different proposition: not "the new code does what this test says" but "the new code does what the old code did". Only the second proposition is what an upgrade is claiming.

The empirical case: four packages on that run already carried post-migration tests, all green. Written the other way round, the same four surfaced a customer-facing regression that had passed every existing suite, and a false causal claim in a PR description that no reviewer could have checked. The difference was ordering alone.

One correction to how that ordering was written down, from the same round. Rewriting the worktree paragraph for the adopted-PR case produced "either way that head already carries the bump, so it is never the baseline" — true of an adopted PR's head and false of an ordinary branch cut from the default, which still carries the *current* version and is therefore the baseline until the bump is applied to it. Stated unconditionally it would push a worker into applying the bump before writing the tests, or into cutting a needless second worktree: the phase order broken by a sentence written to protect it. The two cases are now separate bullets, differing in exactly the one way that matters here.

This also explains why the contract forbids editing a failing characterization test. The failure is the signal the phase exists to produce; suppressing it returns the exercise to the post-hoc case it was designed to escape.

The adopted-bump-PR rule added in the [PR #72](https://github.com/baseten/agent-skills/pull/72) round is the same proposition reached from a new direction, and it is worth stating separately because it does not look like a violation. Adopting a bump PR makes its head the upgrade branch, and a worker that then writes its characterization tests in the obvious place — the branch it is working on — has written them against the new version. Every visible step of the phase is performed and the phase's whole claim is gone. So the baseline is named as the adopted PR's merge base at the phase itself, not only implied by "still the old version".

The cherry-pick beside it was written as though it were the rule, and a later round found the cost. It is the mechanism for moving a test commit between two branches — what the adopted-PR case needs and the ordinary case does not, since there the upgrade branch is already the baseline and the test commit is already its ancestor. Stated as an unconditional step it is a no-op that reads as work, which is enough to make a worker cut a second worktree to have something to cherry-pick *from* — the very thing the round before had just forbidden. Both paths are spelled out now, and the invariant is stated as the ordering: proven green on a tree without the bump, run unmodified on one with it.

**On how many adopted PRs a task can have.** Round thirty-two simulated a coupled group end to end and found the contract assuming one per task at five consumers while triage produces one per *candidate* — `npm-upgrade-orchestrator` marks adopted "an automated bump PR for a candidate", and the gate here searches "every one of this task's package names". A group of three can arrive with three. The consumers were all written in the definite article: *the* adopted PR's head is the upgrade branch, *the* adopted PR's head is what moves a target.

The failure that produces is the silent one the whole target machinery exists to prevent. Branch from the framework's bot PR, supersede the companion's, and when the companion's bot advances it in the dispatch gap, that head is not "*the* adopted PR's head" — so the move is never detected, the peer clearance is stale, and the migration proceeds under a model selected for a release nobody is installing.

The fix was not to patch the worktree bullet. The gate already knew the answer — "adopt it, or supersede it and close it with a reference" — so what was missing was **which one is the branch**, plus the two rules that read over all of them rather than over that one: a target moves when *any* adopted PR's head advances, per package; and *every* adopted PR's URL is identity that survives a moved target, so all of them come back in the report and none is closed on a stop. Stated once, at the worktree cases, because that is where the reader first meets the singular.

Round thirty-three then found that rule contradicting itself two sentences later, which is worth recording because the contradiction was invisible to reading and obvious to simulation. The rule ordered the superseded PRs **closed with a reference** at branch setup, and then built on their staying open: a bot does not keep updating a closed PR, so the mechanism the very next sentence depends on — any adopted PR's head advancing moves its package's target — was dead before the stop that was meant to preserve it. The reference was not writable at that point either; it points at this task's PR, which does not exist until the task produces one. So superseding now defers its closure to the end, and only if a PR was produced. The eval written to pin the arity rule had committed to the harmful order in a single answer — close them in (a), have a bot advance one in (b), close nothing in (c) — which is the sharpest possible demonstration that a fixture inherits the ambiguity of the rule it fixes.


## Why viability is gated before research

Each gate item ended a real upgrade before any code was written, and each is minutes of work against hours.

The licence gate is the sharpest: a package that relicensed from permissive to copyleft failed the repository's licence check outright. That is not a migration problem with a technical solution — it is an ownership decision about whether the organisation may ship the code at all, and an agent that migrates first and discovers it second has spent the entire budget on an artifact that cannot merge.

"Work already in flight" is included because it nearly produced a duplicate of a colleague's five-week-old branch covering the same 69 files. Nothing in the dependency's own metadata reveals this; only searching the repository's open work does. That item was written from that case and phrased for it — *any* open PR naming the package — and the review on [PR #72](https://github.com/baseten/agent-skills/pull/72) found the case it therefore swallows: an automated bump PR for the same package is not a duplicate of the work, it *is* the work. The distinction the item now draws is between work this task was sent to do and work someone else already started, which is what the colleague's-branch case was about all along.

## Why a moved target voids the whole triage

The contract's rule is one sentence — a moved target voids that package's triage, and only identity survives — and it reached that form by being wrong six times. The versions are worth recording as **superseded**, because each was defensible under the question it asked, and the questions are the transferable part:

| the question asked | its answer | why it was wrong |
|---|---|---|
| Can the caller's triage be reused at all? | yes, wholesale | ignores that a verdict is a snapshot |
| Can this *fact* change over time? | a licence cannot | the licence had not changed; the *package* had |
| Which *item* of the verdict did it arrive in? | reuse per item | an adopted PR is one item carrying two facts of opposite lifetime — URL and state |
| What is the finding *about*? | a package at a version | right for licence and cooldown, wrong for the two relations |
| What is its *arity*? | per package | peer resolution is a relation over the whole target tuple, not a property of one member |
| Does anything survive besides identity? | the coupled set does | membership is *derived* from peer requirements at the targets, so it moves too |

Only the last question has a stable answer, and it collapsed the taxonomy rather than extending it: **nothing survives but identity.** Five rounds of adding categories ended by deleting them, which is the thing to remember the next time one starts growing a fourth.

Round twenty-nine added a seventh question the six above never asked, and it is the one that decides whether the rule can run at all: **what moves a target?** Nothing had ever answered it. The rule says to compare the current target against the triaged one, and in the branch with no adopted PR nothing supplies the first operand — so both readings are bad. Read as "the latest published release", every task stops the moment its registry publishes anything, which is most days and always for nothing. Read as "the triaged target, by definition", the comparison is a no-op and the rule is silently dead in half its cases. The answer is that **a target moves when an adopted PR's head advances, and only then**; with no adopted PR there is nothing in the task that can move one. That also fixes an ordering claim the rule made and could not keep — "before anything else" cannot precede reading the PR that answers it.

Three smaller decisions from the same round, recorded because each was a judgement rather than a correction. **The return grew a fourth item**, the incompatible tuple, because eval 14 had been grading it for rounds while three prose sites enumerated three — and the tuple is the evidence for the group-wide void, so a caller without it re-resolves peers the stopped task already resolved. **A moved-target stop leaves the adopted PR open**, which needed saying beside the rule that closes an adopted PR for an unsafe upgrade: a stop is not that verdict, the caller re-dispatches, and closing the PR destroys the identity that is the whole of what survives. **Research does not resume a task the gate ended** — it was the last phase still written on the pre-stop rule, and its instruction to re-read and continue produced exactly the outcome the model rule exists to prevent, wearing the appearance of diligence.

One of those rounds carried a lesson that outlives this rule. The reason the in-flight item was ever read from a verdict at all was a *workaround* for an older rule — re-deriving it used to make the agent stop on the adopted bump PR — and that constraint had been removed two rounds before the workaround was. **When a rule is relaxed, the accommodations built on the old version are the next thing to sweep**, and they are harder to spot than restatements, because an accommodation reads as a considered decision rather than as a contradiction.

Three consequences are worth stating on their own, because each is a silent failure rather than a wrong answer:

- **A stale peer clearance passes a check that never ran over the tuple.** Every individual clearance reads as valid while the combination goes unchecked — a companion at v3 demanding framework@3 breaks a framework@2 clearance whose own target never moved.
- **A stale routine-bump clearance picks a wrong route, not a wrong answer.** It is the only cell of the forwarding table with that shape: the route it selects has no viability gate in it, so a patch advancing into a breaking release ships past research, audit and characterization with every check it *does* meet passing.
- **A moved target is a stopping condition, not a repair.** Two decisions built on the old triage belong to the caller: **membership**, because absorbing a new member upgrades a package nobody triaged while proceeding without it splits a coupled group; and **the model**, because selection keys on a failure mode derived from the research, and an agent cannot revise its own assignment. A worker that re-reads the range, sees the release has advanced from a mechanical rename into a silent-failure domain, and proceeds anyway has produced the one migration the selection rule exists to prevent — correctly re-derived and dispatched at the wrong capability. So the re-reading serves the report and the task stops — **on the move itself, not on the set having changed**. Making the stop conditional on a changed membership was the first way it was written, and it leaves the model question unanswered in every case where the set happens to be stable, which is most of them. What the report hands back is four things — of which the load-bearing one, and the reason this paragraph exists, is a **package → current target mapping**, symmetric with the one dispatch supplies and for the same reason: a single figure cannot say which new version belongs to which package, so a caller re-triaging from it attaches a refreshed finding to one member while keeping a stale target for another.

**On the return mapping above** (round twenty-two), the one a stopped task hands back — the failure it prevents is the forward-direction failure of round fifteen recreated on the return path, and it is worth noting that an asymmetry between a call and its return is invisible from either end alone. That symmetric return is the only place in the contract where getting something right is still a stop, and it costs a dispatch round trip in the common case; that is the correct trade, because the failure it prevents is silent and the stop is not.

Two things are never taken from a verdict whatever the target does: work already in flight, and the adopted PR's own state. The second matters because the in-flight search cannot cover it — that search reads *open* work, so a merged adopted PR is invisible to it, and a worker would branch from a stale head and redo an upgrade that already landed.

## Why the published artifact outranks the docs page

A rendered changelog page for one package interleaved an unrelated major's notes with the current release, which would have propagated a false claim about what changed. The published tarball and the installed source cannot drift from the code they describe, because they *are* it.

The stronger form — diffing two published versions' sources — answers behavioural questions prose cannot. Asked whether a matcher library's semantics had moved, the diff showed every existing matcher implementation byte-identical, which settles the question in a way no changelog reading could. Asked whether a local patch was still required, the installed source showed the upstream behaviour unchanged, so the patch stayed.

## Why "checked and cleared" is reported separately

A reviewer reading an audit that lists only findings cannot distinguish a thorough audit that found two things from a cursory one that noticed two things. The cleared list is what makes the finding list trustworthy, and it is cheap to produce because the work was already done.

Round twenty-nine walked that as an axis rather than a preference, and found the general form: **an obligation on the report, stated only at the phase that produces it, is dropped by an agent writing the report from *Report*.** That section reads as an exhaustive list — "state what changed, what was audited and cleared, every behavioural difference and its classification…" — so an agent composing from it has no reason to go looking for requirements stated elsewhere.

Restating those obligations in *Report* is the kind of restatement `CLAUDE.md` says to keep rather than collapse, and the distinction is worth stating precisely because the same file says to prefer collapsing. *Report* is a **decision point**, not a summary: it is where an agent decides what the report contains. A rule needed at two decision points belongs at both and they are changed together.

**The list in *Report* is not closed.** What holds it together is the property stated there — an obligation stated only where it arises goes missing — so a new report obligation is tested against that property and added. From round thirty: an obligation restated there keeps its qualifiers: a base commit without "repeat if the base has moved" and "a handoff result, never a merge-time one" is the false pass the record exists to prevent, wearing the record's name.

From round thirty-one: a docs page diverging from the published artifact is reported at both places research happens — the worker's *Research*, per package, and the orchestrator's triage, which reads every candidate before any worker exists.

## Why shape-based changes get a scanning test rather than a search

An identifier rename is legible to a line-oriented search. A constraint about *shape* — here, that a runtime's methods stopped tolerating being destructured off their receiver — is not, because the offending code varies in layout while remaining semantically identical. A search written from one mental model of the pattern found five instances and missed five more nested one level deeper; a second search, written by the same reasoning, would have missed them again.

The remedy is not a better search. It is to encode the constraint mechanically — a test that walks the tree checking the property directly — so the check does not depend on having imagined every spelling. That the constraint then stays enforced afterwards is a second benefit, not the primary one.

## Why the audit checks multiple manifests

In a workspace, a package can be declared by more than one member. Upgrading the declaration that surfaced first left a second member on the prior major and the resolved tree carrying both, in a state where every check passed. The consuming code was split across the two, so a module the upgrade's own summary claimed to have audited was still running against the old version.

The rule this produced first said to confirm the resolved tree carries one copy afterwards, and that is the wrong reading of the incident. The signal was a *declaration* left behind; the duplicate copy was only how it showed. Reviewed on [PR #72](https://github.com/baseten/agent-skills/pull/72): in a workspace where every audited declaration has moved but an unrelated transitive dependency still requires the old major, the package manager retains both copies and is correct to. A rule demanding one copy calls that valid graph a failed upgrade, and an agent obeying it has exactly two moves — force an override the dependent never accepted, or drag an unrelated package forward — both of which ship more risk than the duplicate they remove.

So the check is on resolution of the audited declarations and their consumers, which is what the incident actually needed, and global deduplication is reserved for packages that must be singletons. That exception is not a hedge: for a registry, a context, or any package holding shared process state, a second copy is a real defect, it is invisible to a declaration-level check, and it is worth naming which kind applies rather than asserting the requirement in the abstract.

## Why mocks are excluded from characterization tests

A hand-built stub is constructed to satisfy the consumer, so it satisfies the pre- and post-upgrade contract simultaneously. It is therefore structurally incapable of detecting a shape change — the exact failure class characterization testing is for.

This is not hypothetical: a defect that blanked every data-driven view in one application survived a full suite of stub-based unit tests and was caught, immediately and on first run, by a test that rendered through the real provider. When the two disagree, the stub is measuring itself.

## Why "assert both directions" is a rule and not advice

An upgrade that tightens a constraint fails loudly. An upgrade that loosens one produces a suite that stays green while the guarantee evaporates. Only the rejection case detects loosening, and it is the case a test author writing from the happy path will not think to add.

Both assertion rules are written for a constraint over an input, and the [PR #72](https://github.com/baseten/agent-skills/pull/72) round found the domains where that has no referent — the non-validation rows of this contract's own *Silent failure modes* table. Layout, source-map alignment and bundle size have no case to reject and often nothing serialized to compare, so a worker applying the two rules literally either writes an assertion that measures nothing or decides the phase is inapplicable and falls back on the green build, which those rows exist to say is not the evidence.

The fix deliberately is not "apply these where they apply". An escape hatch phrased that way is taken by the same author who would have written happy-path-only assertions, and for the same reason. What replaces the rules is stated as an obligation of its own — capture the domain's measurement on the current version, compare it after — so the phase still produces a before/after comparison in every domain, and the only thing that varies is what is measured. The tolerance is fixed before the run for the same reason the contract forbids editing a failing test: a threshold widened to fit the result is that rule broken by another name.

## Why proxies for gates are forbidden

Substituting a cheap approximation for an available gate produced two false passes on a run where the real command was a single invocation away. The approximation — searching a lockfile for a version string — matched an unrelated occurrence in a file of tens of thousands of lines and reported both branches correct. CI then failed on the real check twice.

The generalisation is that a proxy's failure mode is a *false pass*, which is the most expensive kind, and its saving is usually smaller than one CI round trip.

## Why the lockfile is re-resolved against the base, not against the base as it was

A later incident, in a repository running several upgrades at once. One upgrade's branch was cut before a transitive package had been unified to a single version across the lockfile. The branch was not wrong about anything it changed; it simply resolved the *new* entries it introduced — a peer snapshot the upgrade added — against the tree as it stood when the branch was cut, pinning that transitive to the variant the base had since removed. It merged, and the stale resolution came back with it.

What makes this worth a rule rather than a caution is that every signal a worker is taught to trust stayed green. The install succeeded, the characterization tests passed, CI was clean, and the merge had no conflict — a conflict is what would have surfaced it, and there was none, because the two changes touched different entries of the same file. The evidence the rule asks for therefore has to be produced deliberately: re-resolve with the package manager against the base as it is at merge time, and diff for entries the branch introduces at versions the base does not carry.

It also compounds with two rules already here. "Branch from the latest `origin/<default>`" is a statement about the moment of cutting and says nothing about the hours after it, which is exactly the window this defect lives in. And an adopted bump PR is stale by construction — the queue proposed it at some earlier time — so adoption imports this failure mode rather than merely being exposed to it.

Hand-resolving is excluded for the same reason a grep on the lockfile is: it is a proxy for a resolution the package manager is the only authority on, and its failure mode is a false pass.

Round three of that PR then found the rule stated at a decision point this contract does not own. "Re-resolve immediately before merging" is correct about the moment and names an actor that does not exist here: this skill is dispatched to produce a PR and merges nothing, so the earliest it can act is handoff, and the base can go stale again in the hours before a human merges — reproducing the exact defect. That is mechanism 1 in `docs/review-fix-workflow.md`, and it is worth recording that the fix for the incident introduced it: a rule written where the failure was observed rather than where it can be executed reads as correct and is inert.

The resolution is not to weaken the moment but to stop pretending this skill occupies it. It re-resolves before pushing, records the base commit it resolved against in the PR body, and reports the result as a handoff result. That record is what converts "someone must remember to re-check" into a comparison anyone can make later, and it is why the contract forbids describing the handoff check as a merge-time one — a rule's own name attached to weaker evidence is the false pass in its purest form.

## Why absence of output is called out explicitly

Two distinct false positives on one run shared this root: a filter matching only success signals stayed silent through a crash, and an empty check rollup — checks not yet registered — was read as everything passing. In both, nothing was wrong with the observation; the error was treating "no evidence of failure" as "evidence of no failure".

For any watcher, the test is: *if this failed right now, would my filter emit anything?* If not, widen it.

## Why the silent-failure table is enumerated rather than generalised

Each row is a domain where the ordinary evidence of correctness — a green build — is uninformative, and where an agent will otherwise report success in good faith. The rows are not exhaustive, but naming them converts a general caution nobody acts on into a checklist that produces a specific sentence in the report: which check is the real evidence, and that the passing build is not it.

## Research

**Why the source diff carries an invocation when this contract otherwise leaves
mechanism alone.** The rule beside it — that what is invariant is the ordering,
not the mechanism — holds where the mechanism is inferable: how many worktrees a
cherry-pick needs follows from the ordering itself. Streaming one file out of two
published tarballs does not follow from anything, and the naive attempt fails on
mechanics rather than judgment: `npm pack` writes into the working directory and
`--silent` changes only its logging, so a first attempt reads the wrong path and
leaves two tarballs a later `git add` can sweep into the upgrade commit. Codex
found exactly that in the first version of this note, which had warned about the
dirty tree and then not prevented it (round 1 on the PR that added this).

The form given took three review rounds to get right, and each wrong version
looked like it worked, which is why it is recorded here rather than left to
whoever edits it next. Round 1: the note warned about the dirty tree and then
did not prevent it. Round 2 found two more — `cd`-ing into the temporary
directory to pack there discards the project `.npmrc`, which is where a private
registry and its credentials live, so the recipe would silently query the public
registry; and reading `tar` inside a process substitution hides its failure, so
a mistyped path or an unpublished file yields two empty streams and `diff` exits
0, reporting "no change" over nothing compared. That last one is the dangerous
shape for this skill specifically: the whole point of reading published source
is to answer "did this behaviour move?", and the failure answers "no".

What holds this recipe is that it was executed: without `--pack-destination` npm leaves `is-number-6.0.0.tgz` in the tree, and `diff` exits 0 over a member no release published. Run it rather than trusting a grep.

## Task: Node and pnpm (owner's request, 2026-11-22)

**Why Node and pnpm leave this skill for the shared rule:** a runtime or package-manager move is not one package's upgrade. It touches `.nvmrc`, `engines`, `packageManager`, the lockfile's format, CI, hosting and the project's cloud environment, and the phases here would miss most of them. The procedure is `rules/node-and-pnpm-upgrades.md`, and its reasoning is in that rule's notes.
