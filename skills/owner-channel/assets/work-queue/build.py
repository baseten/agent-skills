"""Render the work queue page: template.html with the state block filled in.

    python3 -I build.py --state state.json --template template.html --out index.html

The page is the template plus one state block; the page script regenerates the
whole document from that state and never serialises the DOM. `<` is escaped so
no state value can close the script element. An interactive state whose open
decision has an option with no `ruling` is refused: its answer could not be
recorded. So is a decision whose `status` is missing or not open, answered, progress, yours or done,
which the page counts and shows nowhere, and, with --sessions, a state leaving out a session the
ledger lists to archive. So is a decision `done`, `progress` or `yours` with no `outcome`: the
card would show no record, no session and no next step. So is a "Your PRs" item without prsteps.py's `stepsReadAt` stamp, or
whose steps do not each carry a `done`: the stamp shows prsteps.py filled them, and
cannot show that nobody edited them after.

**A decision with `multiSelect` true takes a list.** Its answer holds `choices`, where any
other card's holds `choice`. One in the other card's form is refused, and so is a list
that
is empty, names an option the card lacks, names one twice, or joins an `exclusive`
option with another. An answer holding neither, as one the owner gave in their own words,
builds, unless the card is still `answered`, a state only the page's own pick sets. A
single choice is not checked against its options: it never was, and a page in use has to
build with the answers already saved on it. Such a card's option ids are checked before
anyone answers: each a string of its own with no comma, since the comment joins them with one.

**A state built from an earlier turn is refused.** Every merge row and "Your PRs"
item carries `prdataReadAt`, the time prdata.py read that PR, copied by mergeq.py
and prsteps.py; a PR item carries `stepsReadAt` too. Each must be within
FRESH_MINUTES of this build's own clock. A stamp that is missing or older means the
PR list was reused rather than read this turn: re-run refresh.py, which reads the
PRs again and builds. The window is no proof the rest of the state is this
turn's (owner-channel, work-queue.md, *Building it*), only that the PR list is.
**Drafts are checked by kind** (drafts.py): each carries its id, kind, label, gist
and text, and what its kind needs to be posted (a PR-bound draft its repo, PR and
url; a PR body edit its old line; every kind but slack its url, https). One that
lacks any is refused, since the page could not show the owner where to post it.
A state carrying only `replies`, as pages built before drafts did, still builds:
each becomes a review-thread draft.
**One entry per id**: decisions, items and drafts that share an id, as where a
build copies cards from the live page and also writes them again, are collapsed to
one, the first copy kept with any saved owner answer or tick from the others, and
named on stderr. carry.py, which sees the live page, collapses them first and
prefers the build's copy.
**An item that links a pull request and whose `what` opens by asking to merge it,
mark it ready or request review is warned of**, not refused: it is how a hand-patched state shows a PR's
steps, which belong in "Your PRs" from prsteps.py, but an item can link a PR for
another reason.
"""
import argparse
import datetime
import html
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

STATUSES = ("open", "answered", "progress", "yours", "done")
FRESH_MINUTES = 30

ap = argparse.ArgumentParser()
ap.add_argument("--state", required=True)
ap.add_argument("--template", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--sessions", help="the ledger's sessions (sessions.py): a row it implies that the "
                "state lacks is refused")
a = ap.parse_args()

with open(a.state, encoding="utf-8") as f:
    st = json.load(f)
with open(a.template, encoding="utf-8") as f:
    t = f.read()
drafts.normalise(st)
dup = drafts.dedupe(st)
if dup:
    print("warning: entries sharing an id were collapsed to one: " + ", ".join(dup)
          + ". Write each card once (work-queue.md, Publishing)", file=sys.stderr)
# every draft carries what the owner needs to post it (work-queue.md, Drafts to post)
bad = [f'{d.get("id")} ({"; ".join(p)})' for d in st["drafts"] for p in [drafts.problems(d)] if p]
if bad:
    raise SystemExit("refused: drafts lacking what their kind needs (work-queue.md, Drafts to "
                     "post): " + ", ".join(bad))
# a decision with no status, or one the page does not count, shows in no section and in
# no count: refused by id (work-queue.md, Building it)
nostatus = [f'{d.get("id")} (status {d.get("status")!r})' for d in st.get("decisions") or []
            if d.get("status") not in STATUSES]
if nostatus:
    raise SystemExit("refused: every decision carries a status, one of " + ", ".join(STATUSES)
                     + " (work-queue.md, Building it); wrong on " + ", ".join(nostatus))
# a decision the owner must also post at its site shows the text to post (work-queue.md,
# Drafts to post): a site with an option that carries no post is refused
unposted = [f'{d.get("id")}/{o.get("id")}' for d in st.get("decisions") or []
            if d.get("site") and d.get("status") in ("open", "answered", "yours") for o in d.get("options") or []
            if not str(o.get("post") or "").strip()]
if unposted:
    raise SystemExit("refused: a decision naming a site carries the text to post on every option "
                     "(work-queue.md, Drafts to post); missing on " + ", ".join(unposted))
badsite = [str(d.get("id")) for d in st.get("decisions") or []
           if d.get("site") and not str(d["site"]).startswith("https://")]
if badsite:
    raise SystemExit("refused: a decision's site is not https: " + ", ".join(badsite))
if a.sessions:
    lacking = [r["id"] for r in sessions.missing(st, sessions.load(a.sessions))]
    if lacking:
        raise SystemExit("refused: the ledger implies sessions to archive that this state lacks "
                         "(work-queue.md, Sessions to archive); run refresh.py, or sessions.py, "
                         "and list an id under closed only where the ledger shows it archived: "
                         + ", ".join(lacking))
if st.get("interactive") is True:
    # an answer records the option's ruling text: a card without one cannot be answered
    unruled = [f'{d.get("id")}/{o.get("id")}' for d in st.get("decisions") or []
               if d.get("status") == "open" for o in d.get("options") or []
               if not str(o.get("ruling") or "").strip()]
    if unruled:
        raise SystemExit("refused: on an interactive page every option of an open decision "
                         "carries its ruling (work-queue.md, Building it); missing on "
                         + ", ".join(unruled))


def misnamed(d):
    """Whether a card that takes several has option ids an answer could not name."""
    ids = [o.get("id") for o in d.get("options") or []]
    return d.get("multiSelect") is True and (
        any(not isinstance(i, str) or not i.strip() or "," in i for i in ids) or len(set(ids)) != len(ids))


named = [str(d.get("id")) for d in st.get("decisions") or [] if misnamed(d)]
if named:
    raise SystemExit("refused: a multiSelect decision's option ids are strings, each its own, with no "
                     "comma (work-queue.md, Building it); wrong on " + ", ".join(named))


flags = [str(d.get("id")) for d in st.get("decisions") or []
         if not isinstance(d.get("multiSelect", False), bool)
         or any(not isinstance(o.get("exclusive", False), bool) for o in d.get("options") or [])]
if flags:
    raise SystemExit("refused: multiSelect and exclusive are true or false, not text (work-queue.md, "
                     "Building it); wrong on " + ", ".join(flags))


def misanswered(d):
    """What is wrong with a decision's saved answer, or None (work-queue.md, Building it)."""
    ans = d.get("answer")
    if ans is None:
        # the page would show no choice, and offer none, on a card no longer open
        return "no choices" if d.get("multiSelect") is True and d.get("status") == "answered" else None
    if d.get("multiSelect") is not True:
        one = ans.get("choice") if isinstance(ans, dict) else ans
        if isinstance(one, list) or (isinstance(ans, dict) and "choices" in ans):
            return "a list, on a card that takes one option"
        return None
    if not isinstance(ans, dict) or "choice" in ans:
        return "a single choice, on a card that takes a list"
    if "choices" not in ans:
        return "no choices" if d.get("status") == "answered" else None
    got = ans["choices"]
    if not isinstance(got, list) or not got:
        return "choices is not a list of option ids"
    options = {o.get("id"): o for o in d.get("options") or []}
    unknown = [str(c) for c in got if not isinstance(c, str) or c not in options]
    if unknown:
        return "no option " + ", ".join(unknown)
    if len(set(got)) != len(got):
        return "an option named twice"
    lone = [c for c in got if options[c].get("exclusive") is True]
    if lone and len(got) > 1:
        return f"{lone[0]} is exclusive and was joined with another"
    return None


wrong = [f'{d.get("id")} ({w})' for d in st.get("decisions") or [] for w in [misanswered(d)] if w]
if wrong:
    raise SystemExit("refused: a decision's saved answer does not fit its card (work-queue.md, "
                     "Building it): " + ", ".join(wrong) + ". Where the card's form or options "
                     "changed under an answer, restore them, or ask the new question under a new id")
# an answer the conductor has read is done, in progress or the owner's step, and says which
# (work-queue.md, Answers, step 4): a card in one of those states with no outcome is refused
bare = [str(d.get("id")) for d in st.get("decisions") or []
        if d.get("status") in ("done", "progress", "yours") and not str(d.get("outcome") or "").strip()]
if bare:
    raise SystemExit("refused: a decision done, in progress or the owner's step carries its "
                     "outcome (work-queue.md, Answers); missing on " + ", ".join(bare))
# a PR's steps are filled by prsteps.py, which stamps the item. The stamp catches steps
# it never filled; a hand edit after it is forbidden by the contract, not seen here.
unread = [f'{p.get("repo")}#{p.get("pr")}' for p in st.get("prs") or []
          if not p.get("stepsReadAt") or not p.get("steps")
          or any(not isinstance(s.get("done"), bool) for s in p["steps"])]
if unread:
    raise SystemExit("PR items whose steps were not read by prsteps.py: " + ", ".join(unread))
# a PR's merge or review step belongs in "Your PRs", through prsteps.py; an item that
# links a pull request and asks for one of those steps is likely a hand-written copy
PR_STEP = re.compile(r"^\W*(merge|mark\b.*\bready|request\b.*\breview)\b", re.I)
hand = [str(i.get("id")) for i in st.get("items") or []
        if any(re.search(r"/pull/\d+", str(l.get("href") or "")) for l in i.get("links") or [])
        and PR_STEP.search(str(i.get("what") or ""))]
if hand:
    print("warning: items that link a PR and ask to merge, mark it ready or request review: "
          + ", ".join(hand) + ". A PR's steps come from prsteps.py into \"Your PRs\" "
          "(work-queue.md, Building it); run refresh.py rather than writing them as items",
          file=sys.stderr)
now = datetime.datetime.now(datetime.timezone.utc)


def fresh(stamp):
    try:
        t = datetime.datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(
            tzinfo=datetime.timezone.utc)
    except (TypeError, ValueError):
        return False
    return datetime.timedelta(minutes=-5) <= now - t <= datetime.timedelta(minutes=FRESH_MINUTES)


stale = [f'{kind} {x.get("repo")}#{x.get("pr")}'
         for kind, rows, keys in (("merge row", st.get("merge") or [], ("prdataReadAt",)),
                                  ("PR item", st.get("prs") or [], ("prdataReadAt", "stepsReadAt")))
         for x in rows if not all(fresh(x.get(k)) for k in keys)]
if stale:
    raise SystemExit(f"refused: the PR list was not read this turn (no prdata.py stamp within "
                     f"{FRESH_MINUTES} minutes): " + ", ".join(stale) + ". Re-run refresh.py, which "
                     "reads the PRs again and builds; never patch a state.json carried from "
                     "an earlier turn")
for token in ("__STATE__", "<title>Work queue</title>"):
    if t.count(token) != 1:
        raise SystemExit(f"template must hold {token!r} exactly once")
js = json.dumps(st, ensure_ascii=False).replace("<", "\\u003c")
title = html.escape(str(st.get("title") or "Work queue"))
t = t.replace("<title>Work queue</title>", f"<title>{title}</title>")
with open(a.out, "w", encoding="utf-8") as f:
    f.write(t.replace("__STATE__", js))
