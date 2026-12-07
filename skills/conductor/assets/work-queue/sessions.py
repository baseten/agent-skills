"""The sessions the work queue lists to archive, derived from the ledger.

    python3 -I sessions.py --ledger ledger-sessions.json --state state.json

The ledger's live-sessions table, written out as a JSON list, one record per
session it knows (conductor, work-queue.md, *Sessions to archive*); this adds to
`state.sessions` each row the ledger implies that the state lacks, and prints it.
build.py and carry.py load `derive` and `missing` from here by path.

A record: `id`, `title`, `as` (dispatched, adopted or reviewer), `state` (a run:
`finished`, or anything else if not; a reviewer: `drafted`, `failed`, or anything
else), `archived` (bool), `peer` (a peer conductor's), `self` (this session),
`unmet` (a list of the retire conditions that do not hold yet, `SKILL.md`, *Retire
a finished run*: a PR still open, a report or held reply pending, a branch head not
on the remote, a live worker, uncommitted work, an outstanding recovery ref, its
handover not in the ledger), and optionally `links` and `why`.

A record is archivable when it is dispatched, adopted or a reviewer, not archived,
not a peer's, not this session, finished (a reviewer drafted or failed) and with no
unmet condition. That is the archive conditions applied, so a row on the page is one
whose tick the conductor can act on, never one that fails later for a condition the
list ignored. The retire conditions the conductor cannot read from here (a local
conductor's cloud run) go in the record's `why`, not `unmet`.
"""
import argparse
import json
import sys

RECORDED = ("dispatched", "adopted", "reviewer")
READY_STATE = {"reviewer": ("drafted", "failed")}


def archivable(r):
    kind = r.get("as")
    ok = READY_STATE.get(kind, ("finished",))
    return (kind in RECORDED and r.get("state") in ok and not r.get("archived")
            and not r.get("peer") and not r.get("self") and not r.get("unmet"))


def derive(records):
    rows = []
    for r in records or []:
        if not archivable(r):
            continue
        row = {"id": str(r["id"]), "title": r.get("title") or str(r["id"]),
               "why": r.get("why") or ("Reviewer finished: its review is drafted or failed."
                                       if r.get("as") == "reviewer"
                                       else "Finished: nothing of it is left open."),
               "links": r.get("links") or []}
        rows.append(row)
    return rows


def missing(st, records):
    have = {str(x.get("id")) for x in st.get("sessions") or []}
    closed = {str(i) for i in st.get("closed") or []}
    return [r for r in derive(records) if r["id"] not in have and r["id"] not in closed]


def load(path):
    with open(path, encoding="utf-8") as f:
        recs = json.load(f)
    if not isinstance(recs, list) or any(not isinstance(r, dict) or "id" not in r for r in recs):
        raise SystemExit(f"{path}: the ledger's sessions are a JSON list of records, each with an id")
    return recs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--state", required=True)
    a = ap.parse_args()
    with open(a.state, encoding="utf-8") as f:
        st = json.load(f)
    add = missing(st, load(a.ledger))
    st.setdefault("sessions", []).extend(add)
    with open(a.state, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
    print("sessions to archive added from the ledger: " + (", ".join(r["id"] for r in add) or "none"),
          file=sys.stderr)
