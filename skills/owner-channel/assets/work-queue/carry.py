"""Carry the owner's marks from the live page into the state about to be published.

    python3 -I carry.py --live live.html --state state.json

Run before every publish, on the version just read back from the artifact (or the
one a refused publish handed over), so a republish never drops what the owner
saved from inside the page, nor what the conductor put there in an earlier turn.

- **The owner's marks**: a decision the live page shows answered or done keeps
  that status and outcome, as does one in progress or the owner's step over a
  build that has it less far on, unless the build carries its answer (below); a draft or item keeps its `done`, as does a session row
  the build wrote no `done` for.
- **The owner's saved answer wins over the build's status**: where the live page
  carries an answer the build lacks, it is kept and the decision is at least
  answered. **An answer the build carries, read from the ledger, is never replaced**:
  a pick saved without reaching the conductor may since have been confirmed
  otherwise. Nor is the state the ledger gives it: a card the live page shows done that
  the ledger has moved back to the owner's step stays the owner's. An answer is carried
  whole: a list of `choices` is never merged with the build's, so an option the owner
  left unticked is never added.
- **The conductor's own content**: a draft, of any kind, or a decision the live
  page carries and the build lacks is carried into it, and named on stderr, unless
  the state lists its id under `closed` — the ids the ledger shows finished (a
  draft posted, a decision ruled and acted on). A build that drops one without saying why has
  lost it, as a build from memory does; carrying it keeps it on the page, and the
  message says to read it back into the ledger.

- **A session row the build dropped** is carried back like a draft, unless the state
  lists its id under `closed`, or, with --sessions, the ledger no longer lists it as
  archivable (it is archived, or a condition no longer holds).

- **One entry per id**: where the build holds two copies of a decision, item or
  draft, as when a build script copies cards from the live page and also writes
  them again, they are collapsed to one first: the copy that differs from the live
  page's, which is the build's, with any saved owner answer or tick kept, and
  named on stderr.

Both sides are read through drafts.py, so a live page built before drafts, whose
state holds `replies`, carries its replies and their ticks as review-thread drafts.

It never turns a mark into a ruling — owner-channel, work-queue.md, *Answers*.
"""
import argparse
import importlib.util
import json
import os
import re
import sys

_spec = importlib.util.spec_from_file_location(
    "wq_drafts", os.path.join(os.path.dirname(os.path.abspath(__file__)), "drafts.py"))
drafts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(drafts)
_spec = importlib.util.spec_from_file_location(
    "wq_sessions", os.path.join(os.path.dirname(os.path.abspath(__file__)), "sessions.py"))
sessions = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sessions)

ap = argparse.ArgumentParser()
ap.add_argument("--live", required=True)
ap.add_argument("--state", required=True)
ap.add_argument("--sessions", help="the ledger's sessions (sessions.py)")
a = ap.parse_args()

page = open(a.live, encoding="utf-8").read()
m = re.search(r'<script id="state" type="application/json">(.*?)</script>', page, re.S)
if not m:
    raise SystemExit("no state block in the live page")
live = drafts.normalise(json.loads(m.group(1)))
st = drafts.normalise(json.load(open(a.state, encoding="utf-8")))
drafts.dedupe(live)  # a page published with duplicates, as before this rule
dup = drafts.dedupe(st, live)
if dup:
    print("collapsed entries the build held twice, keeping the build's copy: " + ", ".join(dup),
          file=sys.stderr)

# progress and yours are the conductor's states for an answer it has read; between
# them the build, read from the ledger, wins
ORDER = {"open": 0, "answered": 1, "progress": 2, "yours": 2, "done": 3}
closed = {str(i) for i in st.get("closed") or []}
by_id = {str(d["id"]): d for d in live.get("decisions", [])}


def pick(d):
    """The option or options an answer names, in whichever form it was saved, or the
    owner's own words where it names none."""
    ans = d.get("answer")
    if isinstance(ans, dict):
        ans = ans.get("choices", ans.get("choice", ans.get("option", ans.get("note") or ans)))
    return sorted(map(str, ans)) if isinstance(ans, list) else ans


def said(d):
    """The pick with the owner's note beside it."""
    ans = d.get("answer")
    return pick(d), (ans.get("note") or None) if isinstance(ans, dict) else None


left = []
for d in st.get("decisions", []):
    old = by_id.get(str(d["id"]))
    if not old:
        continue
    ruled = d.get("answer") is not None  # read from the ledger: never replaced below
    # nor is the state it gives with one
    if not ruled and ORDER.get(old.get("status"), 0) > ORDER.get(d.get("status"), 0):
        for k in ("status", "outcome", "doneAt", "answer"):
            if k in old:
                d[k] = old[k]
    if old.get("answer") is not None and d.get("answer") is None:
        # an answer the page saved wins over the build's status, never over an answer
        # the build read from the ledger: a pick saved but never sent may since have
        # been confirmed otherwise, at an owner pass
        d["answer"] = old["answer"]
        if ORDER.get(d.get("status"), 0) < ORDER["answered"]:
            d["status"] = "answered"
    if ruled and old.get("answer") is not None and said(d) != said(old):
        left.append(f'{d["id"]} ({json.dumps(old["answer"], ensure_ascii=False)})')
    if not ruled or (d.get("status") == old.get("status") and pick(d) == pick(old)):
        for k in ("outcome", "doneAt"):
            if k in old and k not in d:
                d[k] = old[k]
if left:
    print("the live page's answer differs from the ledger's, which stands: " + ", ".join(left)
          + ". One the owner saved and no comment sent is for the next attended owner pass, and leaves the page at this publish.", file=sys.stderr)
carried = []
for kind, label in (("decisions", "decision"), ("drafts", "draft")):
    have = {str(x["id"]) for x in st.get(kind, [])}
    for x in live.get(kind, []):
        if str(x["id"]) not in have and str(x["id"]) not in closed:
            st.setdefault(kind, []).append(x)
            have.add(str(x["id"]))
            carried.append(f"{label} {x['id']}")
if carried:
    print("carried from the live page, absent from this build: " + ", ".join(carried)
          + ". Read each back into the ledger, or list its id under closed where the ledger "
          "shows it finished.", file=sys.stderr)
if a.sessions:
    listed = {r["id"] for r in sessions.derive(sessions.load(a.sessions))}
else:
    listed = None
have = {str(x["id"]) for x in st.get("sessions", [])}
for x in live.get("sessions", []):
    sid = str(x["id"])
    if sid not in have and sid not in closed and (listed is None or sid in listed):
        st.setdefault("sessions", []).append(x)
        carried.append(f"session {sid}")
        print(f"carried from the live page, absent from this build: session {sid}. Keep it, or "
              "list its id under closed where the ledger shows it archived.", file=sys.stderr)
for kind in ("drafts", "items", "sessions"):
    marks = {str(x["id"]): x for x in live.get(kind, [])}
    for x in st.get(kind, []):
        old = marks.get(str(x["id"]))
        if old and "done" in old and x.get("done") is None:
            x["done"], x["doneAt"] = old["done"], old.get("doneAt")
json.dump(st, open(a.state, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
