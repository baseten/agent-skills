#!/usr/bin/env python3
"""Report what a session holds after loading each top-level skill. Report only.

Run from the repository root, after generating the bundled rules:

    bash scripts/refresh_shared_rules.sh
    python3 scripts/report_startup_load.py            # a markdown table
    python3 scripts/report_startup_load.py --json     # the same, as data

Every wake of a session pays for what it loaded at start (issue #303). This
prints that number per skill so a release or a PR can quote it and a split
shows its saving. Nothing here is a budget and nothing fails on size.

What counts as read at start is declared, never inferred: scripts/startup_load.json
lists, per skill, the files its contract tells a reader to open as the run
begins, beyond SKILL.md. Every other contract file the skill carries is
on-demand. Reading the prose to guess which is which would be a check that
greps the contracts, which CLAUDE.md rules out; a declared list is a token.

The only failures are declaration errors, which are tokens too: a declared file
that does not exist (usually references/ not yet generated), a duplicate, or an
entry naming no skill.

Words are counted as check_word_budgets.py counts them. Tokens are an
ESTIMATE: words times tokens_per_word from the declaration file.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_word_budgets import NOT_CONTRACT, count_words  # noqa: E402

DECLARED = ROOT / "scripts" / "startup_load.json"


def carried(skill_dir: Path) -> list[str]:
    """Every contract file the skill carries, relative to its directory."""
    files = [p for p in skill_dir.glob("*.md") if p.name not in NOT_CONTRACT]
    files += [p for p in skill_dir.glob("schemas/*") if p.is_file()]
    files += list(skill_dir.glob("references/*.md"))
    return sorted(p.relative_to(skill_dir).as_posix() for p in files)


def measure(data: dict, root: Path = ROOT) -> tuple[list[dict], list[str]]:
    errors: list[str] = []
    ratio = data.get("tokens_per_word")
    if not isinstance(ratio, (int, float)) or isinstance(ratio, bool) or ratio <= 0:
        return [], [f"{DECLARED.name}: tokens_per_word must be a positive number"]
    declared = data.get("skills")
    if not isinstance(declared, dict):
        return [], [f"{DECLARED.name}: skills must be an object"]

    skills = {p.parent.name: p.parent for p in sorted(root.glob("skills/*/SKILL.md"))}
    for name in sorted(set(declared) - set(skills)):
        errors.append(f"{name}: declared in {DECLARED.name} but is not a skill")

    rows = []
    for name, skill_dir in skills.items():
        entry = declared.get(name)
        start_extra = entry.get("start", []) if isinstance(entry, dict) else []
        if not isinstance(start_extra, list) or len(set(start_extra)) != len(start_extra):
            errors.append(f"{name}: start must be a list without duplicates")
            continue
        missing = [f for f in start_extra if not (skill_dir / f).is_file()]
        for f in missing:
            errors.append(f"{name}: declared start file {f} does not exist "
                          f"(references/ is generated: run scripts/refresh_shared_rules.sh)")
        if missing:
            continue
        start_words = count_words(skill_dir / "SKILL.md") + sum(
            count_words(skill_dir / f) for f in start_extra)
        on_demand = [f for f in carried(skill_dir) if f not in start_extra]
        demand_words = sum(count_words(skill_dir / f) for f in on_demand)
        rows.append({
            "skill": name, "declared": entry is not None,
            "start_files": 1 + len(start_extra), "start_words": start_words,
            "start_tokens_est": round(start_words * ratio),
            "on_demand_files": len(on_demand), "on_demand_words": demand_words,
            "total_words": start_words + demand_words,
        })
    return rows, errors


def table(rows: list[dict], ratio: float) -> str:
    out = ["| skill | start files | start words | start tokens (est.) | on-demand files | on-demand words | total words |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for r in rows:
        mark = "" if r["declared"] else " *"
        out.append(f"| {r['skill']}{mark} | {r['start_files']} | {r['start_words']} | "
                   f"{r['start_tokens_est']} | {r['on_demand_files']} | {r['on_demand_words']} | "
                   f"{r['total_words']} |")
    out.append("")
    out.append(f"Tokens are an estimate: words x {ratio}. Start = SKILL.md plus the files "
               "scripts/startup_load.json declares; on-demand = every other contract file "
               "the skill carries.")
    if any(not r["declared"] for r in rows):
        out.append("* no entry in scripts/startup_load.json: counted as SKILL.md only.")
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--json", action="store_true", help="print the rows as JSON")
    args = ap.parse_args()
    if not DECLARED.is_file():
        print(f"no {DECLARED.relative_to(ROOT)}", file=sys.stderr)
        return 2
    data = json.loads(DECLARED.read_text(encoding="utf-8"))
    rows, errors = measure(data)
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if errors:
        return 1
    print(json.dumps(rows, indent=2) if args.json else table(rows, data["tokens_per_word"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
