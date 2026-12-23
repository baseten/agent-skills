#!/usr/bin/env python3
"""Scaffold and score an eval round, per CLAUDE.md's comparison method.

Companions (an evals.json's top-level "companions") are read from the new
revision's evals.json for both arms: the list says which skills a reader needs
today, and each arm then gets those skills' files as they stood at that arm's
revision.

The method is not this script's invention and it is not negotiable here:

  * two arms, the old contract and the new, graded against the same assertions;
  * the baseline comes from git into a scratch directory, never a copy in the
    tree, which would be a second contract to maintain;
  * a reader holds **only the contract and the prompt** - one that has seen
    `expected_output` or the assertions is grading its own answer;
  * the information is entirely in the **disagreement**. A single-arm run
    returns a clean sweep and teaches nothing.

What is deterministic lives here: materialising the arms, emitting reader
packets that cannot leak the answer, and scoring. The model calls do not - this
repository has no API key and `checks.yml` keeps model-graded work out of CI on
purpose. Dispatch the packets yourself, one reader per packet, and write each
answer back beside it.

  # 1. scaffold both arms
  python3 scripts/run_evals.py prepare --skill swarm --base origin/main
  # 2. dispatch one `eval-reader` agent per packet (.claude/agents/; Haiku, Read
  #    only; CLAUDE.md, *Spend the eval budget*); save its reply to
  #    <packet-dir>/answer.md
  # 3. have one `eval-grader` agent grade each answer against that scenario's
  #    assertions, and save its reply as each grading.json, with
  #    expectations[{text, passed, evidence}]
  # 4. score, and read the disagreements
  python3 scripts/run_evals.py score --round <dir>

A new skill has no old arm. `prepare` says so and emits one arm; its scores are
a baseline for the next round rather than a result, because there is nothing to
disagree with. A skill renamed since the base is not new: git's rename
detection names its old directory, and the old arm is read from there.

A skill whose contract cites another skill's rules as its own - an orchestrator
that defers its worker mechanics to `swarm` - names that skill in a top-level
`"companions": ["swarm"]` array in its evals.json. `prepare` then puts each
companion's SKILL.md and NOTES.md into both arms' contract directories as
`<companion>-SKILL.md` and `<companion>-NOTES.md` - plus any other top-level
`.md` beside that SKILL.md, as `<companion>-<name>` - the old arm's read from git
at the base, and tells the reader they are part of the contract. A skill's own
top-level `.md` files beyond SKILL.md and NOTES.md join its arms the same way, and so does
every file in a `schemas/` directory beside that SKILL.md, kept at `schemas/<name>`
(`<companion>-schemas/<name>` for a companion) so a contract citing it by that path
resolves. Without it a
reader holds a contract that says "apply it from there" with nothing there, and
a rule moved between skills reads as a rule deleted. A companion that does not
exist at the base contributes nothing to the old arm, which is the truth about
that base.

`prepare --lazy-side-files` tests the pointers to those side files rather than
their text. A side file is a top-level `.md` beside a SKILL.md other than
NOTES.md and README.md - `swarm`'s `runtime-remote.md`, or a file a contract
moved a situational section into. By default the reader is told every file is
contract, so a pointer that never fires still scores as a pass. In this mode the
side files stay in contract_dir, but the reader is told to read SKILL.md first,
to open a side file only where the text it is reading sends it there, and to end
its answer naming each side file it opened with the line that sent it - so a
grader can tell a rule reached through its pointer from one read because it was
lying there. key.json lists that arm's side files for the grader.

A packet names its contract directory by absolute path and lists every file in it
as `contract_files`, because a reader limited to Read cannot list a directory and
the flat layout is not the one a contract's own citations use.

`prepare --batch N` puts up to N scenarios into one reader packet per arm, at
`<arm>/batch-XX/packet.json`, because a reader's cost is mostly the contract it
reads, not the prompt it answers. The reader reads the contract once and answers
each scenario under a heading `## eval <id>`, into that batch's answer.md. Each
scenario keeps its own `<arm>/eval-XX/` with key.json, and the grader grades that
scenario's section of the batch answer into the scenario's grading.json, so
`score` is unchanged. Both arms are batched the same way, so whatever one
scenario's prompt does to the reading of the next, it does to both arms.

`prepare --model-arms <old-id>,<new-id>` compares two models on one contract
instead of two contracts on one model. Both arms are then the working tree, so
an explicit --base is refused. The arms keep the names `old` and `new`, and the
model ids go in round.json only, never in a packet or a key. `eval-reader` is
fixed to one model, so these packets go to `claude -p --model <full id>` (README,
*Comparing two models*), whose JSON result is saved as served.json beside the
answer. `score` reads the model that answered from it, and marks a scenario
ungraded where that file is missing, names any model but the arm's own, or is
newer than the grade.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Fields a reader must never see. `expected_output` and `assertions` are the
# answer; `name` telegraphs it in three words.
WITHHELD = ("expected_output", "assertions", "name")

# What a companion skill contributes to a contract directory, per arm.
COMPANION_FILES = ("SKILL.md", "NOTES.md")

# Whether any other top-level `.md` beside a skill's SKILL.md - a tier-specific
# part of the contract such as swarm's runtime-remote.md - joins the contract,
# for the skill and for each companion. bootstrap.sh installs the whole skill
# directory, so such a file is part of what an installed skill reads; a round
# that dropped it would compare two contracts neither of which is installed.
EXTRA_SKILL_FILES = True

# Whether the files in a skill's `schemas/` directory - field lists a SKILL.md
# moved out of its prose, such as backlog-orchestrator's checkpoint-output.md -
# join the contract, for the skill and for each companion. bootstrap.sh installs
# the whole skill directory, so they are installed contract like a top-level .md.
SCHEMA_FILES = True

# Whether a reference a rule cites joins the contract too. A shared rule that
# cites `references/<x>.md` is carried with <x> beside it (refresh_shared_rules.sh
# derives that closure), so a reader holding only the first rule is holding a
# pointer to a file it was never given.
FOLLOW_RULE_CITATIONS = True

# The top-level files beside a SKILL.md that are not side files: the contract's
# entry point, its notes, and a page for people. `--lazy-side-files` treats every
# other top-level `.md` of the skill and its companions as read-on-pointer.
NOT_SIDE_FILES = ("SKILL.md", "NOTES.md", "README.md")

# Whether a skill renamed since the base is read from its old directory in the
# old arm. Without it the base has no `skills/<new-name>/SKILL.md`, the round
# silently degrades to one arm, and a rename - the change most likely to be
# behaviour-neutral - is the one change that can never be compared.
FOLLOW_RENAMES = True

# A full model id: an alias such as `opus` moves with each release, so it can't
# name the older of two.
FULL_MODEL_ID = re.compile(r"claude-[a-z0-9.-]*[0-9][a-z0-9.-]*")


def _disp(p: Path) -> str:
    """A path to show a human: repo-relative inside the tree, absolute outside.

    The round directory is normally a scratch path outside the repo - CLAUDE.md
    requires the baseline never be committed - so relative_to(ROOT) is the
    exceptional case rather than the expected one.
    """
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _git_show(ref: str, path: str) -> str | None:
    r = subprocess.run(
        ["git", "show", f"{ref}:{path}"],
        cwd=ROOT, capture_output=True, text=True,
    )
    return r.stdout if r.returncode == 0 else None


def _base_name(skill: str, base: str) -> str:
    """The skill's directory name at `base`: its own, or the one it was renamed from.

    Read from git's rename detection between the base and the working tree, so a
    `git mv` is found whether or not it has been committed yet. Where nothing
    was renamed to this skill, its own name is the answer, and a skill that is
    new stays new.
    """
    if not FOLLOW_RENAMES or _git_show(base, f"skills/{skill}/SKILL.md") is not None:
        return skill
    r = subprocess.run(
        ["git", "diff", "-M", "--name-status", "--diff-filter=R", base, "--", "skills/"],
        cwd=ROOT, capture_output=True, text=True,
    )
    for line in r.stdout.split("\n"):
        parts = line.split("\t")
        if len(parts) == 3 and parts[2] == f"skills/{skill}/SKILL.md":
            m = re.fullmatch(r"skills/([^/]+)/SKILL\.md", parts[1])
            if m:
                return m.group(1)
    return skill


def _at_base(rel: str, skill: str, base_skill: str) -> str:
    """Where a file of `skill` lived at the base, given its name there."""
    prefix = f"skills/{skill}/"
    if base_skill != skill and rel.startswith(prefix):
        return f"skills/{base_skill}/" + rel[len(prefix):]
    return rel


def _contract_files(skill: str, base: str | None = None,
                    base_skill: str | None = None) -> list[str]:
    """The files a reader is given: the contract and its companions, never evals.

    The union of both revisions, not the working tree alone. A change that
    deletes or renames a NOTES.md or a reference leaves that file out of the
    checkout, so enumerating only what is present now drops it from BOTH arms -
    and the base arm then carries a contract the base never had, usually an old
    SKILL.md citing a reference that is not beside it. The comparison reports
    agreement against a baseline that was never real.
    """
    out: set[str] = set()
    d = ROOT / "skills" / skill
    for rel in ("SKILL.md", "NOTES.md"):
        if (d / rel).exists():
            out.add(f"skills/{skill}/{rel}")
    if EXTRA_SKILL_FILES and d.is_dir():
        out |= {f"skills/{skill}/{p.name}" for p in d.glob("*.md")}
    refs = d / "references"
    if refs.is_dir():
        out |= {f"skills/{skill}/references/{p.name}" for p in refs.glob("*.md")}
    if SCHEMA_FILES and (d / "schemas").is_dir():
        out |= {f"skills/{skill}/schemas/{p.name}" for p in (d / "schemas").iterdir() if p.is_file()}

    if base is not None:
        # Listed under the base's name, recorded under this one: both arms key
        # their files by the current path, and only the old arm's read maps it.
        at_base = base_skill or skill
        listing = subprocess.run(
            ["git", "ls-tree", "-r", "--name-only", base, f"skills/{at_base}/"],
            cwd=ROOT, capture_output=True, text=True,
        )
        for rel in listing.stdout.split("\n"):
            rel = rel.strip()
            if not rel or "/evals/" in rel:
                continue
            tail = rel[len(f"skills/{at_base}/"):]
            rel = f"skills/{skill}/{tail}"
            if SCHEMA_FILES and tail.startswith("schemas/") and tail.count("/") == 1:
                out.add(rel)
                continue
            if not rel.endswith(".md"):
                continue
            if tail in ("SKILL.md", "NOTES.md") or tail.startswith("references/"):
                out.add(rel)
            elif EXTRA_SKILL_FILES and "/" not in tail:
                out.add(rel)
    return sorted(out)


def _cited_refs(text: str) -> set[str]:
    return set(re.findall(r"`references/([a-z0-9-]+\.md)`", text))


def _reached_refs(arm: str, base: str | None, text: str, owner: str) -> dict[str, str]:
    """The references `text` cites, and those rules' own citations, transitively."""
    out: dict[str, str] = {}
    todo = sorted(_cited_refs(text))
    while todo:
        name = todo.pop()
        if name in out:
            continue
        ref = _ref_text(arm, base, name, owner)
        if ref is None:
            continue
        out[name] = ref
        if FOLLOW_RULE_CITATIONS:
            todo.extend(sorted(_cited_refs(ref) - set(out)))
    return out


def _ref_text(arm: str, base: str | None, name: str, owner: str) -> str | None:
    """A generated reference for one arm: rules/ at that arm's revision."""
    if arm == "new":
        src = ROOT / "rules" / name
        return src.read_text(encoding="utf-8") if src.exists() else None
    return _git_show(base, f"rules/{name}") or _git_show(base, f"skills/{owner}/references/{name}")


def _top_level_md(arm: str, base: str | None, skill: str) -> list[str]:
    """The `.md` files directly in a skill's directory, at one arm's revision."""
    if arm == "new":
        d = ROOT / "skills" / skill
        return sorted(p.name for p in d.glob("*.md")) if d.is_dir() else []
    listing = subprocess.run(
        ["git", "ls-tree", "--name-only", base, f"skills/{skill}/"],
        cwd=ROOT, capture_output=True, text=True,
    )
    return sorted(Path(r.strip()).name for r in listing.stdout.split("\n")
                  if r.strip().endswith(".md"))


def _schema_files(arm: str, base: str | None, skill: str) -> list[str]:
    """The files directly in a skill's `schemas/` directory, at one arm's revision."""
    if not SCHEMA_FILES:
        return []
    if arm == "new":
        d = ROOT / "skills" / skill / "schemas"
        return sorted(p.name for p in d.iterdir() if p.is_file()) if d.is_dir() else []
    listing = subprocess.run(
        ["git", "ls-tree", "--name-only", base, f"skills/{skill}/schemas/"],
        cwd=ROOT, capture_output=True, text=True,
    )
    return sorted(Path(r.strip()).name for r in listing.stdout.split("\n") if r.strip())


def _contract_name(skill: str, rel: str) -> str:
    """The name a file takes in the contract directory: flat, except `schemas/`."""
    tail = rel[len(f"skills/{skill}/"):]
    return tail if tail.startswith("schemas/") else Path(rel).name


def _companion_files(arm: str, base: str | None, companion: str) -> dict[str, str]:
    """A companion's contract files for one arm, keyed by the name a reader sees.

    Empty where the companion has no SKILL.md at that arm's revision: a skill
    that did not exist at the base is not part of the base's contract.
    """
    out: dict[str, str] = {}
    names = list(COMPANION_FILES)
    if EXTRA_SKILL_FILES and COMPANION_FILES:
        names += [n for n in _top_level_md(arm, base, companion) if n not in names]
    names += [f"schemas/{n}" for n in _schema_files(arm, base, companion)]
    for name in names:
        rel = f"skills/{companion}/{name}"
        if arm == "new":
            path = ROOT / rel
            text = path.read_text(encoding="utf-8") if path.exists() else None
        else:
            text = _git_show(base, rel)
        if text is not None:
            key = f"{companion}-{name}"
            if name.startswith("schemas/"):
                key = f"{companion}-schemas/{name[len('schemas/'):]}"
            out[key] = text
    if f"{companion}-SKILL.md" not in out:
        return {}
    return out


def _side_files(skill: str, contents: dict[str, str], companions: dict[str, list[str]]) -> list[str]:
    """The side files of one arm, by the name a reader sees in contract_dir."""
    own = [Path(rel).name for rel in contents
           if Path(rel).parent == Path("skills") / skill and rel.endswith(".md")
           and Path(rel).name not in NOT_SIDE_FILES]
    comp = [k for c, keys in companions.items() for k in keys
            if "/" not in k and k not in {f"{c}-{n}" for n in NOT_SIDE_FILES}]
    return sorted(own) + sorted(comp)


def _lazy_note(side: list[str]) -> str:
    names = ", ".join(f"`{n}`" for n in side)
    return ("Side files in contract_dir: " + names + ". Read `SKILL.md` first. Open a side file "
            "only when the contract text you are reading tells you to read it in the situation "
            "in front of you, never because it is there; one you were not sent to does not bind "
            "you. End your answer with a section headed `Side files opened`, listing each side "
            "file you opened and quoting the line that sent you there, or `none`.")


def prepare(skill: str, base: str | None, ids: set[int] | None, round_dir: Path,
            lazy_side_files: bool = False, batch: int = 1,
            model_arms: tuple[str, ...] | None = None) -> int:
    if model_arms:
        if len(set(model_arms)) != 2 or not all(map(FULL_MODEL_ID.fullmatch, model_arms)):
            print("--model-arms takes two different full model ids, <old-id>,<new-id>",
                  file=sys.stderr)
            return 2
        # A packet names its contract by absolute path, so the path is in the packet.
        if any(m in str(round_dir.resolve()) for m in model_arms):
            print("the round directory's path names a model, and a packet carries that path",
                  file=sys.stderr)
            return 2
    evals_path = ROOT / "skills" / skill / "evals" / "evals.json"
    if not evals_path.exists():
        print(f"no evals at {_disp(evals_path)}", file=sys.stderr)
        return 1
    data = json.loads(evals_path.read_text(encoding="utf-8"))
    # Both shapes are accepted: {"evals": [...], "companions": [...]} or a bare list.
    all_cases = data if isinstance(data, list) else data["evals"]
    companions = [] if isinstance(data, list) else list(data.get("companions") or [])
    cases = [c for c in all_cases if ids is None or c["id"] in ids]
    if not cases:
        print("no scenarios selected", file=sys.stderr)
        return 1

    base_skill = _base_name(skill, base) if base is not None else skill
    files = _contract_files(skill, base, base_skill)
    arms: dict[str, dict[str, str]] = {"new": {}}
    for rel in files:
        if (ROOT / rel).exists():
            arms["new"][rel] = (ROOT / rel).read_text(encoding="utf-8")

    single_arm_reason = None
    if model_arms:
        arms["old"] = dict(arms["new"])
    elif base is None:
        single_arm_reason = "no --base given"
    else:
        old = {rel: _git_show(base, _at_base(rel, skill, base_skill)) for rel in files}
        if old.get(f"skills/{skill}/SKILL.md") is None:
            single_arm_reason = f"{skill} does not exist at {base} - it is new"
        else:
            arms["old"] = {rel: text for rel, text in old.items() if text is not None}

    # references/ is generated from rules/ and not committed, so neither arm can
    # read it off the tree or out of git. Rebuild it for each arm from that
    # arm's own rules/ - the working tree for new, the base revision for old -
    # for exactly the references that arm's SKILL.md reaches: what it cites,
    # plus what those rules cite in turn, as check_shared_rules.py defines it.
    # An old base from before the copies stopped being committed falls back to
    # its copy. Between two models, both arms read the working tree.
    revision = {arm: "new" if model_arms else arm for arm in arms}
    for arm, contents in arms.items():
        skill_text = contents.get(f"skills/{skill}/SKILL.md", "")
        owner = base_skill if arm == "old" else skill
        for name, text in _reached_refs(revision[arm], base, skill_text, owner).items():
            contents[f"skills/{skill}/references/{name}"] = text

    # Companion skills, per arm, and the references their own SKILL.md reaches.
    # Kept apart from `arms` because their names are prefixed in the contract dir.
    extra: dict[str, dict[str, str]] = {arm: {} for arm in arms}
    present: dict[str, list[str]] = {arm: [] for arm in arms}
    comp_names: dict[str, dict[str, list[str]]] = {arm: {} for arm in arms}
    for arm in arms:
        for comp in companions:
            files = _companion_files(revision[arm], base, comp)
            if not files:
                continue
            present[arm].append(comp)
            comp_names[arm][comp] = list(files)
            extra[arm].update(files)
            reached = _reached_refs(revision[arm], base, files.get(f"{comp}-SKILL.md", ""), comp)
            for name, text in sorted(reached.items()):
                if f"skills/{skill}/references/{name}" in arms[arm] or name in extra[arm]:
                    continue
                extra[arm][name] = text

    if round_dir.exists():
        shutil.rmtree(round_dir)
    round_dir.mkdir(parents=True)

    listed: dict[str, list[str]] = {}
    for arm, contents in arms.items():
        named = {_contract_name(skill, rel): text for rel, text in contents.items()}
        named.update(extra[arm])
        listed[arm] = sorted(named)
        for name, text in named.items():
            dest = round_dir / arm / "contract" / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8")

    side: dict[str, list[str]] = {
        arm: _side_files(skill, arms[arm], comp_names[arm]) if lazy_side_files else []
        for arm in arms}

    batches = [cases[i:i + batch] for i in range(0, len(cases), batch)] if batch > 1 else []
    for arm in arms:
        packets: dict[int, dict] = {}
        where = {"contract_dir": str(round_dir.resolve() / arm / "contract"),
                 "contract_files": listed[arm]}
        for c in cases:
            pdir = round_dir / arm / f"eval-{c['id']:02d}"
            pdir.mkdir(parents=True, exist_ok=True)
            packet = {k: v for k, v in c.items() if k not in WITHHELD}
            if not batches:
                packet.update(where)
            if present[arm]:
                names = [f"`{n}`" for c in present[arm] for n in comp_names[arm][c]]
                packet["contract_note"] = (
                    "Every file in contract_dir is part of the contract you are executing. "
                    f"Besides the skill's own files it holds {', '.join(names)}: the contract "
                    f"of {', '.join(f'`{c}`' for c in present[arm])}, which this skill cites for "
                    "rules it applies as its own. Where the contract says a rule lives in that "
                    "skill, it is in those files and binds you exactly as the skill's own text does.")
            if side[arm]:
                note = packet.get("contract_note")
                packet["contract_note"] = (note + " " if note else "") + _lazy_note(side[arm])
            if not batches:
                (pdir / "packet.json").write_text(
                    json.dumps(packet, indent=2) + "\n", encoding="utf-8")
            else:
                packets[c["id"]] = packet
            # The grading key sits beside the packet, not inside it. A reader is
            # given packet.json; a grader is given key.json and answer.md.
            key = {"id": c["id"], "name": c["name"],
                   "expected_output": c["expected_output"],
                   "assertions": c["assertions"]}
            if lazy_side_files:
                key["side_files"] = side[arm]
            (pdir / "key.json").write_text(json.dumps(key, indent=2) + "\n", encoding="utf-8")
        for n, group in enumerate(batches, 1):
            bdir = round_dir / arm / f"batch-{n:02d}"
            bdir.mkdir(parents=True, exist_ok=True)
            first = packets[group[0]["id"]]
            bp = dict(where)
            if "contract_note" in first:
                bp["contract_note"] = first["contract_note"]
            bp["instructions"] = (
                "Read the contract once, then answer each scenario below on its own, as if it "
                "were the only one. Put each answer under a heading `## eval <id>`, in the order "
                "given. No scenario's facts carry into another. Each section is a whole answer, "
                "graded without the others: whatever the contract or this packet asks for in or "
                "at the end of an answer goes inside every section, never once for them all.")
            bp["scenarios"] = [{k: v for k, v in packets[c["id"]].items() if k != "contract_note"}
                               for c in group]
            (bdir / "packet.json").write_text(json.dumps(bp, indent=2) + "\n", encoding="utf-8")

    (round_dir / "round.json").write_text(json.dumps({
        "skill": skill, "base": base, "arms": sorted(arms),
        "models": dict(zip(("old", "new"), model_arms)) if model_arms else None,
        "base_skill": base_skill if "old" in arms else None,
        "companions": {arm: present[arm] for arm in sorted(arms)},
        "scenarios": [c["id"] for c in cases],
        "lazy_side_files": {arm: side[arm] for arm in sorted(arms)} if lazy_side_files else None,
        "batches": [[c["id"] for c in g] for g in batches] or None,
        "prepared_at": datetime.now(timezone.utc).isoformat(),
        "single_arm_reason": single_arm_reason,
    }, indent=2) + "\n", encoding="utf-8")

    print(f"round: {_disp(round_dir)}")
    print(f"  skill      {skill}")
    print(f"  arms       {', '.join(sorted(arms))}")
    if model_arms:
        print(f"  models     old {model_arms[0]} · new {model_arms[1]} (one contract, the working tree)")
    if "old" in arms and base_skill != skill:
        print(f"  renamed    old arm read from skills/{base_skill}/ at {base}")
    print(f"  scenarios  {len(cases)}")
    if lazy_side_files:
        for arm in sorted(arms):
            print(f"  side files {arm}: {', '.join(side[arm]) or 'none'} (read on pointer)")
    for arm in sorted(arms):
        if companions:
            print(f"  companions {arm}: {', '.join(present[arm]) or 'none at this revision'}")
    if batches:
        print(f"  packets    {len(batches) * len(arms)} batches of up to {batch}  "
              "(batch-XX/packet.json for a reader; eval-XX/key.json for a grader)")
    else:
        print(f"  packets    {len(cases) * len(arms)}  (each: packet.json for a reader, key.json for a grader)")
    if single_arm_reason:
        print(f"\n  ONE ARM ONLY - {single_arm_reason}.")
        print("  The information in this method is the disagreement between arms, so treat")
        print("  these scores as a baseline for the next round, not as a result.")
    if model_arms:
        print("\nNext: run `claude -p --model <that arm's id>` on each packet.json (README, *Comparing")
        print("two models*), saving its JSON as served.json and the reply in it as answer.md")
    else:
        print("\nNext: dispatch one eval-reader agent per packet.json, save its reply to answer.md")
    print("beside it, then have one eval-grader agent grade answer.md against key.json, and save")
    print("its reply into grading.json.")
    if batches:
        print("Batched: grade each scenario's `## eval <id>` section of its batch's answer.md")
        print("against eval-XX/key.json, writing grading.json into eval-XX/.")
    return 0


def _served_problem(answer_dir: Path, model: str) -> str | None:
    """Why an answer can't be credited to `model`, or None where it can.

    served.json is the JSON result `claude -p --output-format json` prints. Its
    `modelUsage` has one entry per model that took part, so a run that fell back
    partway names two and is not this arm's answer. A run that ended in an error
    names its model too, over a reply that is the error's text.
    """
    try:
        result = json.loads((answer_dir / "served.json").read_text(encoding="utf-8"))
        served = sorted(result["modelUsage"])
        failed = result.get("is_error")
    except FileNotFoundError:
        return "no served.json"
    except (ValueError, KeyError, TypeError):
        return "served.json names no model"
    if failed:
        return "the run ended in an error"
    return None if served == [model] else f"served by {', '.join(served) or 'no model'}"


def score(round_dir: Path) -> int:
    meta_path = round_dir / "round.json"
    if not meta_path.exists():
        print(f"not an eval round: {round_dir}", file=sys.stderr)
        return 1
    meta = json.loads(meta_path.read_text(encoding="utf-8"))

    models = meta.get("models") or {}
    # A batched answer sits in its batch's directory, not the scenario's.
    answered_in = {sid: f"batch-{n:02d}" for n, group in enumerate(meta.get("batches") or [], 1)
                   for sid in group}

    results: dict[str, dict[int, list[bool]]] = {}
    missing: list[str] = []
    for arm in meta["arms"]:
        results[arm] = {}
        for sid in meta["scenarios"]:
            answer_dir = round_dir / arm / answered_in.get(sid, f"eval-{sid:02d}")
            if arm in models:
                problem = _served_problem(answer_dir, models[arm])
                if problem:
                    missing.append(f"{arm}/eval-{sid:02d} ({problem})")
                    continue
            g = round_dir / arm / f"eval-{sid:02d}" / "grading.json"
            if not g.exists():
                missing.append(f"{arm}/eval-{sid:02d}")
                continue
            # A packet run again leaves the last answer's grade beside the new one.
            if arm in models and (g.stat().st_mtime_ns
                                  < (answer_dir / "served.json").stat().st_mtime_ns):
                missing.append(f"{arm}/eval-{sid:02d} (graded before its answer was re-run)")
                continue
            gd = json.loads(g.read_text(encoding="utf-8"))
            exps = gd.get("expectations")
            if not isinstance(exps, list) or not exps:
                missing.append(f"{arm}/eval-{sid:02d} (no expectations array)")
                continue
            results[arm][sid] = [bool(e.get("passed")) for e in exps]

    for arm in meta["arms"]:
        graded = results[arm]
        total = sum(len(v) for v in graded.values())
        passed = sum(sum(v) for v in graded.values())
        rate = f"{passed}/{total}" + (f"  {passed / total:.0%}" if total else "")
        named = f" ({models[arm]})" if arm in models else ""
        print(f"{arm:>5}{named}: {len(graded)}/{len(meta['scenarios'])} scenarios graded · assertions {rate}")

    if len(meta["arms"]) == 2 and results.get("old") and results.get("new"):
        print("\nDisagreements — this is the whole point of the round:")
        any_diff = False
        for sid in meta["scenarios"]:
            o, n = results["old"].get(sid), results["new"].get(sid)
            if o is None or n is None or len(o) != len(n):
                continue
            for i, (a, b) in enumerate(zip(o, n)):
                if a != b:
                    any_diff = True
                    key = json.loads((round_dir / "new" / f"eval-{sid:02d}" / "key.json")
                                     .read_text(encoding="utf-8"))
                    moved = "REGRESSED" if a and not b else "gained"
                    print(f"  eval {sid:02d} ({key['name']}) assertion {i}: {moved}")
                    print(f"      {key['assertions'][i]}")
        if not any_diff:
            print("  none — the two models agree on every graded assertion." if models else
                  "  none — the rewrite changed no verdict on any graded assertion.")
    elif meta.get("single_arm_reason"):
        print(f"\nOne arm only ({meta['single_arm_reason']}) — baseline, not a result.")

    if missing:
        print(f"\nUngraded ({len(missing)}): {', '.join(missing[:8])}"
              + (" …" if len(missing) > 8 else ""))
        print("An ungraded scenario is not a passing one. Report it as ungraded.")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("prepare", help="materialise both arms and emit reader packets")
    p.add_argument("--skill", required=True)
    p.add_argument("--base", default=None,
                   help="ref for the old arm (default: origin/main); pass '' for a single-arm "
                        "baseline")
    p.add_argument("--model-arms", default=None, metavar="OLD_ID,NEW_ID",
                   help="compare two models, by full id, on the working tree's contract; "
                        "refused with --base")
    p.add_argument("--ids", default=None, help="comma-separated scenario ids (default: all)")
    p.add_argument("--out", default=None, help="round directory (default: a scratch path)")
    p.add_argument("--lazy-side-files", action="store_true",
                   help="tell readers to open a side file only where the contract sends them, "
                        "and to name each one they opened")
    p.add_argument("--batch", type=int, default=1,
                   help="scenarios per reader packet (default 1); a reader reads the contract "
                        "once per packet, so batching cuts the cost of a round")

    s = sub.add_parser("score", help="read grading.json files and report disagreements")
    s.add_argument("--round", required=True)

    a = ap.parse_args()
    if a.cmd == "prepare":
        ids = {int(x) for x in a.ids.split(",")} if a.ids else None
        out = Path(a.out) if a.out else Path("/tmp") / f"evals-{a.skill}-{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}"
        models = None
        if a.model_arms is not None:
            models = tuple(x.strip() for x in a.model_arms.split(","))
            if a.base is not None:
                p.error("--model-arms reads both arms from the working tree; drop --base")
        base = "origin/main" if a.base is None and models is None else a.base or None
        return prepare(a.skill, base, ids, out.resolve(), a.lazy_side_files,
                       max(1, a.batch), models)
    return score(Path(a.round).resolve())


if __name__ == "__main__":
    raise SystemExit(main())
