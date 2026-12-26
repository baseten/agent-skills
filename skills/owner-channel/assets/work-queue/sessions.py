"""The sessions the work queue lists to archive, derived from the ledger.

    python3 -I sessions.py --ledger sessions.json --state state.json

The records are the snapshot's `sessions`, which owner-channel, work-queue.md, *Sessions
to archive*, says how to write; this adds to `state.sessions` each row they imply that the
state lacks, and prints it. build.py, carry.py and refresh.py load `derive`, `missing` and
`problems` from here by path.

A record: `id`, `title`, `as` (dispatched, adopted or reviewer) and `state` as the
ledger records them (a run: listed at `merged`, `closed` or `failed`, the states
*4. Owner pass*, step 1, calls finished, or `finished` itself; a reviewer: at
`drafted` or `failed`); `unmet`, a list of the conditions this turn's read finds
failing (that section names them, a reviewer's being `reviewers.md`'s, its not
`RUNNING` among them), `[]` where none; `archived`, `peer` (a peer conductor's)
and `self` (this session) where one is written; and optionally `links` and `why`. **Once
its tick was read** and the archive waits or failed, it also carries `outcome`, or `done`
false with its `why`, which its row shows.
A record whose `as` is none of the three, or one in a listed state with no `unmet`
list, is refused: an unread condition is never taken as met, and a record is never
dropped for a word the script does not know. The conditions a local conductor
cannot read (a cloud run's) go in `why`, not `unmet`.

A record is listed when it is dispatched, adopted or a reviewer, not archived, not
a peer's, not this session, in a listed state and with no unmet condition, so a
row on the page is one whose tick the conductor can act on. One whose tick was read
stays listed whatever its state or unmet conditions, until archived: its row says what
became of the tick.
"""
import argparse
import json
import sys

RECORDED = ("dispatched", "adopted", "reviewer")
# a run's state as the ledger's run row records it from its last report, or the
# predicate's own word; a reviewer's as the reviewers list records it
READY_STATE = {"reviewer": ("drafted", "failed")}
RUN_READY = ("merged", "closed", "failed", "finished")


def ours(r):
    return (r.get("as") in RECORDED and not r.get("archived") and not r.get("peer")
            and not r.get("self"))


def candidate(r):
    return ours(r) and r.get("state") in READY_STATE.get(r.get("as"), RUN_READY)


def tick_read(r):
    return bool(r.get("outcome") or (r.get("done") is False and r.get("why")))


def archivable(r):
    return (candidate(r) and not r.get("unmet")) or (ours(r) and tick_read(r))


def derive(records):
    rows = []
    for r in records or []:
        if not archivable(r):
            continue
        row = {"id": str(r["id"]), "title": r.get("title") or str(r["id"]),
               "why": r.get("why") or ("Its archive tick was read." if not candidate(r)
                                       else "Reviewer finished: its review is drafted or failed."
                                       if r.get("as") == "reviewer"
                                       else "Finished: nothing of it is left open."),
               "links": r.get("links") or []}
        row.update({k: r[k] for k in ("done", "doneAt", "outcome") if r.get(k) is not None})
        rows.append(row)
    return rows


def missing(st, records):
    have = {str(x.get("id")) for x in st.get("sessions") or []}
    closed = {str(i) for i in st.get("closed") or []}
    return [r for r in derive(records) if r["id"] not in have and r["id"] not in closed]


def problems(recs):
    """What is wrong with the ledger's records, one string each."""
    if not isinstance(recs, list) or any(not isinstance(r, dict) or "id" not in r for r in recs):
        return ["the ledger's sessions are a JSON list of records, each with an id"]
    out = []
    unknown = [f'{r["id"]} ({r.get("as")!r})' for r in recs if r.get("as") not in RECORDED]
    if unknown:
        out.append("each session record's `as` is one of " + ", ".join(RECORDED)
                   + " (work-queue.md, Sessions to archive); wrong on " + ", ".join(unknown))
    unread = [str(r["id"]) for r in recs if candidate(r) and not isinstance(r.get("unmet"), list)]
    if unread:
        out.append("a finished session's record carries an `unmet` list, the conditions this "
                   "turn's read finds failing, [] where none (work-queue.md, Sessions to "
                   "archive); no list on " + ", ".join(unread))
    return out


def load(path):
    with open(path, encoding="utf-8") as f:
        recs = json.load(f)
    wrong = problems(recs)
    if wrong:
        raise SystemExit(f"{path}: " + "; ".join(wrong))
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
