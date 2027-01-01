# Agent Skills

Claude Code skills for the whole life of a change: planning a feature into
issues, implementing them in parallel, opening and supervising the pull
requests, repairing what CI and review find, and settling and merging what's
done. Alongside them sit the shared rules every skill applies, and a short set
of general rules for every session.

They're generic on purpose. Nothing here knows which company you work for or how
you write. That comes from layers you put on top.

## A note on how the skills read

The `SKILL.md` files are dense on purpose. A plain-English rewrite of the
densest section made the models no better across all 21 eval scenarios:
identical on Sonnet, worse to indistinguishable on Haiku
([#51](https://github.com/baseten/agent-skills/issues/51)). So the skills are
written for their actual reader, and people get their own way in: each skill's
`NOTES.md` explains the reasoning behind its rules, and
`skills/backlog-orchestrator/README.md` has a plain-language overview and a
glossary of the coined terms.

## How the layers fit

Every team needs its own facts (which repositories, which tracker, what the base
branch is called, how to trigger the review bot), and every person needs their
own voice. The obvious fix is to fork the generic skills and add them. I tried
that, and every fork drifted: the stale copy is what got installed, so the stale
copy is what ran.

So the skills come in three layers, each shipped as its own plugin:

1. **This repository, the `agent-skills` plugin.** The process, and the rules
   that govern it. Nothing company-specific or personal goes in (*Personal
   skills stay out*; `CLAUDE.md`, *Name nothing*, says which names may), and
   `scripts/check_no_machine_paths.py` rejects machine paths.
2. **A company layer.** Thin skills that each extend a generic one and carry
   only the company's facts, plus any company-only tools. A layer skill declares
   `metadata.extends: <generic skill>` in its frontmatter and invokes the
   generic skill with its settings as arguments. It can also declare which
   repositories it is for (below). Its plugin declares a dependency on
   `agent-skills@baseten`.
3. **A personal layer.** Voice, style guides and identity values such as
   accounts and a branch prefix, printed into the session's context by a
   plugin's SessionStart hook. It's data, not a third wrapper skill: a company
   layer that writes prose uses whichever guide the session's instructions name,
   so anyone can plug in their own.

Two things keep a session on the layer you meant. The general rules tell it to
prefer a skill that extends another over the one it extends. And a generic skill
that starts a run hands the run to an installed layer over it, unless that layer
is what invoked it (`rules/run-start.md`).

A plugin enabled on an account reaches every repository that account works in, so
a company layer should say which ones it is for:

```yaml
metadata:
  extends: conductor
  applies-to: acme/* acme-labs/site
```

`applies-to` takes space-separated patterns, each `owner/*` or `owner/repo`, in
any case. On any other repository the generic skill runs as itself, unless you
started the layer yourself. A skill that starts a run also prints a line naming
the layer it skipped. A layer without `applies-to` is used everywhere.

The general rules are `global-instructions.md`. The plugin's SessionStart hook
prints them under **General rules (agent-skills plugin)** at every session
start, including resume, `/clear` and compaction. A second hook runs only after a
compaction and tells the session to read its running skills again in full, since
only the first part of each comes back; an install without the plugin has only what
a skill says itself, as the longest ones do. The first
prints nothing when the user's `CLAUDE.md`
(`$CLAUDE_CONFIG_DIR/CLAUDE.md`, else `~/.claude/CLAUDE.md`)
already holds a block opening `<!-- agent-skills:begin`, so a machine that
writes the rules there reads them once.

## Install as a plugin

The plugin is `agent-skills`, from the `baseten` marketplace that
`.claude-plugin/marketplace.json` declares. (Claude Code reserves `agent-skills`
as a marketplace name for Anthropic's own.)

### On claude.ai

This is the route to use. A plugin enabled on a claude.ai account reaches every
session signed in to that account: Claude Code on the web, a self-hosted runner
and the local CLI alike. That includes a cloud session another session creates,
which is how `conductor`, `backlog-orchestrator` and `swarm` start their runs and
workers.

1. On claude.ai, open **Customize > Plugins**, choose **Add > Add marketplace**
   and enter `baseten/agent-skills`.
2. Enable `agent-skills`, and any layer plugins you use, from the same page.
3. Update Claude Code to v2.1.275 or later, the release that syncs account
   plugins into terminal sessions.
4. Start a new session. Plugins sync when a session starts; an open session says
   so and picks them up with `/reload-plugins`.

To keep a machine out of the sync, set `syncClaudeAiPlugins` (and
`syncClaudeAiSkills`, for skills uploaded to the account) to `false` in its user
settings.

### From the CLI

Where claude.ai isn't an option, such as a machine signed in with an API key:

```bash
claude plugin marketplace add baseten/agent-skills
claude plugin install agent-skills@baseten --scope user
```

To update later, run `claude plugin marketplace update baseten`, then `claude
plugin update agent-skills`.

### Gotchas

- **One route per machine.** Don't CLI-install a plugin you've also enabled on
  claude.ai, or a session gets two of it. A copied skill beside the plugin is
  the same problem: it loads too and wins the bare name, so a stale copy runs in
  place of the plugin. To move a machine off copies, delete them, and
  `~/.claude/.agent-skills-install` with them, since the version line falls back
  to that stamp. `AGENT_SKILLS_SKILLS=0 bash bootstrap.sh` names any it finds.
- **Remove the old setup-script install.** A cloud environment set up before
  December 2026 may install the plugin in its setup script and set
  `syncClaudeAiPlugins` to `false`, because created sessions used to get no
  claude.ai plugins. Delete that block: it keeps every claude.ai plugin out of
  the environment.
- **Old uploads shadow the plugin.** A skill zip-uploaded to claude.ai under the
  same name as a plugin's skill wins over it. Delete the upload.
- **A synced plugin doesn't meet a CLI-installed plugin's dependency.** A
  CLI-installed layer beside a claude.ai-synced `agent-skills` doesn't load.
  Install both the same way.

The skills name each other bare, which resolves to the plugin's skill wherever
nothing else holds the name. The general rules say a bare name and
`agent-skills:<name>` are the same skill.

### What the plugin installs

**The marketplace installs the `release` branch, never `main`.** A plugin
installs the repository as committed, and `main` commits neither each skill's
`references/` nor its `.source` stamp. On every push to `main` that passes its
checks, `.github/workflows/release.yml` rebuilds `release` with
`scripts/build_plugin_release.sh`, which generates both, stamps the `main`
commit the build came from so the version line names a revision of this
repository, and force-pushes. Nobody edits `release`. Its plugin version is the
release commit, so every build is an update.

To see which revision a session loaded, read its version line: every skill that
starts a run opens with `running <skill> @ <commit> (<date>)`, read from that
`.source` (`rules/run-start.md`). On disk, a synced plugin lives under `<config
dir>/plugins/synced/` and a CLI install under `<config
dir>/plugins/cache/baseten/agent-skills/`.

### Other routes

`bootstrap.sh` predates the plugin and is no longer the way to install the
skills. It doesn't install `agents/`, so `review-loop` uses a general-purpose
reviewer there. It stays for three things:

- a cloud environment's setup script where the plugin isn't available;
- the managed rules block it writes into `~/.claude/CLAUDE.md`
  (`AGENT_SKILLS_SKILLS=0` writes only that);
- the one thing the plugin can't do: provisioning a second GitHub MCP server
  that reads cross-repository issue dependencies and Projects v2 in a cloud
  session (`AGENT_SKILLS_GH_MCP=1`).

[`docs/other-install-routes.md`](docs/other-install-routes.md) covers all three,
and Codex.

## Permissions

This repository ships no permission rules. It used to merge a `permissions.json`
allowlist into `~/.claude/settings.json`, and stopped on 2026-11-25. Auto mode
is where these skills run. In the CLI, claude.ai connector tools are named
`mcp__claude_ai_<Name>__<tool>`, so the file's connector entries never matched
there, and in cloud sessions those tools follow the connector's own settings on
claude.ai.

`bootstrap.sh` removes, once, the entries an earlier run recorded in
`~/.claude/.agent-skills-permissions.json`, and keeps anything added by hand.
The evidence, and the way back if a worker stalls on a prompt, are in
`skills/swarm/NOTES.md`, *Blocked workers*.

This repository's own `.claude/settings.json` applies to sessions started here. It
denies connectors whose tools are named by an id (`mcp__*-*-*-*-*__*`), as cloud
sessions name them: they were about 30% of a created session's start. Work here uses
`gh`. It also sets the auto-compact window to 400,000 tokens, since a self-hosted
session otherwise uses 1M. The figures are in `skills/swarm/NOTES.md`, *What a worker
loads at start*.

## The skills

Each skill's `SKILL.md` description says when to use it. This is the map.

**Implementing and shipping**

- `implement-issue`: one tracked issue, or a branch with no PR, from
  implementation through supervision to settle and merge.
- `implement-issue-core`: internal. Implements exactly one issue to a durable
  remote PR; invoked only by `implement-issue`, `backlog-orchestrator` or a
  `swarm` worker.
- `ship-branch`: the findable name for taking already-committed work through
  `implement-issue`'s supervised path.
- `create-pr`: opens a correctly linked PR, keeps stack bases and `Depends on:`,
  and triggers the repository's review automation.
- `supervise-prs`: watches a set of open PRs until each is finished, routing
  feedback and dispatching bounded repairs. Never merges.
- `repair-pr`: one bounded repair pass on a PR, for a CI failure, a review round
  or a settle-time finding.
- `resolve-pr-comment`: addresses one review thread under the repository's
  review workflow.
- `swarm`: fans independent tasks out to parallel isolated workers and
  supervises them, including everything a remote worker session needs.

**Reviewing**

- `review-loop`: reviews a branch before its PR exists and fixes what it finds,
  in at most three rounds. `implement-issue-core` runs it, and so does
  `implement-issue` on a branch it takes over, unless told `review-loop: off`
  or to add nothing to the branch.
- `review-pr`: drafts a review of someone else's PR as one unsubmitted pending
  review for the owner to edit and submit.
- `review-docs`: checks a PR's documentation against the codebase, in a review
  that ends by contract after one pass and one re-check.
- `review-skill`: reviews a change to a prose contract by what it makes a reader
  decide, against the scenarios that pin it.

**Planning and coordinating**

- `conductor`: the owner's daily view across repositories. Which epics run, in
  what order, dispatching and checking on every run.
- `owner-channel`: how a conductor puts a decision, a draft or a step to its
  owner and takes the answer back. Chat by default, or a private work queue page
  or an owner inbox where one is named.
- `write-spec`: turns a brief into one spec document and returns its link.
- `plan-feature`: plans a parent issue, epic or brief into PR-sized child
  issues, each a full spec.
- `validate-backlog`: validates a bounded issue DAG before anything runs on it.
- `normalize-github-dependencies`: converts dependencies described in issue text
  into GitHub's native blocked-by links.
- `backlog-orchestrator`: runs a validated issue set as parallel waves of
  workers, supervising every PR it opens.
- `walk-owner-steps`: walks the owner through a `[Manual]` issue one command
  at a time, judging each pasted output.

**Settling and merging**

- `settle-and-merge`: the closing sequence over a set of PRs. Summary,
  decisions, ranking, then the merge gate.
- `summarize-wave`: a plain-language account of what a settled wave did, and
  what a person still has to handle.
- `settle-outstanding-decisions`: walks the owner through the decisions only
  they can make, one at a time, and records each.
- `plan-merge-order`: ranks a settled wave's open PRs by how much each unblocks.
  Read-only.
- `merge-stack`: merges one PR or a stack and restacks the descendants.

**Dependency upgrades**

- `upgrade-npm-dependency`: upgrades one package or coupled group, proven by
  characterization tests written before the bump.
- `npm-upgrade-orchestrator`: triages a batch of upgrades and
  dispatches them through `swarm`, merging only where the repository opted in.

[`docs/orchestration-overview.md`](docs/orchestration-overview.md) explains how
the orchestration skills behave once started: runtimes, autonomy, per-repository
policy, recovery, PR supervision and settled waves.

## Shared rules

`rules/` holds each rule more than one skill applies. A rule isn't a skill:
nobody invokes it, and it has no `SKILL.md`.

- `absence-is-not-a-verdict.md`: a query that returned nothing is evidence about
  the query, not a clean result.
- `establish-do-not-assume.md`: a claim or an assumption is checkable, not
  evidence, and holds only as of when it was read.
- `prose-review-round-budget.md`: a prose review ends on a fixed budget, one
  pass and one re-check.
- `a-passing-test-is-not-a-verified-fix.md`: what defeats "make the test fail
  first".
- `authored-write-form.md`: the shape of any write an agent authors on a forge,
  and when a PR body may change.
- `posting-identity.md`: which author a forge or tracker write carries,
  established by reading one back.
- `agent-policy.md`: the contract of `.claude/agent-policy.json`, including what
  `auto-merge` grants.
- `review-feedback.md`: what a run may auto-fix, and which threads it must leave
  to a person.
- `draft-state.md`: when a run may promote a draft PR, and what an explicitly
  held draft is.
- `repair-rounds.md`: repair escalation and budgets, from the dispatching side.
- `mechanical-pushes.md`: which pushes are mechanical and do not re-trigger
  review.
- `review-trigger.md`: what an automated review trigger is, and the only review
  action a run takes.
- `ci-and-review-verdicts.md`: what makes CI green and a review clean, and
  when a review still counts after a push.
- `final-checks.md`: which checks run before a PR opens, on which toolchain, and
  what a broken environment does to them.
- `read-less.md`: how much code and command output to read, and what is still
  read whole.
- `ci-attribution.md`: whether a red check is the PR's own failure.
- `watch-and-read.md`: when a supervising run arms its watch and reads.
- `platform-pr-posture.md`: how a supervising skill overrides the platform's
  drive-to-green posture.
- `wake-budget.md`: the bounded check-ins a run with nothing in flight arms.
- `manual-step-issues.md`: how owner steps are filed as `[Manual]` issues.
- `conductor-exchange.md`: a run's side of a conductor's coordination, and the
  session vocabulary.
- `operator-output.md`: what an orchestration run writes to the owner, and in
  what order.
- `session-messages.md`: when one session messages another, and what goes unsent.
- `run-start.md`: the layer hand-off and the version line every run opens with.
- `linear-mechanics.md`: how reads and writes to Linear actually behave.
- `node-and-pnpm-upgrades.md`: moving a project to a new Node or pnpm version.
- `field-feedback.md`: how a long-running run reports, once at wrap-up, what in
  its own contract didn't work.

An installed skill can't read `../../rules/`, and a rule kept inside one skill
would make that skill a dependency of every other. So
`scripts/refresh_shared_rules.sh` copies each rule into
`skills/<name>/references/` for every skill that applies it, at install or
release time. The copies are gitignored and never committed to `main`, and
`scripts/check_shared_rules.py` fails the build when one diverges from its
source or a skill cites a rule it doesn't carry.

A rule's reasoning lives beside it as `rules/<name>-notes.md` and isn't bundled,
because its reader is someone editing the rule, who has this checkout.
[`docs/shared-rules.md`](docs/shared-rules.md) has the longer description of
each rule and how they came to be extracted.

## Repository layout

```
skills/                 every directory with a SKILL.md ships
skills/*/references/    generated from rules/ (gitignored)
rules/                  shared rules, each with its -notes.md
global-instructions.md  the general rules the SessionStart hook prints
agents/                 the plugin's sub-agents: `branch-reviewer`, for `review-loop`
hooks/                  the plugin's SessionStart hooks
.claude-plugin/         the plugin manifest and the `baseten` marketplace
schemas/                the agent-policy.json schema
CLAUDE.md               how to change a skill, and what a complete fix means here
AGENTS.md               pointer to CLAUDE.md, for agents that look for it
docs/                   audits, workflows and reference that outlive one PR
scripts/                repository checks (run in CI, runnable locally)
bootstrap.sh            the setup-script installer (docs/other-install-routes.md)
.github/workflows/      checks, and the release build
.claude/                this repository's own policy, skills and eval agents
```

Adding a skill needs no change to the plugin manifest or `bootstrap.sh`. Create
a directory under `skills/` with a `SKILL.md` in it, and the next release build
ships it.

### Personal skills stay out

This repository is public, so it holds general engineering workflow skills and
nothing personal. Skills that depend on someone's writing samples, voice guide
or internal material live in a private repository, and reach sessions as a
plugin of their own enabled on a claude.ai account.

`check_no_machine_paths.py` enforces this. A skill referencing a path like
`~/Documents/...` or `/Users/someone/...` fails the build, because it can't work
in a cloud session and fails silently there: `` !`cat <missing path>` `` injects
an empty string, so the skill loads with its guidance gone and says nothing.
Paths under `~/.claude` or `$HOME/.codex` are fine, since those exist wherever
the agent runs. `test_no_machine_paths.py` holds the forms it must and mustn't
reject, and asserts the rejections come from the detector, not the harness.

## Changing the skills

The `SKILL.md` files are prose contracts executed by models, and they
cross-reference each other, so a finding on one is rarely local to where it was
reported. **`CLAUDE.md` carries the binding rules** for changing them: how to
classify a review round's findings, the consequence sweep, and when a change
owes a guard. Read them there. A summary here is exactly where a condition gets
dropped. `AGENTS.md` points at the same file.

[`docs/review-fix-workflow.md`](docs/review-fix-workflow.md) is the reasoning,
with the evidence from this repository's history, and
[`docs/invariant-12-gate-audit.md`](docs/invariant-12-gate-audit.md) is the
worked example of walking a whole axis at once. Running these skills against
this repository has three known mismatches, which `CLAUDE.md`, *Using this
repository's own automation on this repository*, names.

## Checks

`.github/workflows/checks.yml` runs on every pull request. Everything in it is
deterministic (no model calls, no API key, no cost), and every check runs
locally:

```bash
bash scripts/refresh_shared_rules.sh                  # generate references/ first; they are not committed
python3 scripts/check_skills.py
python3 scripts/check_protected_rules.py             # every protected rule's home and pinning eval exists
python3 scripts/test_check_protected_rules.py        # and each of its guards can actually fail
python3 scripts/check_shared_rules.py                # bundled rules match rules/, and no skill cites one it lacks
python3 scripts/test_shared_rules.py                  # and each of those guards can actually fail
python3 scripts/check_no_machine_paths.py             # no skill depends on one machine's filesystem
python3 scripts/test_no_machine_paths.py              # and that detector can actually fail
python3 scripts/check_word_budgets.py --report       # no contract outgrows its budget; --report adds runtime load
python3 scripts/test_check_word_budgets.py            # and each of its guards can actually fail
python3 scripts/report_startup_load.py                # what a session holds after loading each skill; information only
python3 scripts/test_report_startup_load.py           # and its declaration guards
python3 scripts/test_run_evals.py                    # the eval runner's own tests
bash skills/swarm/scripts/test-checkpoint-capture.sh
python3 -I scripts/test_work_queue_prdata.py          # owner-channel's work-queue scripts, against a stubbed gh
bash scripts/test_bootstrap_stamp.sh                  # bootstrap.sh's install stamp, against a scratch HOME
bash scripts/test_bootstrap_instructions.sh          # bootstrap.sh's managed block in ~/.claude/CLAUDE.md
bash scripts/test_session_instructions.sh            # the plugin's SessionStart hook
shellcheck --severity=warning bootstrap.sh skills/*/scripts/*.sh scripts/test_bootstrap_stamp.sh scripts/test_bootstrap_instructions.sh scripts/build_plugin_release.sh hooks/*.sh scripts/test_session_instructions.sh
bash scripts/eval_reminder.sh origin/main             # advisory, never fails
```

The model-graded scenarios under `skills/*/evals/` stay out of CI. Their results
vary between runs, and a required check that goes red on noise teaches people to
override red checks. Every push would cost money. And a round compares two texts,
so it gives something to judge rather than a pass or a fail. Two things together
would reopen this: a cheap subset that doesn't block, such as only the changed
skill's scenarios posted as a comment, and somebody willing to pay for it.

`check_skills.py` catches what's decidable from the text: frontmatter that
disagrees with its directory, an `evals.json` that no longer parses, has
duplicate ids or names a companion that isn't a skill, and
`schemas/agent-policy.schema.json` drifting from the skills that read its keys.

`check_protected_rules.py` reads `scripts/protected_rules.json`, which lists each
of `CLAUDE.md`'s protected rules with its homes and the evals that pin it. It
fails on a home whose file or heading is gone, on an eval id that doesn't exist,
and where that file and `CLAUDE.md` name different homes. It checks names, not
what a home says, and claims no more: a home gutted under its heading passes, as
happened with the removed check below. `--touched origin/main` prints the ids for the homes a change
touches.

`check_word_budgets.py` holds each contract to a word budget in
`scripts/word_budgets.json`: every `SKILL.md`, every contract file beside one
(`swarm`'s `runtime-remote.md`, but not `NOTES.md` or `README.md`), every file
in a skill's `schemas/` directory (`backlog-orchestrator`'s
`checkpoint-output.md`), and every rule in `rules/`. Contracts grow by
accretion, and a long one is what a compaction summarises worst
([#157](https://github.com/baseten/agent-skills/issues/157)). The budgets
started at each file's size and work as a ratchet: a file over its budget fails,
a file with no entry fails, and so does a budget more than 2% above its file's
count. So a budget can't be padded ahead of growth, and a cut stays red until
`--tighten` records it. Each entry's target (3,000 words for a leaf skill, 8,000
for an orchestrator, 1,500 for a rule or a file beside a `SKILL.md`) is
reported, not enforced, and so is `--report`'s runtime load: a skill's
`SKILL.md`, the files beside it and the references it bundles. A word count is a
token count, not a reading, which is why this check is allowed where the ones
below weren't. `CLAUDE.md`, *Checks*, governs raising a budget.

Four checks that read the contracts' prose were removed. What they actually
verified is recorded here so nobody rebuilds them:

- `check_contract_placement.py` held 247 assertions, 205 of them a single
  `"phrase" in file`. That pins the sentence, not the rule: it fails on a
  rewording that improves the contract and passes on one that breaks it. Its two
  duplicate-rule assertions looked like the exception, since a rule stated twice
  merges clean with no conflict marker, and that has happened here. But
  appending a *paraphrase* of the rule to a second contract passed, so they only
  caught the copy-paste case a reader would notice anyway.
- `check_rule_locality.py` asserted `CLAUDE.md`'s claim about itself, that its
  pointer files never restate a rule. It matched verbatim phrases, so
  paraphrasing a rule into `README.md` passed while the duplication stayed.
- `check_skills.py`'s cross-reference half confirmed that a `` `skill`,
  *Section* `` pointer named a heading that exists. Gutting a section but
  keeping its heading left nineteen pointers resolving to nothing and the check
  green, and a reference in a near-miss form was never examined. It verified
  names, not links.

Each was a string matcher aimed at meaning: evadable by rewording, tripped by
innocent overlap, and blind to any phrasing its author didn't anticipate. What
remains in CI reads **tokens**, such as a frontmatter name against its directory
or an `evals.json` that parses, because a token can't be paraphrased and still
be itself. Whether the prose *means* the right thing is answered by reading it,
and by the eval corpus (`CLAUDE.md`, on comparing two readings of a change that
shouldn't alter meaning).

## Running the evals

`CLAUDE.md` states the method: two arms, the same assertions, and the
information in the disagreement. `scripts/run_evals.py` does the deterministic
half of it, so the method no longer depends on whoever remembers it:

```bash
python3 scripts/run_evals.py prepare --skill <name> --base origin/main
# dispatch one eval-reader agent per packet.json; save its reply to answer.md beside it
# dispatch one eval-grader agent over the answers; save its reply into each grading.json
python3 scripts/run_evals.py score --round <dir>
# run a scenario whose arms disagree once more on both arms before acting on it
```

`prepare` materialises both arms from git into a scratch directory outside the
tree, and splits each scenario in two: `packet.json` for a reader, with the
prompt and the contract path, and `key.json` for a grader, with
`expected_output` and the assertions. The split is the point, because a reader
that has seen either is grading its own answer. `name` is withheld too, because
a scenario name telegraphs its verdict in three words.

**Readers and graders are two agents in `.claude/agents/`, not general-purpose
ones.** `eval-reader` and `eval-grader` run on Haiku with only the Read tool and
set `omitClaudeMd`, which keeps this repository's `CLAUDE.md` out of a
sub-agent. A reader that has read `CLAUDE.md` holds rules its arm's contract may
not state. Measured in one session with many connectors, `eval-reader` cost
4,310 tokens to start and a general-purpose agent on Haiku cost 126,851. Asked
what it held, the reader reported no `CLAUDE.md`, skill list, connector
instructions or git status. An organization's own instructions still reach it.

A later session split that cost, using temporary definitions that differ only in
what they load, each on Haiku and asked for one word:

| sub-agent loads | tokens to start |
| --- | --- |
| everything | 121,102 (mean of two runs, 16 apart) |
| everything but MCP tools | 37,344 (mean of two) |
| everything but the Skill tool | 110,122 |
| neither | 26,371 |
| only Read | 15,422 |
| only Read, without `CLAUDE.md` | 3,929 |

So MCP tools were about 69% of the start cost there, the Skill tool 9% and this
repository's `CLAUDE.md`, then about 11,500 tokens, another 9%. The shares move with
the account's connectors. `skills/swarm/SKILL.md`, *Runtime*, says how a
worker's load is limited. What one connector costs went unmeasured: that cloud
session named the connectors' tools by an id rather than the product, so an
entry naming `mcp__github` or `mcp__Linear` had no tool there to match.

Give `eval-reader` the absolute path of one `packet.json` and nothing else. The
packet lists its contract files, because Read can't list a directory. Give
`eval-grader` the absolute paths of each `key.json` and its answer. It replies
with a JSON array, and each element is saved as the `grading.json` beside its
key. `prepare`'s paths name the arm, so for a blind grading copy each pair to a
neutral path first.

Both are found by a session whose checkout has them when it starts, so start a
new session after adding or changing one. A definition added to
`.claude/agents/` during a cloud session wasn't found at once, on the next turn or
ten minutes later (2026-12-24, Claude Code 2.1.357).

**A skill that cites another's rules as its own names it in `"companions"`** at
the top of its `evals.json`. `backlog-orchestrator` and
`npm-upgrade-orchestrator` name `swarm`, which holds the worker
mechanics both apply. `prepare` puts each companion's `SKILL.md` and `NOTES.md`
into both arms' contract directories as `<companion>-SKILL.md` and
`<companion>-NOTES.md`, each from that arm's own revision, and the reader's
packet says they're part of the contract. Side files join the same way, for the
skill and each companion, because an install carries the whole skill directory:
any other top-level `.md` beside a `SKILL.md` (such as `swarm`'s
`runtime-remote.md`, which a tier-2 run reads), and every file in a `schemas/`
directory beside it, kept at `schemas/<name>` so the contract's citation
resolves. That's what lets a rule move between skills and still be compared.
Without it, the new arm reads a pointer to a rule it was never given, and a
behaviour-preserving move scores as a deletion.

It also means a pointer to a side file can never fail a default round, since the
reader already holds the side file as contract. `prepare --lazy-side-files`
tests the pointer instead: the side files stay in the contract directory, but
the reader is told to read `SKILL.md` first, open a side file only where the
text sends it, and name each one it opened with the line that sent it.
`key.json` lists the arm's side files for the grader. Use it for any change that
moves text into a side file or edits a pointer to one.

`prepare --batch N` puts up to N scenarios into one reader packet per arm
(`<arm>/batch-XX/packet.json`), so a reader reads the contract once rather than
once per scenario. It answers each under `## eval <id>`, as a whole answer that
repeats anything the contract asks for at the end of one, the grader grades that
section into the scenario's own `grading.json`, and `score` reads them as
before. Both arms are batched alike, so whatever one prompt does to the reading
of the next, it does to both.

`prepare --ids` narrows a round to the named scenarios. It is how a review runs
only the scenarios a change can move rather than the whole corpus (`review-skill`,
*Which scenarios to run*).

**Writing a scenario.** An expected answer states what it requires and never
restates what it rejects. An assertion that grades something the contract
doesn't say means the contract is short, not the eval.

`score` reports each arm's pass rate, then the disagreements, which are the only
part that carries information. An ungraded scenario is marked ungraded, never
counted either way.

**The model calls aren't in here.** The repository has no API key, and *Checks*
above says why model-graded work stays out of CI, so dispatching readers is up
to the caller, person or agent. **A skill new in this branch has no old arm**,
and `prepare` says so: its scores are a baseline for the next round, not a
result. **A skill renamed in this branch isn't new**: `prepare` finds the rename
in git and reads the old arm from the old directory at the base, so it's
compared rather than scored as new.

### Comparing two models

When a model alias moves to a new release, a drift round asks whether the rules
still hold: the same contract, read by the old model and the new one.
`CLAUDE.md`, *Spend the eval budget*, says who starts one.

`scripts/drift_set.json` lists the scenarios, by the role whose model moved and
then by skill. Prepare one round per skill, with both models' full ids:

```bash
python3 scripts/run_evals.py prepare --skill <name> --ids <its ids> --batch 8 \
  --lazy-side-files --model-arms <old-id>,<new-id>
```

Both arms are the working tree, so `--base` is refused. The arms are still called
`old` and `new`. Only `round.json` says which model each one is, and it's for you:
a packet or a key never names a model.

`eval-reader` is fixed to Haiku, and an Agent call can swap it only for an alias,
which can't name an older release. So run each packet through `claude -p`, with
that agent's text as the system prompt:

```bash
dir=<round>/<arm>/batch-01   # an absolute path
reader="$(sed '1,/^---$/d' .claude/agents/eval-reader.md)"
(cd "$dir/../contract" && claude -p "$dir/packet.json" --model <that arm's id> \
  --effort high --safe-mode --tools Read --allowedTools "Read(/$dir/packet.json)" \
  --setting-sources "" --permission-mode dontAsk --no-session-persistence \
  --system-prompt "$reader" --output-format json </dev/null >"$dir/served.json")
python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["result"])' \
  "$dir/served.json" >"$dir/answer.md"
```

- **Use the same `--effort` in both arms**, or the round compares two settings.
- **`--safe-mode` leaves out `CLAUDE.md`, plugins and connectors** and keeps the
  subscription login. `--bare` needs an API key.
- **A reader can open its contract and its packet, and nothing else.** It starts
  in the contract directory and is allowed that one packet. The two settings
  flags keep your own permissions out: a reader told to open `key.json` was
  refused with them, and read it once `Read` was allowed everywhere.

Run on 2026-12-23 with Claude Code 2.1.357, a cloud session's `claude -p` signed
in and answered as each of the four ids it was given, two of them the previous
release. Try one packet first on another machine, where the login may not carry
over.

Grade as above. `score` prints the model beside each arm, and reads the model that
answered from `served.json`. Where that file is missing, names another model as
well or instead, or holds a run that ended in an error, the scenario is ungraded.
So is a grade older than `served.json`, so grade again after re-running a packet.

One reader per arm is noisy, so repeat the skills that disagree, and only those.
