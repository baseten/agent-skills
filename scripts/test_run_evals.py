#!/usr/bin/env python3
"""Fixtures for run_evals.py's two guards.

Run from the repository root:

    python3 scripts/test_run_evals.py

Why this file exists: both guards fail silently and in the flattering
direction. A packet that leaks `expected_output` or the assertions produces a
reader grading its own answer, which looks like a clean sweep; a round that
counts an ungraded scenario as passing looks like a better result than it is.
Neither shows up as an error, so a green round is evidence about the tree and
none at all about the guards.

Each case is run twice: it must hold against the module intact, and must fail
against the same module with that one guard neutered and nothing else. A case
that holds either way is pinning nothing, and the file says so rather than
reporting a pass.

The last guard is about the tree instead: scripts/drift_set.json names scenarios
by id, and an id that no longer exists would silently shrink a drift round.
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load(withheld=None, companion_files=None, follow=None, extra=None, schemas=None,
          renames=None):
    """Load run_evals fresh, optionally with one guard neutered."""
    spec = importlib.util.spec_from_file_location(
        f"run_evals_{id(withheld)}_{id(companion_files)}_{follow}_{extra}_{schemas}_{renames}",
        ROOT / "scripts" / "run_evals.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if withheld is not None:
        mod.WITHHELD = withheld
    if companion_files is not None:
        mod.COMPANION_FILES = companion_files
    if follow is not None:
        mod.FOLLOW_RULE_CITATIONS = follow
    if extra is not None:
        mod.EXTRA_SKILL_FILES = extra
    if schemas is not None:
        mod.SCHEMA_FILES = schemas
    if renames is not None:
        mod.FOLLOW_RENAMES = renames
    return mod


def _load_edited(old: str, new: str):
    """Load run_evals with one line of its code replaced: that check, removed."""
    source = (ROOT / "scripts" / "run_evals.py").read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise SystemExit(f"test_run_evals.py: expected one {old!r} in run_evals.py, "
                         f"found {source.count(old)}; update the fixture")
    mod = types.ModuleType("run_evals_edited")
    mod.__file__ = str(ROOT / "scripts" / "run_evals.py")
    exec(compile(source.replace(old, new), mod.__file__, "exec"), mod.__dict__)
    return mod


def _fixture(tmp: Path) -> Path:
    """A skill directory with one scenario, as prepare() expects to find it."""
    skill = tmp / "skills" / "fixture-skill"
    (skill / "evals").mkdir(parents=True)
    (skill / "SKILL.md").write_text(
        "---\nname: fixture-skill\ndescription: fixture\n---\n\n# Fixture\n", encoding="utf-8")
    (skill / "evals" / "evals.json").write_text(json.dumps({
        "skill_name": "fixture-skill",
        "description": "fixture",
        "evals": [{
            "id": 0,
            "name": "the-name-telegraphs-the-verdict",
            "prompt": "Question: what do you do?",
            "expected_output": "THE ANSWER",
            "assertions": ["THE ASSERTION"],
        }],
    }), encoding="utf-8")
    return skill


def guard_packet_withholds_the_answer() -> list[str]:
    """A reader's packet must carry neither the answer nor a name hinting at it."""
    failures = []
    for label, withheld, expect_leak in (
        ("intact", None, False),
        ("guard neutered", (), True),
    ):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            mod = _load(withheld)
            mod.ROOT = tmp
            _fixture(tmp)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = mod.prepare("fixture-skill", None, None, tmp / "round")
            if rc != 0:
                failures.append(f"{label}: prepare returned {rc}")
                continue
            packet = json.loads((tmp / "round" / "new" / "eval-00" / "packet.json").read_text())
            leaked = [k for k in ("expected_output", "assertions", "name") if k in packet]
            if expect_leak and not leaked:
                failures.append(
                    "guard neutered but the packet still withheld the answer — "
                    "WITHHELD is not what keeps it out, so this case pins nothing")
            if not expect_leak and leaked:
                failures.append(f"intact module leaked {leaked} into the reader's packet")
            # The key must carry it either way, or the grader has nothing to grade.
            key = json.loads((tmp / "round" / "new" / "eval-00" / "key.json").read_text())
            if key.get("expected_output") != "THE ANSWER" or key.get("assertions") != ["THE ASSERTION"]:
                failures.append(f"{label}: key.json does not carry the grading material")
    return failures


def guard_ungraded_is_not_passing() -> list[str]:
    """score() must report an ungraded scenario, not silently omit it."""
    failures = []
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        mod = _load()
        mod.ROOT = tmp
        _fixture(tmp)
        rd = tmp / "round"
        with contextlib.redirect_stdout(io.StringIO()):
            mod.prepare("fixture-skill", None, None, rd)
        # No grading.json written at all.
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = mod.score(rd)
        out = buf.getvalue()
        if rc != 0:
            failures.append(f"score returned {rc} on an ungraded round")
        if "Ungraded" not in out:
            failures.append("score did not report the ungraded scenario as ungraded")
        if "0/0" not in out and "scenarios graded" not in out:
            failures.append("score did not report how many scenarios were graded")
    return failures


def guard_single_arm_is_labelled() -> list[str]:
    """A skill absent from the base ref has no old arm, and must be said so."""
    failures = []
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        mod = _load()
        mod.ROOT = tmp
        _fixture(tmp)
        rd = tmp / "round"
        # ROOT is not a git repo, so _git_show returns None: the new-skill case.
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.prepare("fixture-skill", "origin/main", None, rd)
        meta = json.loads((rd / "round.json").read_text())
        if meta["arms"] != ["new"]:
            failures.append(f"expected a single arm, got {meta['arms']}")
        if not meta.get("single_arm_reason"):
            failures.append("single-arm round carries no reason, so a reader cannot tell")
        if "ONE ARM ONLY" not in buf.getvalue():
            failures.append("prepare did not say the round has one arm")
    return failures


def _git(tmp: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=fixture", "-c", "user.email=fixture@example.invalid",
         "-c", "commit.gpgsign=false", *args],
        cwd=tmp, check=True, capture_output=True)


def _companion_fixture(tmp: Path) -> None:
    """A skill citing two companions: one present at the base, one added since.

    Committed state is the base: the skill, and `early-companion` at v1. The
    working tree then moves `early-companion` to v2 and adds `late-companion`,
    which the base never had.
    """
    skill = _fixture(tmp)
    data = json.loads((skill / "evals" / "evals.json").read_text())
    data["companions"] = ["early-companion", "late-companion"]
    (skill / "evals" / "evals.json").write_text(json.dumps(data), encoding="utf-8")
    early = tmp / "skills" / "early-companion"
    early.mkdir(parents=True)
    (early / "SKILL.md").write_text("early v1\n", encoding="utf-8")
    (early / "NOTES.md").write_text("early notes v1\n", encoding="utf-8")
    _git(tmp, "init", "-q")
    _git(tmp, "add", "-A")
    _git(tmp, "commit", "-q", "-m", "base")
    (early / "SKILL.md").write_text("early v2\n", encoding="utf-8")
    late = tmp / "skills" / "late-companion"
    late.mkdir(parents=True)
    (late / "SKILL.md").write_text("late v2\n", encoding="utf-8")
    (late / "NOTES.md").write_text("late notes v2\n", encoding="utf-8")


def guard_companions_join_the_contract() -> list[str]:
    """Each arm carries its own revision of every companion, and the reader is told.

    A contract that defers a rule to another skill reads, without that skill's
    files beside it, as a contract that lost the rule - so a moved rule would
    score as a regression in the new arm and the old arm alike.
    """
    failures = []
    for label, companion_files, expect_files in (
        ("intact", None, True),
        ("guard neutered", (), False),
    ):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            mod = _load(companion_files=companion_files)
            mod.ROOT = tmp
            _companion_fixture(tmp)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = mod.prepare("fixture-skill", "HEAD", None, tmp / "round")
            if rc != 0:
                failures.append(f"{label}: prepare returned {rc}")
                continue
            new_c = tmp / "round" / "new" / "contract"
            old_c = tmp / "round" / "old" / "contract"

            def read(p: Path) -> str | None:
                return p.read_text() if p.exists() else None

            got = {
                "new early": read(new_c / "early-companion-SKILL.md"),
                "new early notes": read(new_c / "early-companion-NOTES.md"),
                "new late": read(new_c / "late-companion-SKILL.md"),
                "old early": read(old_c / "early-companion-SKILL.md"),
                "old early notes": read(old_c / "early-companion-NOTES.md"),
            }
            want = {
                "new early": "early v2\n", "new early notes": "early notes v1\n",
                "new late": "late v2\n", "old early": "early v1\n",
                "old early notes": "early notes v1\n",
            }
            if expect_files:
                for k, v in want.items():
                    if got[k] != v:
                        failures.append(f"{label}: {k} is {got[k]!r}, expected {v!r}")
                if (old_c / "late-companion-SKILL.md").exists():
                    failures.append(
                        f"{label}: old arm carries a companion the base never had")
                packet = json.loads((tmp / "round" / "new" / "eval-00" / "packet.json").read_text())
                if "late-companion-SKILL.md" not in packet.get("contract_note", ""):
                    failures.append(f"{label}: the reader packet does not say the companion files are contract")
            elif any(v is not None for v in got.values()):
                failures.append(
                    "guard neutered but companion files still reached the contract — "
                    "COMPANION_FILES is not what puts them there, so this case pins nothing")
    return failures


def _chain_fixture(tmp: Path) -> None:
    """The skill cites rule a, which cites b; its companion cites c, which cites d.

    No references/ directory exists, as on a clean checkout: every reference has
    to be rebuilt from rules/, per arm. Committed as the base so both arms have it.
    """
    skill = _fixture(tmp)
    (skill / "SKILL.md").write_text(
        "---\nname: fixture-skill\ndescription: fixture\n---\n\nApply `references/a.md`.\n",
        encoding="utf-8")
    data = json.loads((skill / "evals" / "evals.json").read_text())
    data["companions"] = ["chain-companion"]
    (skill / "evals" / "evals.json").write_text(json.dumps(data), encoding="utf-8")
    comp = tmp / "skills" / "chain-companion"
    comp.mkdir(parents=True)
    (comp / "SKILL.md").write_text("Apply `references/c.md`.\n", encoding="utf-8")
    rules = tmp / "rules"
    rules.mkdir()
    (rules / "a.md").write_text("# a\n\nDefers to `references/b.md`.\n", encoding="utf-8")
    (rules / "b.md").write_text("# b\n", encoding="utf-8")
    (rules / "c.md").write_text("# c\n\nDefers to `references/d.md`.\n", encoding="utf-8")
    (rules / "d.md").write_text("# d\n", encoding="utf-8")
    _git(tmp, "init", "-q")
    _git(tmp, "add", "-A")
    _git(tmp, "commit", "-q", "-m", "base")


def guard_rule_citations_join_the_contract() -> list[str]:
    """A rule cited by a rule reaches the reader, for the skill and its companions.

    Without it a reader holds rule a's pointer to b and no b, in both arms, so
    the comparison agrees on a contract no installed skill actually has.
    """
    failures = []
    for label, follow, expect_chain in (("intact", None, True), ("guard neutered", False, False)):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            mod = _load(follow=follow)
            mod.ROOT = tmp
            _chain_fixture(tmp)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = mod.prepare("fixture-skill", "HEAD", None, tmp / "round")
            if rc != 0:
                failures.append(f"{label}: prepare returned {rc}")
                continue
            for arm in ("new", "old"):
                c = tmp / "round" / arm / "contract"
                for direct in ("a.md", "c.md"):
                    if not (c / direct).exists():
                        failures.append(f"{label}: {arm} arm lacks directly cited {direct}")
                chained = [n for n in ("b.md", "d.md") if (c / n).exists()]
                if expect_chain and len(chained) != 2:
                    failures.append(
                        f"{label}: {arm} arm carries {chained} of the rule-cited b.md "
                        "(skill) and d.md (companion)")
                if not expect_chain and chained:
                    failures.append(
                        "guard neutered but rule-cited references still reached the "
                        "contract — FOLLOW_RULE_CITATIONS is not what puts them there, "
                        "so this case pins nothing")
    return failures


def _extra_fixture(tmp: Path) -> None:
    """A skill and its companion, each with a tier-specific file beside SKILL.md.

    The base has both files at v1; the working tree moves them to v2.
    """
    skill = _fixture(tmp)
    data = json.loads((skill / "evals" / "evals.json").read_text())
    data["companions"] = ["extra-companion"]
    (skill / "evals" / "evals.json").write_text(json.dumps(data), encoding="utf-8")
    (skill / "runtime-x.md").write_text("skill extra v1\n", encoding="utf-8")
    comp = tmp / "skills" / "extra-companion"
    comp.mkdir(parents=True)
    (comp / "SKILL.md").write_text("companion v1\n", encoding="utf-8")
    (comp / "runtime-y.md").write_text("companion extra v1\n", encoding="utf-8")
    _git(tmp, "init", "-q")
    _git(tmp, "add", "-A")
    _git(tmp, "commit", "-q", "-m", "base")
    (skill / "runtime-x.md").write_text("skill extra v2\n", encoding="utf-8")
    (comp / "runtime-y.md").write_text("companion extra v2\n", encoding="utf-8")


def guard_extra_skill_files_join_the_contract() -> list[str]:
    """A top-level .md beside SKILL.md reaches both arms, per revision.

    bootstrap.sh installs the whole skill directory, so a file a SKILL.md tells
    its reader to load on one tier is contract. Dropped from a round, both arms
    hold a pointer to nothing and agree on a contract no installed skill has.
    """
    failures = []
    for label, extra, expect in (("intact", None, True), ("guard neutered", False, False)):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            mod = _load(extra=extra)
            mod.ROOT = tmp
            _extra_fixture(tmp)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = mod.prepare("fixture-skill", "HEAD", None, tmp / "round")
            if rc != 0:
                failures.append(f"{label}: prepare returned {rc}")
                continue
            want = {
                ("new", "runtime-x.md"): "skill extra v2\n",
                ("old", "runtime-x.md"): "skill extra v1\n",
                ("new", "extra-companion-runtime-y.md"): "companion extra v2\n",
                ("old", "extra-companion-runtime-y.md"): "companion extra v1\n",
            }
            for (arm, name), v in want.items():
                p = tmp / "round" / arm / "contract" / name
                got = p.read_text() if p.exists() else None
                if expect and got != v:
                    failures.append(f"{label}: {arm}/{name} is {got!r}, expected {v!r}")
                if not expect and got is not None:
                    failures.append(
                        "guard neutered but a top-level skill file still reached the "
                        "contract — EXTRA_SKILL_FILES is not what puts it there, so "
                        "this case pins nothing")
            if expect:
                packet = json.loads((tmp / "round" / "new" / "eval-00" / "packet.json").read_text())
                if "extra-companion-runtime-y.md" not in packet.get("contract_note", ""):
                    failures.append(f"{label}: the packet does not name the companion's extra file as contract")
    return failures


def guard_lazy_side_files_are_read_on_pointer() -> list[str]:
    """Under --lazy-side-files a reader is told to open a side file only when sent.

    By default every side file is announced as contract, so a reader holds a
    moved rule whether or not the pointer to it ever fired, and a round can never
    catch a missed pointer. The lazy note must name every side file, of the skill
    and of each companion, leave the entry points out, and require the answer to
    say which side files it opened and what sent it there.
    """
    failures = []
    for label, lazy, expect in (("intact", True, True), ("guard neutered", False, False)):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            mod = _load()
            mod.ROOT = tmp
            _extra_fixture(tmp)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = mod.prepare("fixture-skill", "HEAD", None, tmp / "round", lazy)
            if rc != 0:
                failures.append(f"{label}: prepare returned {rc}")
                continue
            for arm in ("new", "old"):
                d = tmp / "round" / arm / "eval-00"
                note = json.loads((d / "packet.json").read_text()).get("contract_note", "")
                key = json.loads((d / "key.json").read_text())
                told = "Side files opened" in note and "Read `SKILL.md` first" in note
                if not expect:
                    if told or "side_files" in key:
                        failures.append(
                            "guard neutered but the reader was still told to read side files "
                            "on pointer — the flag is not what puts the note there, so this "
                            "case pins nothing")
                    continue
                if not told:
                    failures.append(f"{label}: {arm} packet does not carry the read-on-pointer note")
                for name in ("`runtime-x.md`", "`extra-companion-runtime-y.md`"):
                    if name not in note:
                        failures.append(f"{label}: {arm} note does not name {name} as a side file")
                listed = note.split("Side files in contract_dir:", 1)[-1].split(". Read", 1)[0]
                for entry in ("`SKILL.md`", "`extra-companion-SKILL.md`", "`NOTES.md`"):
                    if entry in listed:
                        failures.append(f"{label}: {arm} note lists the entry point {entry} as a side file")
                if key.get("side_files") != ["runtime-x.md", "extra-companion-runtime-y.md"]:
                    failures.append(f"{label}: {arm} key.json side_files is {key.get('side_files')!r}")
    return failures


def guard_batch_packets_hold_one_arm() -> list[str]:
    """A batched packet carries each scenario once, and nothing of the other arm.

    The second arm's packets were built from cases still holding the first arm's
    packet, so one arm's reader got every prompt twice and the other arm's
    contract note. The lists of files must also name what is really there: a
    reader limited to Read cannot list the directory.
    """
    failures = []
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        mod = _load()
        mod.ROOT = tmp
        _extra_fixture(tmp)
        evals = tmp / "skills" / "fixture-skill" / "evals" / "evals.json"
        data = json.loads(evals.read_text())
        data["evals"].append({**data["evals"][0], "id": 1})
        evals.write_text(json.dumps(data), encoding="utf-8")
        (tmp / "skills" / "fixture-skill" / "only-new.md").write_text("new\n", encoding="utf-8")
        for batch, packet_dir in ((2, "batch-01"), (1, "eval-00")):
            with contextlib.redirect_stdout(io.StringIO()):
                rc = mod.prepare("fixture-skill", "HEAD", None, tmp / "round", True, batch)
            if rc != 0:
                failures.append(f"batch {batch}: prepare returned {rc}")
                continue
            for arm in ("new", "old"):
                packet = json.loads((tmp / "round" / arm / packet_dir / "packet.json").read_text())
                contract = Path(packet["contract_dir"])
                if not contract.is_absolute() or contract.parent.name != arm:
                    failures.append(f"batch {batch}: {arm} contract_dir is {contract}")
                there = sorted(str(f.relative_to(contract)) for f in contract.rglob("*") if f.is_file())
                if packet.get("contract_files") != there:
                    failures.append(f"batch {batch}: {arm} contract_files is {packet.get('contract_files')!r}, "
                                    f"the directory holds {there!r}")
                if arm == "old" and "only-new.md" in json.dumps(packet):
                    failures.append(f"batch {batch}: the old arm's packet names a file only the new arm has")
                for sc in packet.get("scenarios", []):
                    if set(sc) != {"id", "prompt"}:
                        failures.append(f"batch {batch}: {arm} scenario {sc.get('id')} carries {sorted(sc)}")
    return failures


def _schema_fixture(tmp: Path) -> None:
    """A skill and its companion, each with a file in `schemas/`, v1 at the base and v2 now."""
    skill = _fixture(tmp)
    data = json.loads((skill / "evals" / "evals.json").read_text())
    data["companions"] = ["schema-companion"]
    (skill / "evals" / "evals.json").write_text(json.dumps(data), encoding="utf-8")
    (skill / "schemas").mkdir()
    (skill / "schemas" / "out.md").write_text("skill schema v1\n", encoding="utf-8")
    (skill / "schemas" / "out.json").write_text('{"v": 1}\n', encoding="utf-8")
    comp = tmp / "skills" / "schema-companion"
    (comp / "schemas").mkdir(parents=True)
    (comp / "SKILL.md").write_text("companion v1\n", encoding="utf-8")
    (comp / "schemas" / "fields.md").write_text("companion schema v1\n", encoding="utf-8")
    _git(tmp, "init", "-q")
    _git(tmp, "add", "-A")
    _git(tmp, "commit", "-q", "-m", "base")
    (skill / "schemas" / "out.md").write_text("skill schema v2\n", encoding="utf-8")
    (skill / "schemas" / "out.json").write_text('{"v": 2}\n', encoding="utf-8")
    (comp / "schemas" / "fields.md").write_text("companion schema v2\n", encoding="utf-8")


def guard_schema_files_join_the_contract() -> list[str]:
    """A file in a skill's schemas/ reaches both arms, per revision, at schemas/<name>.

    bootstrap.sh installs the whole skill directory, and a SKILL.md that moved a
    field list into schemas/ cites it by that path. Dropped from a round, both
    arms hold a pointer to nothing; flattened, the citation does not resolve.
    """
    failures = []
    for label, schemas, expect in (("intact", None, True), ("guard neutered", False, False)):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            mod = _load(schemas=schemas)
            mod.ROOT = tmp
            _schema_fixture(tmp)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = mod.prepare("fixture-skill", "HEAD", None, tmp / "round")
            if rc != 0:
                failures.append(f"{label}: prepare returned {rc}")
                continue
            want = {
                ("new", "schemas/out.md"): "skill schema v2\n",
                ("old", "schemas/out.md"): "skill schema v1\n",
                ("new", "schemas/out.json"): '{"v": 2}\n',
                ("old", "schemas/out.json"): '{"v": 1}\n',
                ("new", "schema-companion-schemas/fields.md"): "companion schema v2\n",
                ("old", "schema-companion-schemas/fields.md"): "companion schema v1\n",
            }
            for (arm, name), v in want.items():
                p = tmp / "round" / arm / "contract" / name
                got = p.read_text() if p.exists() else None
                if expect and got != v:
                    failures.append(f"{label}: {arm}/{name} is {got!r}, expected {v!r}")
                if not expect and got is not None:
                    failures.append(
                        "guard neutered but a schemas/ file still reached the contract — "
                        "SCHEMA_FILES is not what puts it there, so this case pins nothing")
    return failures


def _rename_fixture(tmp: Path) -> None:
    """A skill committed as `old-name`, then moved to `fixture-skill` and reworded."""
    _fixture(tmp)
    skill = tmp / "skills" / "fixture-skill"
    (skill / "SKILL.md").write_text(
        "---\nname: old-name\ndescription: fixture\n---\n\n# Old\n\n"
        + "A line the rename leaves alone.\n" * 20, encoding="utf-8")
    (skill / "NOTES.md").write_text("old notes\n" + "unchanged\n" * 20, encoding="utf-8")
    (tmp / "skills" / "fixture-skill").rename(tmp / "skills" / "old-name")
    _git(tmp, "init", "-q")
    _git(tmp, "add", "-A")
    _git(tmp, "commit", "-q", "-m", "base")
    _git(tmp, "mv", "skills/old-name", "skills/fixture-skill")
    skill_md = skill / "SKILL.md"
    skill_md.write_text(skill_md.read_text().replace("old-name", "fixture-skill")
                        .replace("# Old", "# New"), encoding="utf-8")


def guard_a_renamed_skill_keeps_its_old_arm() -> list[str]:
    """A skill renamed since the base is compared against its old directory.

    Without this the base has no SKILL.md under the new name and the round
    drops to one arm - a baseline, not a result - for exactly the change that
    most needs the comparison to show nothing moved.
    """
    failures = []
    for label, renames, expect in (("intact", None, True), ("guard neutered", False, False)):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            mod = _load(renames=renames)
            mod.ROOT = tmp
            _rename_fixture(tmp)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = mod.prepare("fixture-skill", "HEAD", None, tmp / "round")
            if rc != 0:
                failures.append(f"{label}: prepare returned {rc}")
                continue
            meta = json.loads((tmp / "round" / "round.json").read_text())
            old_md = tmp / "round" / "old" / "contract" / "SKILL.md"
            old_notes = tmp / "round" / "old" / "contract" / "NOTES.md"
            if expect:
                if meta["arms"] != ["new", "old"]:
                    failures.append(f"{label}: arms are {meta['arms']}, expected both")
                elif "# Old" not in old_md.read_text():
                    failures.append(f"{label}: the old arm's SKILL.md is not the base's")
                elif not old_notes.exists():
                    failures.append(f"{label}: the old arm dropped the base's NOTES.md")
                if meta.get("base_skill") != "old-name":
                    failures.append(f"{label}: round.json records base_skill "
                                    f"{meta.get('base_skill')!r}, expected 'old-name'")
            elif meta["arms"] != ["new"]:
                failures.append(
                    "guard neutered but the old arm was still found — "
                    "FOLLOW_RENAMES is not what finds it, so this case pins nothing")
    return failures


OLD_ID, NEW_ID = "claude-fixture-1-0", "claude-fixture-1-1"


def _model_round(mod, tmp: Path, out: str = "round", batch: int = 1) -> int:
    """Prepare a model round over a skill whose tree has moved on from its base."""
    mod.ROOT = tmp
    if not (tmp / "skills").exists():
        _companion_fixture(tmp)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return mod.prepare("fixture-skill", None, None, tmp / out, batch=batch,
                           model_arms=(OLD_ID, NEW_ID))


def guard_model_arms_share_one_contract() -> list[str]:
    """Between two models the contract is the constant: both arms are the working tree."""
    failures = []
    shared = 'revision = {arm: "new" if model_arms else arm for arm in arms}'
    for label, mod, expect in (
        ("intact", _load(), True),
        ("guard neutered", _load_edited(shared, "revision = {arm: arm for arm in arms}"), False),
    ):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            try:
                rc = _model_round(mod, tmp)
            except TypeError:
                rc = None  # the old arm read from git, at a base that was never given
            arms = {}
            for arm in ("new", "old"):
                c = tmp / "round" / arm / "contract"
                arms[arm] = {str(f.relative_to(c)): f.read_text() for f in c.rglob("*") if f.is_file()}
            same = rc == 0 and arms["new"] == arms["old"] and "early v2\n" in arms["old"].values()
            if expect and not same:
                failures.append(f"{label}: the arms' contracts differ, or are not the working tree's")
            if not expect and same:
                failures.append("guard neutered but both arms still read the working tree, "
                                "so this case pins nothing")
            if expect and rc == 0:
                meta = json.loads((tmp / "round" / "round.json").read_text())
                if meta.get("models") != {"old": OLD_ID, "new": NEW_ID} or meta["single_arm_reason"]:
                    failures.append(f"{label}: round.json records {meta.get('models')!r}")
    return failures


def guard_no_packet_or_key_names_a_model() -> list[str]:
    """Neither reader nor grader may learn which model an arm is.

    A packet carries its contract's absolute path, so a round directory named
    after a model would put the id in every packet: prepare refuses it.
    """
    failures = []
    refusal = "if any(m in str(round_dir.resolve()) for m in model_arms):"
    for label, mod, expect_leak in (
        ("intact", _load(), False),
        ("guard neutered", _load_edited(refusal, "if False:"), True),
    ):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            for out, batch in (("round", 1), ("round-batched", 2), (f"round-{NEW_ID}", 1)):
                rc = _model_round(mod, tmp, out, batch)
                if out.startswith("round-claude") and not expect_leak and rc == 0:
                    failures.append(f"{label}: accepted a round directory named after a model")
                if not out.startswith("round-claude") and rc != 0:
                    failures.append(f"{label}: prepare returned {rc}")
            leaks = [f for name in ("packet.json", "key.json") for f in tmp.rglob(name)
                     if OLD_ID in f.read_text() or NEW_ID in f.read_text()]
            if leaks and not expect_leak:
                failures.append(f"{label}: {leaks[0].relative_to(tmp)} names a model")
            if expect_leak and not leaks:
                failures.append("guard neutered but no packet names a model, so this case pins nothing")
    return failures


def guard_model_arms_refuse_a_base() -> list[str]:
    """An explicit --base would compare two contracts and two models at once."""
    failures = []
    check = "if a.base is not None:"
    for label, load, expect in (
        ("intact", _load, True),
        ("guard neutered", lambda: _load_edited(check, "if False:"), False),
    ):
        for base in ("HEAD", ""):
            with tempfile.TemporaryDirectory() as td:
                tmp = Path(td)
                mod = load()
                mod.ROOT = tmp
                _companion_fixture(tmp)
                argv, sys.argv = sys.argv, [
                    "run_evals.py", "prepare", "--skill", "fixture-skill", "--base", base,
                    "--model-arms", f"{OLD_ID},{NEW_ID}", "--out", str(tmp / "round")]
                try:
                    with contextlib.redirect_stdout(io.StringIO()), \
                            contextlib.redirect_stderr(io.StringIO()):
                        rc = mod.main()
                except SystemExit as e:
                    rc = e.code
                finally:
                    sys.argv = argv
                if expect and (rc == 0 or (tmp / "round").exists()):
                    failures.append(f"{label}: --model-arms accepted --base {base!r}")
                if not expect and rc != 0:
                    failures.append("guard neutered but --base was still refused, "
                                    "so this case pins nothing")
    # An alias names whichever release is newest, so it can't name the older one.
    for ids in (("opus", NEW_ID), (NEW_ID, NEW_ID), (NEW_ID,)):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            mod = _load()
            mod.ROOT = tmp
            _fixture(tmp)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                if mod.prepare("fixture-skill", None, None, tmp / "round", model_arms=ids) == 0:
                    failures.append(f"accepted {ids} as two full model ids")
    return failures


def guard_an_answer_counts_only_for_the_model_that_gave_it() -> list[str]:
    """A missing, wrong, mixed or failed served.json leaves the scenario ungraded.

    The CLI can fall back to another model and still answer, and an arm answered
    by the other arm's model agrees with it by construction.
    """
    failures = []
    good = {"modelUsage": {OLD_ID: {}}, "is_error": False}
    cases = (
        ("right", good, None),
        ("missing", None, "no served.json"),
        ("wrong", {"modelUsage": {NEW_ID: {}}}, f"served by {NEW_ID}"),
        ("fell back", {"modelUsage": {OLD_ID: {}, NEW_ID: {}}}, "served by"),
        ("failed", {**good, "is_error": True}, "ended in an error"),
        ("unreadable", {"result": "x"}, "names no model"),
    )
    call = "                if problem:\n"
    for label, load, intact in (
        ("intact", _load, True),
        ("guard neutered", lambda: _load_edited(call, "                if False:\n"), False),
    ):
        for batch, answer_dir in ((1, "eval-00"), (2, "batch-01")):
            for case, served, reason in cases:
                with tempfile.TemporaryDirectory() as td:
                    tmp = Path(td)
                    mod = load()
                    if _model_round(mod, tmp, batch=batch) != 0:
                        failures.append(f"{label}: prepare failed")
                        continue
                    rd = tmp / "round"
                    (rd / "new" / answer_dir / "served.json").write_text(
                        json.dumps({"modelUsage": {NEW_ID: {}}}))
                    if served is not None:
                        (rd / "old" / answer_dir / "served.json").write_text(json.dumps(served))
                    for arm in ("old", "new"):
                        (rd / arm / "eval-00" / "grading.json").write_text(
                            json.dumps({"expectations": [{"passed": True}]}))
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        mod.score(rd)
                    out = buf.getvalue()
                    where = f"{label}, batch {batch}, {case}"
                    counted = f"old ({OLD_ID}): 1/1 scenarios graded" in out
                    if f"new ({NEW_ID}): 1/1 scenarios graded" not in out:
                        failures.append(f"{where}: the new arm's model or score is not printed")
                    if intact and reason and (counted or reason not in out):
                        failures.append(f"{where}: counted, or not reported as {reason!r}")
                    if (reason is None or not intact) and not counted:
                        failures.append(f"{where}: a graded answer was not counted")
    return failures


def guard_a_stale_grade_is_not_counted() -> list[str]:
    """A packet run again has a new answer, and the grade beside it is the old one's.

    Without this, a scenario re-run because the wrong model answered would keep
    the wrong model's grade, now under a served.json that names the right one.
    """
    failures = []
    check = "if arm in models and (g.stat().st_mtime_ns"
    for label, load, expect in (
        ("intact", _load, True),
        ("guard neutered", lambda: _load_edited(check, "if False and (g.stat().st_mtime_ns"), False),
    ):
        for batch, answer_dir in ((1, "eval-00"), (2, "batch-01")):
            with tempfile.TemporaryDirectory() as td:
                tmp = Path(td)
                mod = load()
                _model_round(mod, tmp, batch=batch)
                rd = tmp / "round"
                grade, served = (rd / "old" / "eval-00" / "grading.json",
                                 rd / "old" / answer_dir / "served.json")
                grade.write_text(json.dumps({"expectations": [{"passed": True}]}))
                served.write_text(json.dumps({"modelUsage": {OLD_ID: {}}}))
                os.utime(grade, (1000, 1000))
                os.utime(served, (2000, 2000))
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    mod.score(rd)
                stale = "graded before its answer was re-run" in buf.getvalue()
                if expect and not stale:
                    failures.append(f"{label}, batch {batch}: a grade older than its answer was counted")
                if not expect and stale:
                    failures.append("guard neutered but the stale grade was still refused, "
                                    "so this case pins nothing")
    return failures


def _absent_from_evals(drift: dict) -> list[str]:
    """Every scenario a drift set names that no evals.json has."""
    absent = []
    for role, skills in drift.items():
        if role.startswith("_"):
            continue
        for skill, ids in skills.items():
            path = ROOT / "skills" / skill / "evals" / "evals.json"
            data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
            have = {c["id"] for c in (data if isinstance(data, list) else data["evals"])}
            absent += [f"{skill}#{i}" for i in ids if i not in have]
    return absent


def guard_the_drift_set_names_real_scenarios() -> list[str]:
    """prepare drops an id it can't find, so a renumbered scenario leaves unseen."""
    drift = json.loads((ROOT / "scripts" / "drift_set.json").read_text(encoding="utf-8"))
    failures = [f"drift_set.json names {a}, which does not exist" for a in _absent_from_evals(drift)]
    for broken in ({"sonnet": {"swarm": [10 ** 6]}}, {"opus": {"no-such-skill": [0]}}):
        if len(_absent_from_evals(broken)) != 1:
            failures.append(f"{broken} was not reported, so this case pins nothing")
    return failures


GUARDS = (
    ("packet withholds the answer", guard_packet_withholds_the_answer),
    ("ungraded is not passing", guard_ungraded_is_not_passing),
    ("single arm is labelled", guard_single_arm_is_labelled),
    ("companions join the contract", guard_companions_join_the_contract),
    ("rule citations join the contract", guard_rule_citations_join_the_contract),
    ("extra skill files join the contract", guard_extra_skill_files_join_the_contract),
    ("lazy side files are read on pointer", guard_lazy_side_files_are_read_on_pointer),
    ("schema files join the contract", guard_schema_files_join_the_contract),
    ("a renamed skill keeps its old arm", guard_a_renamed_skill_keeps_its_old_arm),
    ("a batched packet holds one arm, once", guard_batch_packets_hold_one_arm),
    ("two models share one contract", guard_model_arms_share_one_contract),
    ("no packet or key names a model", guard_no_packet_or_key_names_a_model),
    ("model arms refuse a base", guard_model_arms_refuse_a_base),
    ("an answer counts only for the model that gave it",
     guard_an_answer_counts_only_for_the_model_that_gave_it),
    ("a stale grade is not counted", guard_a_stale_grade_is_not_counted),
    ("the drift set names real scenarios", guard_the_drift_set_names_real_scenarios),
)


def main() -> int:
    bad = 0
    for name, fn in GUARDS:
        failures = fn()
        if failures:
            bad += 1
            print(f"FAIL  {name}")
            for f in failures:
                print(f"        {f}")
        else:
            print(f"ok    {name}")
    print(f"\n{len(GUARDS)} guard(s) checked · {bad} failure(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
