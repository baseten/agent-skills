"""Build the merge rows of the work queue's "Your PRs" section into state.json.

    python3 -I mergeq.py --state state.json --notes notes.json --prdata prdata.json \
        [--pending-blocker 'REGEX=Text shown as a blocker'] ...

Reads the sweep's prdata.json, never GitHub. A row is listed only while its PR is
open, has no outstanding change request, and is approved by a person or its note
carries `"owner_merges": true`, which refresh.py writes for a repository the snapshot's
`owner_merges` lists: the owner said they merge its PRs without approval (work-queue.md,
Building it). The flag waives the approval and
nothing else. Every other open PR a note names is withheld: printed with its reason,
and written to the state's `mergeWithheld` for prsteps.py. A draft, a conflict with
the base, branch protection GitHub reports as unmet (`blocked`, or `behind` where the
branch must be up to date) and a mergeable state it has not computed are blockers. `after` and
the other blockers come from the owner's merge notes, the snapshot's `mergeNotes`, each
`repo`, `pr` and optionally `after`, `blockers`, `group` and `note`; only open threads block, and
threads prdata.py read as answered, or as fixed and needing a reply, show as counts; `--pending-blocker` turns a
pending check whose name matches REGEX into a named blocker, for a check that
waits on a person rather than on CI. The owner's own unsubmitted review, which
prdata.py reads as owner_pending_review, is always a blocker, never part of a Ready
row; where prdata.py could not read it (owner_pending_drafts null), the row says it
is unread, a blocker too. Each row's `ready` is the page's "Ready to merge": no
blocker, nothing pending, and not after a PR still open, or one not read — the only case
in which merging it is a Needs you item. Nothing here decides a merge: the owner does.
"""
import argparse
import json
import re

ap = argparse.ArgumentParser()
ap.add_argument("--state", required=True)
ap.add_argument("--notes", required=True)
ap.add_argument("--prdata", required=True)
ap.add_argument("--pending-blocker", action="append", default=[])
a = ap.parse_args()

rules = []
for spec in a.pending_blocker:
    pattern, _, text = spec.partition("=")
    rules.append((re.compile(pattern), text or pattern))

notes = json.load(open(a.notes, encoding="utf-8"))
data = {(d["repo"], d["pr"]): d for d in json.load(open(a.prdata, encoding="utf-8"))}
st = json.load(open(a.state, encoding="utf-8"))
rows, missing, withheld = [], [], []
for n in notes:
    d = data.get((n["repo"], str(n["pr"])))
    if d is None:
        missing.append(f'{n["repo"]}#{n["pr"]}')
        continue
    if d["merged"] or d["state"] != "open":
        continue
    owner_merges = n.get("owner_merges") is True  # only a literal true waives the approval
    why = ("Changes requested by " + ", ".join(d["changes"]) if d["changes"]
           else "No approval yet" if not d["approvals"] and not owner_merges else None)
    if why:
        withheld.append(dict(repo=d["repo"], pr=d["pr"], reason=why, owner_merges=owner_merges))
        continue
    ci = "red" if d["fail"] else "running" if d["pending"] else "green" if d["checks"] else "none"
    blockers, auto = list(n.get("blockers", [])), []
    if d["unresolved"]:
        auto.append("threads")
    if d.get("owner_pending_drafts", 0) is None:
        blockers.insert(0, "Your unsubmitted review: unread")
    elif d.get("owner_pending_review") is not None:
        k = d.get("owner_pending_drafts", 0)
        blockers.insert(0, f"Your unsubmitted review: {k} draft{'' if k == 1 else 's'}")
    if ci == "red":
        blockers.insert(0, "CI red: " + ", ".join(d["fail"]))
    elif ci == "running":
        named = [text for rx, text in rules if all(rx.search(p) for p in d["pending"])]
        if named:
            blockers.insert(0, named[0])
        else:
            auto.append("ci")
    elif ci == "none":
        auto.append("ci")
    if d.get("mergeable") == "dirty":
        blockers.insert(0, "Conflicts with its base")
    elif d.get("mergeable") == "blocked":
        blockers.append("Branch protection not met")
    elif d.get("mergeable") == "behind":
        blockers.append("Behind its base, which its branch protection doesn't allow")
    elif d.get("mergeable") in (None, "unknown"):
        blockers.insert(0, "Mergeability unread")
    if d["draft"]:
        blockers.insert(0, "Held in draft" if d.get("ever_ready") else "Draft")
    rows.append(dict(repo=d["repo"], pr=d["pr"], url=d["url"], title=d["title"], sha=d["sha"][:8],
                     approvals=d["approvals"], owner_merges=owner_merges, unresolved=d["unresolved"],
                     answered=d.get("answered", 0), needs_reply=d.get("needs_reply", 0), ci=ci,
                     after=str(n["after"]) if n.get("after") else None, group=n.get("group"), blockers=blockers,
                     auto=auto, note=n.get("note", ""), prdataReadAt=d.get("readAt")))
held_back = {(w["repo"], w["pr"]): w["reason"] for w in withheld}
listed = {(r["repo"], r["pr"]) for r in rows}
for r in rows:  # an unlisted predecessor still holds the order, and only a blocker shows it
    first = (r["repo"], r["after"])
    if not r["after"] or first in listed:
        continue
    d = data.get(first)
    if d is None:
        r["blockers"].append(f'After #{r["after"]}, which was not read')
    elif d["state"] == "open" and not d["merged"]:
        why = held_back.get(first, "Not in the merge notes")
        r["blockers"].append(f'After #{r["after"]}, not listed: {why}')
for r in rows:  # "Ready" as the page shows it: the only merge that is a Needs you item
    waiting = (r["repo"], r["after"]) in listed
    r["ready"] = not r["blockers"] and not r["auto"] and not waiting
st["merge"], st["mergeWithheld"] = rows, withheld
json.dump(st, open(a.state, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for w in withheld:
    print(f'withheld from the merge rows: {w["repo"]}#{w["pr"]} ({w["reason"]})')
unread = [f'{r["repo"]}#{r["pr"]}' for r in rows if "Mergeability unread" in r["blockers"]]
if unread:
    print("mergeability unread, build once more before publishing: " + ", ".join(unread))
if missing:
    raise SystemExit("no prdata for " + ", ".join(missing) + ": build with refresh.py, which reads them")
