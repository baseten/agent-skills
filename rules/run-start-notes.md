# Notes — run-start

Reasoning for `rules/run-start.md`. Deliberately *not* bundled into each skill:
its reader is a person editing the rule, who has this checkout.

## Why this rule exists (owner's decisions, 2026-11-05 and 2026-11-06)

An owner audit of a cloud session could not tell which revision of a skill that
session had run. `bootstrap.sh` already wrote the answer to disk — `.source` per
skill, `.agent-skills-install` once — but nothing read it, so the evidence sat in
the container and never reached the transcript, the run's reports or the
conductor's ledger. The version line is the reader.

The same audit raised the second half. A skill can reach a session by two routes
— this repository's bootstrap, or an upload to a claude.ai account — and a
private layer over a generic skill (settings only, passed as invocation
arguments) is only useful if the session runs the layer when the owner meant it.
The owner's ruling: one install route per skill, generic skills from bootstrap
only, layers from uploads only, and a generic skill that finds a layer over itself
hands the run to it.

**Widened by the owner on 2026-11-24 (issue #234, PR #235)**, when they asked for
the skills, and the workplace layers after them, to ship as plugins: a generic skill
comes from this repository by bootstrap or by the `agent-skills` plugin, a layer
from an upload or from a plugin of its own, and still never one skill by two
routes on one machine.

## A skill that extends this one

**Why the check is the generic skill's first step, not only the session's
choice.** Bootstrap's managed `CLAUDE.md` block tells a session to prefer a layer
when choosing (`global-instructions.md`), but a dispatch prompt, a restart prompt
or a person can still name the generic skill directly. The hand-off catches the
run at the one place every route passes through.

**Why "invoked by it" is the loop guard, and not a flag or an argument.** A layer
invokes the generic skill, which then sees the layer and would hand back. Any
marker passed as an argument would be text a dispatch prompt could also carry,
and would silently disable the hand-off for a run the layer never saw. Whether
the layer's own text invoked this skill is in the session's context and nowhere
else, so that is what the test reads.

**Why two layers stop the run.** Choosing one silently runs settings the owner
may not have meant, which is the failure the hand-off exists to prevent. The
same name under two namespace prefixes is not two layers: a local install and an
account sync of one skill show up as `<name>` and `<namespace>:<name>` (observed
below), and treating them as two would stop every run on a machine that has
both.

**Why a layer declares its repositories (2026-12-23, issue #348).** A layer
shipped as a plugin is enabled on an account, so it reaches every repository that
account works in. A company layer was therefore taken up on the same person's
other repositories, with the wrong tracker, review trigger and PR rules. Two
company layers on one account would also stop every run over a skill both extend.

- **Declared, not judged from the description.** A description is written for
  choosing a skill, is cut short or missing in some listings (below), and leaves
  each reader to decide whether "for one company's work" covers this repository.
  Two readers can differ, and the wrong answer runs the wrong settings. A pattern
  gives one answer.
- **Under `metadata`,** because claude.ai accepts only a fixed set of top-level
  frontmatter keys (*The version line*, below).
- **Every doubt keeps the layer.** A layer that wrongly stays behaves as all
  layers did before this line existed. One wrongly dropped runs the generic skill
  without the company's rules. So a layer without the line, unreadable
  frontmatter and an unknown repository all leave it in place, and existing
  layers keep working until they add the line.
- **Which copy's patterns count.** The plugin directories keep old copies, so
  after a layer adds the line one copy has it and another doesn't. The review
  before the PR found that keeping the layer on any disagreement would switch
  the scoping off for as long as the old copy stays on disk, with no message. So
  the rule names what tells the loaded copy apart, and only a disagreement those
  can't settle keeps the layer.
- **The target, not any link.** The same review found that a brief citing another
  repository's issue would drop the layer for the repository the run works in. It
  also found no answer for an orchestrator whose issues span repositories: there
  one covered repository is enough, since that work needs the company's rules.
- **A tracker URL that names no repository falls back to `origin`.** The review
  asked for it to count as an unknown repository, since a run can be started from
  an unrelated checkout. That would keep every layer on every run given such a
  URL, so two company layers would stop those runs again. A fork's checkout
  falls back the same way: a layer that should cover the fork lists it. The cost
  is an epic run from an unrelated checkout: it skips the layer, and says so.
- **An existing branch's repository is the one that holds it,** since its issue may
  live in another.
- **A malformed line keeps the layer,** as a comma-separated list or an empty value
  would otherwise match nothing and drop it everywhere.
- **The general rule reads the file.** A session choosing a skill sees only names
  and descriptions (below). Without the instruction to open the layer's SKILL.md
  it would pick the layer, which would then be the invoker and never dropped.
- **The invoker is never dropped.** Someone who invokes a layer by name on a
  repository outside its patterns chose it, and its text is already driving the
  run. Dropping it could hand that run to another layer. The carry-on row now
  says "any number" for the same reason: an invoker whose patterns miss can sit
  beside a layer whose patterns match, and the invoker still wins.
- **Two layers that both cover the repository are caught before either is
  invoked.** Once a layer has invoked this skill, the table can't tell a layer
  the user named from one the session picked, so the general rule sends the
  session to the generic skill, whose last row asks (the bot's first review
  round on the pull request). Asking there, not in the general rule, keeps one
  place that says what happens with nobody to answer.
- **A conductor is judged by its home repository,** since it covers several
  repositories and its ledger, title and policy come from that one.
- **The skipped line** is what makes a wrong pattern visible. Without it, a typo
  in `applies-to` looks the same as no layer installed. It stays in the
  run's own output: a conductor's reports and ledger carry only the version line.

**Why the layer must invoke the generic skill in its own session.** The loop
guard is the session's own context. A layer that ran the generic skill through a
subagent or a dispatched session would leave nothing there to read, and the
generic skill would hand the run straight back to it.

**Why a resume is not a start.** A restart that resumes from a ledger or a
checkpoint and invokes no skill has lost the guard's context with the clear;
applying the hand-off then would hand a conductor's own run to its layer on every
restart. A restart prompt that does invoke the skill is a start, and both parts
apply as usual. **Since 2026-11-16 a conductor's restart prompt always invokes the
skill the session was first invoked as** (`conductor`, `context-clear.md`, *The routine*), because
a clear drops the contract with the rest of the context: a resume that invokes
nothing runs the next sweep with no conductor contract loaded.

**Why it fails open.** Where no layer is visible the generic skill runs as
itself, because that is what every user of this public repository without a layer
needs. The cost — a run without its layer's settings — is visible in the version
lines, which name only the generic skill.

### What a session can see: observed, and assumed

Observed in a local Claude Code session on 2026-11-06 (CLI, `CLAUDE_CONFIG_DIR`
set):

- **the skill listing carries a name and a description, nothing else** — no
  `metadata`;
- **account skills synced from claude.ai appear as `anthropic-skills:<name>`**,
  beside a locally installed skill of the same bare name, both listed;
- **several of those synced skills were listed with no description at all**,
  though their SKILL.md on disk has one — so the listing is not a reliable
  channel for a layer's declaration either;
- **synced account skills are on disk**, at
  `<config dir>/skills/synced/<bucket>/<name>/SKILL.md`, frontmatter intact:
  `license` and `compatibility` survive the round trip. No uploaded skill yet
  carried `metadata`, so its survival is unobserved.

That is why the check reads both sources and the `grep` recurses: the files are
the reliable channel where they exist, the listing the fallback.

**Observed in a cloud container (2026-11-25), with both layers enabled as
claude.ai plugins and no setup script:** a plugin enabled on a claude.ai account
lands under the config directory's `plugins/synced/<org>_<user>/<plugin>/`, never
`plugins/cache/`, and no `installed_plugins.json` is written. The same sync
reaches a local CLI on v2.1.275 or later. A workplace layer over the conductor handed its run
to the generic skill in the same session, and the generic skill's version line
followed the layer's. Skills uploaded to claude.ai as zips are no longer used, so
whether one reaches a container's disk with its `metadata` was never settled.

**Observed in cloud containers (2026-11-26 and 27): a session created by another
session's `create_session` tool gets no claude.ai plugins.** Its `plugins/synced/`
bucket is created and stays empty while account skills arrive under
`skills/synced/` (anthropics/claude-code#111802). The README's workaround then, a
CLI install in the environment's setup script with `syncClaudeAiPlugins` off, put
the plugin under `plugins/cache/`, which the lookup above already searches; it
loaded all 25 skills in a conductor and in the session it created, with no
duplicates.

**No longer so (2026-12-22, Claude Code 2.1.354):** a session created by
`create_session` got the same seven synced plugins as the session that created
it, with identical contents, so the README no longer carries the workaround. The
issue was still open, with no reply from Anthropic. If a created session reports
missing skills again, look at its `plugins/synced/` bucket first.

**Still assumed:** that a generic skill invoked directly in a container, with the
layer present only as a synced plugin, finds it by the `grep` as well as by the
listing. The first such run records it here.

**Why the plugin cache is searched, and why a layer found only there needs the
listing (2026-11-24, issue #234).** A layer shipped as a plugin installs under
the config directory's `plugins/cache/<marketplace>/<plugin>/<version>/skills/`,
which the old grep never read, so only the listing could find it. But the cache
keeps a version directory after an update or an uninstall, so a grep there alone
would hand the run to a layer the owner removed, or stop it over two "layers"
that are one plugin's old and new versions. The listing is what the session
actually loaded; the cache supplies the frontmatter the listing's description may
not state.

**Why `plugins/synced/` is searched too (2026-11-26):** once layers moved to
claude.ai plugins, a workplace layer reached sessions only through `plugins/synced/`, which
the grep never read; only the listing found the layer. `synced/` keeps a
regenerated plugin's earlier folder (a `~g<N>` suffix that comes and goes, listed
under the manifest's `staleDirs`), so a layer found there alone is held to the same
listing test as one found only in the cache. Run on a work machine: the grep for
`conductor` returned `synced/…/close/`, the stale `synced/…/close~g2/` and a
deleted upload under `skills/.trash/` — three files, one name, so one layer under
the one-name rule above.

**An unknown frontmatter key loads and validates (run 2026-12-23, Claude Code
2.1.357).** Two throwaway plugins, each with one skill, carried `applies-to:
acme/* other/site`: one under `metadata` beside `extends`, one at the top level.
`claude plugin validate` passed both, with and without `--strict`, and never
mentioned the key. `claude -p --plugin-dir <plugin>` then ran each skill by name,
and each gave its reply. `scripts/check_skills.py --strict`, on a scratch copy of
this repository's skills with both added, passed with no warning. What claude.ai's
own plugin sync makes of the key was not run.

## The version line

**Why it is read from the stamp and never kept by hand.** A hand-kept version
drifts, which is the very thing an audit needs it to catch; bootstrap's own
comment makes the same argument for the stamp. So the line reports what the
installer wrote and `unknown` where it wrote nothing.

**Why the install-wide stamp is the last source, and only where the skill's own
directory cannot be found.** `docs/other-install-routes.md`, *Install from a setup script*: a skill
with no `.source` came from an install older than the stamp, or from somewhere
else. In both cases `.agent-skills-install` describes a different install, and
reporting it would put a confident, wrong commit in the transcript. It remains
useful only where the session cannot locate the skill's directory at all, and
then it is an honest best reading of the one install the container had.

**Why `metadata.version` comes before it.** An uploaded skill has no `.source`
— the upload carries the zip's files and nothing an installer writes — and
claude.ai accepts only `name`, `description`, `license`, `compatibility`,
`metadata` and `allowed-tools` in frontmatter, so `metadata` is the one place a
packager can write a version. The packager writes it into the packaged copy, never
into the tracked file, for the same reason the stamp is not committed.

**Why a plugin's stamp comes from the release build (2026-11-24, issue #234).**
A plugin install runs nothing on the installing machine, so no installer writes
`.source`. `scripts/build_plugin_release.sh` writes it into the `release` branch
the marketplace installs, with the four keys `bootstrap.sh` writes and the `main`
commit the build came from, never the release commit, which exists only to carry
generated files. So the first source in the order reads the same way on both
routes and the order did not change. Observed on 2026-11-24: a local install
of the built tree put `.source` with `main`'s commit beside each skill's
`SKILL.md` under `plugins/cache/baseten/agent-skills/<version>/skills/`.

**What a bare name resolves to under a plugin (observed 2026-11-24, Claude Code
2.1.331).** The plugin docs document a bare name only for a skill whose
frontmatter `name` is set, and say nothing of the Skill tool. So it was run: a
plugin `probe` holding skill `zz-bare-probe`, loaded with `--plugin-dir`, and
`claude -p` asked to call the Skill tool with the bare `zz-bare-probe`, then to
run `/zz-bare-probe`. Both ran the plugin's skill. With a project
`.claude/skills/zz-bare-probe` beside it, the same bare call ran the project
skill. So the skills keep naming each other bare, which resolves to the plugin
where nothing else holds the name, and a machine takes one install route: a
leftover copy wins the bare name over the plugin. README, *Install as a plugin*.

**Why a consumer applies the rule however it was invoked.** A first draft said a
skill composed inside a run applies neither part; the contradiction pass before
the first push found that `ship-branch` invokes `implement-issue`, and
`implement-issue-core`, invoked directly, hands off to it, so `implement-issue`
would print nothing in exactly the runs that needed its line. The line costs one
line per consumer passed through, and a layer over the inner skill is still
handed the run, so the rule applies at every consumer's start.

**Why a forge write takes the SHA rule.** The conductor's default ledger is a
GitHub issue, and the authored write form rule (protected rule 7) says a SHA in
any forge write is bare, a prompt quoted in a ledger comment aside, and another repository's is `owner/repo@sha`. The line
names another repository's commit, so on a forge it follows that rule; the chat
copy keeps the plain form. The line is not a verification report — it names the
revision loaded, not a check or its outcome — so rule 7's ban on reporting
verification does not reach it, and no protected rule's text changed.

**Which skills start a run.** Checked one by one on 2026-11-06 against the
consumer list in `scripts/refresh_shared_rules.sh`:

- applies it — `conductor`, `backlog-orchestrator`, `implement-issue`,
  `ship-branch`, `plan-feature`, `write-spec`,
  `npm-upgrade-orchestrator`: each is invoked by a person or a
  dispatch prompt as its session's outermost skill. `walk-owner-steps` too: the owner
  invokes it directly to walk an issue.
- does not — `implement-issue-core`, since #207 an entry point only in that it
  hands off to `implement-issue`, which prints the line; `swarm`,
  `supervise-prs`, `settle-and-merge` and the settle steps, `create-pr`,
  `repair-pr`, `resolve-pr-comment`, `merge-stack`, `upgrade-npm-dependency`, the
  reviewers and the validators, which run composed inside a run whose line
  already names it, or as a single bounded task in the invoking user's own
  session. Adding one later is a consumer-list entry and a citation at its start.

**Why every coordinated report carries it, not only the first.** A conductor may
adopt a run after its first report, miss it to a failed send, or rebuild its
ledger after a clear; a line in every report costs one line and makes each
report self-describing. The run carries the line it printed at its start rather
than re-reading the stamp, because a reinstall mid-run would otherwise report a
version the run never loaded; only compaction or a restart that lost the line
reads it again, or, since #394, a re-read of the skill from disk, which does load the new version. That re-read is a residual: no state-block field carries the line
(`backlog-orchestrator`'s `schemas/checkpoint-output.md`), so a reinstall mid-run
followed by a compaction reports the new stamp. A field was not added because
that schema is under other open work, and a container is seldom reinstalled
mid-run; it is the field to add if one ever is.

**The config directory.** The rule reads `$CLAUDE_CONFIG_DIR` where it is set,
because that is where Claude Code reads skills from. `bootstrap.sh` always writes
under `$HOME/.claude`; in a container that sets the variable elsewhere, its
skills would not load at all, so the two never disagree about a skill that ran.
The skill's own directory, which the session loaded it from, is read first in any
case.

**The conductor's status request does not list the line.** Its text in
`conductor`, *2. Ask*, summarises the form as the header, the state and the four
parts, and asks for the conductor-exchange form by name, which now carries the
line. It was left unchanged to keep this change's conductor edits to the startup
step and the ledger field, while other work edits that skill; a run that loaded
no conductor-exchange answers without the line, and the ledger records `not
reported` for it, which is true.

## Evals (2026-11-06, PR #209)

Five scenarios pin the rule: `implement-issue` #45 and #46 (the line from the
skill's own stamp; `unknown` where its directory has none, never the
install-wide stamp), and `conductor` #68–#70 (the ledger row records what reports
carried, `not reported` otherwise; a direct invocation hands off to the one
layer; the layer as invoker gets no hand-off, and a namespaced copy is not a
second layer). A blind two-arm round against `origin/main`, one reader per
packet and an arm-blind grader, passed every assertion on the new arm (19 of 19)
and 7 of 19 on the old; every disagreement was a gain, none a loss. The rule is
pinned there rather than in each consumer's evals because every consumer reads
the same bundled rule through a one-line pointer.

**`applies-to` (2026-12-23, issue #348).** `conductor` #178–#180 pin it: a layer
scoped to another owner is dropped, two layers leave the one that matches, and an
invoking layer whose patterns miss is kept. A two-arm round against `origin/main`
on Haiku ran them with #69, #70 and #132, which hold for a layer without the
line. The old arm passed 3 of 12 assertions on the new three and the new arm all
12: the old text handed off to the wrong company's layer, and stopped to ask
between two. #69, #70 and #132 reached the same verdict on both arms (11 of 12
old, 10 of 12 new). The misses there were the grader counting the layer search,
or this rule's own file, as a read before the hand-off, and an answer that did
not mention the prefixed copy. After the pre-PR review changed the text, one new-arm reader
repeated #69 and #178–#180, again with the right verdict on each and 14 of 16
assertions. One miss was a policy reference the reader opened while answering
several scenarios at once; the other was arguments #180 did not ask for, and its
question now does. That wording has not been run.
