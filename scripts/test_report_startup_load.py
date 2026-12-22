#!/usr/bin/env python3
"""Fixtures for report_startup_load.py.

Run from the repository root:

    python3 scripts/test_report_startup_load.py

Each fixture builds a scratch repository and runs the report against it, so
the counts are pinned and each declaration error is shown to fail.
"""

from __future__ import annotations

import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPTS = ("report_startup_load.py", "check_word_budgets.py")
SKILL = "skills/probe"


def words(n: int) -> str:
    return " ".join(["word"] * n) + "\n"


def build(tmp: pathlib.Path, declared: dict, extra: dict[str, str] | None = None) -> pathlib.Path:
    tree = tmp / "repo"
    if tree.exists():
        shutil.rmtree(tree)
    (tree / "scripts").mkdir(parents=True)
    for name in SCRIPTS:
        shutil.copy(ROOT / "scripts" / name, tree / "scripts" / name)
    files = {
        f"{SKILL}/SKILL.md": words(100),
        f"{SKILL}/references/early.md": words(20),
        f"{SKILL}/references/late.md": words(30),
        f"{SKILL}/side.md": words(40),
        f"{SKILL}/NOTES.md": words(999),
        "skills/bare/SKILL.md": words(10),
        "skills/bare/references/x.md": words(5),
    }
    files.update(extra or {})
    for rel, body in files.items():
        (tree / rel).parent.mkdir(parents=True, exist_ok=True)
        (tree / rel).write_text(body, encoding="utf-8")
    (tree / "scripts" / "startup_load.json").write_text(
        json.dumps({"tokens_per_word": 2, "skills": declared}), encoding="utf-8")
    return tree


def run(tree: pathlib.Path, *args: str) -> tuple[int, str, str]:
    r = subprocess.run([sys.executable, "scripts/report_startup_load.py", *args],
                       cwd=tree, capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def main() -> int:
    checks: list[tuple[str, bool]] = []
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        tree = build(t, {"probe": {"start": ["references/early.md"]}})
        code, out, _ = run(tree, "--json")
        rows = {r["skill"]: r for r in json.loads(out)} if code == 0 else {}
        p, b = rows.get("probe", {}), rows.get("bare", {})
        checks.append(("a declared file counts at start, with SKILL.md", p.get("start_words") == 120))
        checks.append(("tokens are words times the declared ratio", p.get("start_tokens_est") == 240))
        checks.append(("every other contract file is on-demand, NOTES.md excluded",
                       p.get("on_demand_words") == 70 and p.get("on_demand_files") == 2))
        checks.append(("a skill with no entry counts SKILL.md only, marked undeclared",
                       b.get("start_words") == 10 and b.get("on_demand_words") == 5
                       and b.get("declared") is False))
        code, out, _ = run(tree)
        checks.append(("the table labels tokens an estimate and marks the undeclared skill",
                       code == 0 and "(est.)" in out and "| bare * |" in out))

        # Moving a file between the lists moves its words and nothing else.
        tree = build(t, {"probe": {"start": ["references/late.md", "side.md"]}})
        _, out, _ = run(tree, "--json")
        p = {r["skill"]: r for r in json.loads(out)}["probe"]
        checks.append(("the declaration alone decides start versus on-demand",
                       p["start_words"] == 170 and p["on_demand_words"] == 20
                       and p["total_words"] == 190))

        code, _, err = run(build(t, {"probe": {"start": ["references/gone.md"]}}))
        checks.append(("a declared file that does not exist fails", code == 1 and "gone.md" in err))
        code, _, err = run(build(t, {"nothere": {"start": []}}))
        checks.append(("an entry naming no skill fails", code == 1 and "nothere" in err))
        code, _, _ = run(build(t, {"probe": {"start": ["side.md", "side.md"]}}))
        checks.append(("a duplicate declaration fails", code == 1))

    for name, passed in checks:
        print(("PASS " if passed else "FAIL ") + name)
    failed = [n for n, ok in checks if not ok]
    print(f"\n{len(checks) - len(failed)}/{len(checks)} passing")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
