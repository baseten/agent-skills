#!/usr/bin/env python3
"""Check scripts/protected_rules.json, and say which rules a change touches.

    python3 scripts/check_protected_rules.py                        # the check
    python3 scripts/check_protected_rules.py --touched origin/main  # the homes a change touches

The file lists, for each protected rule in CLAUDE.md, the homes that govern it
and the eval scenarios that pin it. An entry with a `condition` is one of a
rule's several conditions, with its own homes and ids.

The check reads tokens only: that each home's file and heading exist, that each
eval id exists, and that the homes here and in CLAUDE.md's list are the same
ones. It says nothing about whether a home still states its rule, which is what
a reading of the change is for (CLAUDE.md, *How a rule change is checked*).

--touched compares each home's section between the merge base with the given ref
and the working tree, so an edit elsewhere in the same file is not reported.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "scripts" / "protected_rules.json"
OPENING = "(opening)"  # a home that is a file's text above its first section
HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
TOKEN = re.compile(r"`([^`]+)`|(?<!\*)\*([^*]+)\*(?!\*)|(its opening paragraphs?)")


def headings(text: str) -> list[tuple[int, int, str]]:
    """(line index, level, title) of each heading outside a code fence."""
    found, fenced = [], False
    for n, line in enumerate(text.splitlines()):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        elif not fenced and (m := HEADING.match(line)):
            found.append((n, len(m.group(1)), m.group(2).replace("`", "")))
    return found


def section_text(text: str | None, section: str | None) -> str | None:
    """The named section, subsections included, or None where it is absent."""
    if text is None or section is None:
        return text
    lines, heads = text.splitlines(), headings(text)
    if section == OPENING:
        # The first heading is the file's title.
        return "\n".join(lines[:heads[1][0]] if len(heads) > 1 else lines)
    for i, (start, level, title) in enumerate(heads):
        if title == section:
            end = next((n for n, lv, _ in heads[i + 1:] if lv <= level), len(lines))
            return "\n".join(lines[start:end])
    # A few homes are a paragraph that opens with its name in bold.
    for n, line in enumerate(lines):
        if re.match(rf"\*\*{re.escape(section)}[.:*]", line):
            end = next((k for k in range(n + 1, len(lines))
                        if lines[k].startswith(("**", "#"))), len(lines))
            return "\n".join(lines[n:end])
    return None


def show(home: dict) -> str:
    section = home.get("section")
    return home["path"] + (f", *{section}*" if section else "")


def claude_homes(text: str) -> dict[int, set[tuple[str, str | None]]]:
    """The homes each numbered rule in CLAUDE.md's list names.

    A home is a `rules/` path, a skill followed by a section or a side file, or
    either of those with a section. A section belongs to the path before it only
    where nothing but a comma separates them, which is what keeps an emphasised
    phrase out. A bare skill name is not a home.
    """
    body = section_text(text, "Protected rules") or ""
    rules: dict[int, set[tuple[str, str | None]]] = {}
    for item in re.split(r"^(?=\d+\. )", body, flags=re.M)[1:]:
        number = int(item.split(".", 1)[0])
        # The last item runs into the paragraph after the list.
        item = " ".join(item.split("\n\n", 1)[0].split()).replace("**", "\0")
        homes = rules.setdefault(number, set())
        skill = path = None
        whole = False  # `path` is a whole-file home unless a section follows
        end = 0
        for m in TOKEN.finditer(item):
            joined = re.fullmatch(r"\s*,\s*|\s*, step \d+, ", item[end:m.start()])
            code, italic, opening = m.groups()
            if code is None:
                if path and joined:
                    homes.add((path, OPENING if opening else italic))
                    whole = False
                    end = m.end()
                continue
            if whole:
                homes.add((path, None))
            if skill and joined and re.fullmatch(r"[\w-]+\.md", code):
                path, whole = f"skills/{skill}/{code}", True
            elif re.fullmatch(r"rules/[\w-]+\.md", code):
                skill, path, whole = None, code, True
            elif (ROOT / "skills" / code / "SKILL.md").exists():
                skill, path, whole = code, f"skills/{code}/SKILL.md", False
            else:
                skill, path, whole = None, None, False
            end = m.end()
        if whole:
            homes.add((path, None))
    return rules


def check(entries: list[dict]) -> list[str]:
    errors = []
    evals: dict[str, set[int]] = {}
    named: dict[int, set[tuple[str, str | None]]] = {}
    for entry in entries:
        where = f"rule {entry['rule']}" + (
            f" ({entry['condition']})" if entry.get("condition") else "")
        if not entry["homes"] or not any(entry["evals"].values()):
            errors.append(f"{where}: needs at least one home and one eval")
        for home in entry["homes"]:
            named.setdefault(entry["rule"], set()).add(
                (home["path"], home.get("section")))
            path = ROOT / home["path"]
            if not path.is_file():
                errors.append(f"{where}: no such home: {home['path']}")
            elif section_text(path.read_text(encoding="utf-8"),
                              home.get("section")) is None:
                errors.append(f"{where}: no such section: {show(home)}")
        for skill, ids in entry["evals"].items():
            if not ids:
                errors.append(f"{where}: {skill} lists no eval id")
            if skill not in evals:
                path = ROOT / "skills" / skill / "evals" / "evals.json"
                evals[skill] = {c["id"] for c in json.loads(
                    path.read_text(encoding="utf-8"))["evals"]} if path.is_file() else set()
            errors += [f"{where}: no such eval: {skill}#{i}"
                       for i in ids if i not in evals[skill]]
            if len(set(ids)) != len(ids):
                errors.append(f"{where}: {skill} lists an id twice")

    listed = claude_homes((ROOT / "CLAUDE.md").read_text(encoding="utf-8"))
    for rule in sorted(set(listed) | set(named)):
        ours, theirs = named.get(rule, set()), listed.get(rule, set())
        for path, section in sorted(ours - theirs, key=str):
            errors.append(f"rule {rule}: CLAUDE.md does not name this home: "
                          + show({"path": path, "section": section}))
        for path, section in sorted(theirs - ours, key=str):
            errors.append(f"rule {rule}: only CLAUDE.md names this home: "
                          + show({"path": path, "section": section}))
    return errors


def git(*args: str) -> str | None:
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def touched(entries: list[dict], ref: str) -> int:
    base = git("merge-base", ref, "HEAD")
    if base is None:
        print(f"no merge base with {ref}", file=sys.stderr)
        return 2
    before: dict[str, str | None] = {}
    total: dict[str, set[int]] = {}
    for entry in entries:
        hit = []
        for home in entry["homes"]:
            path = home["path"]
            if path not in before:
                before[path] = git("show", f"{base.strip()}:{path}")
            now = ROOT / path
            new = now.read_text(encoding="utf-8") if now.is_file() else None
            section = home.get("section")
            if section_text(before[path], section) != section_text(new, section):
                hit.append(show(home))
        if not hit:
            continue
        label = f" ({entry['condition']})" if entry.get("condition") else ""
        print(f"rule {entry['rule']}{label}: {'; '.join(hit)}")
        for skill, ids in entry["evals"].items():
            print(f"  {skill} --ids {','.join(map(str, ids))}")
            total.setdefault(skill, set()).update(ids)
    if total:
        print(f"{sum(map(len, total.values()))} scenarios in {len(total)} skills. "
              "A rule's whole round is every id under its number, and starts only "
              "on the owner's word (CLAUDE.md).")
    else:
        print("No protected rule's home is touched.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--touched", metavar="REF")
    args = parser.parse_args()
    entries = json.loads(DATA.read_text(encoding="utf-8"))["entries"]
    if args.touched:
        return touched(entries, args.touched)
    errors = check(entries)
    for e in errors:
        print(f"error: {e}", file=sys.stderr)
    if not errors:
        print(f"{len({e['rule'] for e in entries})} protected rules: "
              "every home and eval id exists.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
