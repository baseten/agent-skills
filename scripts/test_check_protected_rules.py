#!/usr/bin/env python3
"""Fixtures for check_protected_rules.py.

Run from the repository root:

    python3 scripts/test_check_protected_rules.py

The check runs in CI against a tree already wired correctly, so a green result
there says nothing about whether its guards can fail. Each fixture builds a
scratch repository, breaks it one way, and requires the named error.
"""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHECK = "scripts/check_protected_rules.py"

CLAUDE = """# Rules

## Protected rules

1. **Never do *this thing*, even once.** `rules/one.md`, *First*, *Bold lead*;
   `probe`, *Budgets*, step 2; `probe`, `side.md`.
2. **Only `probe` acts.** `rules/one.md`; `probe`, its opening paragraph.

**After the list**, `rules/one.md`, *Second*, is no home.

## Next
"""
RULE = """# One

## First

old first

### Under first

nested

## Second

old second

**Bold lead.** old bold

**Another.** other
"""
SKILL = """# Probe

opening text

## Budgets

```bash
## Not a heading
```
budget text

## Other
"""
ENTRIES = [
    {"rule": 1, "homes": [{"path": "rules/one.md", "section": "First"},
                          {"path": "rules/one.md", "section": "Bold lead"},
                          {"path": "skills/probe/SKILL.md", "section": "Budgets"},
                          {"path": "skills/probe/side.md"}],
     "evals": {"probe": [0, 1]}},
    {"rule": 2, "condition": "acting",
     "homes": [{"path": "rules/one.md"},
               {"path": "skills/probe/SKILL.md", "section": "(opening)"}],
     "evals": {"probe": [2]}},
]

failures = 0


def git(tree: pathlib.Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com",
                    "-c", "commit.gpgsign=false", *args],
                   cwd=tree, check=True, capture_output=True)


def run(edits: dict[str, tuple[str, str] | None], entries=None, *args: str) -> tuple[int, str]:
    """Build the scratch repository, apply `edits` after its base commit, run."""
    with tempfile.TemporaryDirectory() as tmp:
        tree = pathlib.Path(tmp)
        files = {
            CHECK: (ROOT / CHECK).read_text(encoding="utf-8"),
            "scripts/protected_rules.json": json.dumps({"entries": entries or ENTRIES}),
            "CLAUDE.md": CLAUDE,
            "rules/one.md": RULE,
            "skills/probe/SKILL.md": SKILL,
            "skills/probe/side.md": "# Side\n",
            "skills/probe/evals/evals.json": json.dumps(
                {"evals": [{"id": n} for n in range(3)]}),
        }
        for rel, body in files.items():
            (tree / rel).parent.mkdir(parents=True, exist_ok=True)
            (tree / rel).write_text(body, encoding="utf-8")
        git(tree, "init", "-q")
        git(tree, "add", "-A")
        git(tree, "commit", "-qm", "base")
        git(tree, "branch", "base")
        for rel, edit in edits.items():
            if edit is None:
                (tree / rel).unlink()
                continue
            text = (tree / rel).read_text(encoding="utf-8")
            assert edit[0] in text, f"fixture edit matches nothing: {edit[0]!r}"
            (tree / rel).write_text(text.replace(*edit), encoding="utf-8")
        r = subprocess.run([sys.executable, CHECK, *args], cwd=tree,
                           capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr


def expect(name: str, got: tuple[int, str], code: int,
           *present: str, absent: tuple[str, ...] = ()) -> None:
    global failures
    ok = got[0] == code and all(p in got[1] for p in present) \
        and not any(a in got[1] for a in absent)
    print(f"{'ok  ' if ok else 'FAIL'} {name}")
    if not ok:
        failures += 1
        print(f"     exit {got[0]}, wanted {code}\n{got[1]}")


def changed(rule: int, **fields) -> list[dict]:
    return [{**e, **fields} if e["rule"] == rule else e for e in ENTRIES]


expect("a correct tree passes", run({}), 0, "2 protected rules")
expect("a missing home file fails", run({"skills/probe/side.md": None}), 1,
       "rule 1: no such home: skills/probe/side.md")
expect("a missing heading fails", run({"rules/one.md": ("## First", "## Firstly")}), 1,
       "rule 1: no such section: rules/one.md, *First*")
expect("a missing bold label fails", run({"rules/one.md": ("**Bold lead.**", "Bold lead.")}), 1,
       "rule 1: no such section: rules/one.md, *Bold lead*")
expect("a heading inside a code fence is not one",
       run({}, changed(1, homes=[{"path": "skills/probe/SKILL.md", "section": "Not a heading"}])),
       1, "no such section: skills/probe/SKILL.md, *Not a heading*")
expect("a missing eval id fails", run({}, changed(1, evals={"probe": [0, 9]})), 1,
       "rule 1: no such eval: probe#9")
expect("a skill with no evals fails", run({}, changed(2, evals={"gone": [0]})), 1,
       "rule 2 (acting): no such eval: gone#0")
expect("an id listed twice fails", run({}, changed(1, evals={"probe": [1, 1]})), 1,
       "lists an id twice")
expect("an entry with no evals fails", run({}, changed(2, evals={})), 1,
       "rule 2 (acting): needs at least one home and one eval")
expect("an entry whose only skill lists no ids fails", run({}, changed(2, evals={"probe": []})), 1,
       "rule 2 (acting): needs at least one home and one eval")
expect("a skill with no ids beside one with some fails",
       run({}, changed(1, evals={"probe": [0], "other": []})), 1,
       "rule 1: other lists no eval id")
expect("a rule missing from the file fails", run({}, ENTRIES[:1]), 1,
       "rule 2: only CLAUDE.md names this home: rules/one.md")
expect("a home missing from CLAUDE.md fails",
       run({"CLAUDE.md": ("; `probe`, `side.md`", "")}), 1,
       "rule 1: CLAUDE.md does not name this home: skills/probe/side.md")
expect("a home only CLAUDE.md names fails",
       run({"CLAUDE.md": ("*First*, ", "*First*, *Second*, ")}), 1,
       "rule 1: only CLAUDE.md names this home: rules/one.md, *Second*")

expect("no edit touches nothing", run({}, None, "--touched", "base"), 0,
       "No protected rule's home is touched.")
expect("an edit in a home's section prints its ids",
       run({"skills/probe/SKILL.md": ("budget text", "new")}, None, "--touched", "base"), 0,
       "rule 1: skills/probe/SKILL.md, *Budgets*", "probe --ids 0,1",
       absent=("rule 2",))
expect("an edit in a subsection touches the section",
       run({"rules/one.md": ("nested", "new")}, None, "--touched", "base"), 0,
       "rule 1: rules/one.md, *First*")
expect("an edit in another section touches only the whole-file home",
       run({"rules/one.md": ("old second", "new")}, None, "--touched", "base"), 0,
       "rule 2 (acting): rules/one.md", absent=("rule 1",))
expect("an edit under a bold label touches it",
       run({"rules/one.md": ("old bold", "new")}, None, "--touched", "base"), 0,
       "rule 1: rules/one.md, *Bold lead*")
expect("an edit to the opening touches the opening",
       run({"skills/probe/SKILL.md": ("opening text", "new")}, None, "--touched", "base"), 0,
       "rule 2 (acting): skills/probe/SKILL.md, *(opening)*", absent=("rule 1",))
expect("a deleted home is touched",
       run({"skills/probe/side.md": None}, None, "--touched", "base"), 0,
       "rule 1: skills/probe/side.md")
expect("an unknown ref fails", run({}, None, "--touched", "nowhere"), 2, "no merge base")

sys.exit(1 if failures else 0)
