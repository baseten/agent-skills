"""What a work queue's content may hold: the refusals build.py and refresh.py share.

Not run on its own. refresh.py calls `problems` on the snapshot before it reads or
builds anything, and build.py calls it on the finished state, where carry.py has added
what the live page saved. Each returns every problem it finds, never only the first.

- **Drafts are checked by kind** (drafts.py): each carries its id, kind, label, gist
  and text, and what its kind needs to be posted.
- **A decision carries a `status`**, one of STATUSES: one without shows in no section
  and in no count. One naming a `site` carries, on every option, the `post` to post
  there, and its site is https. One `done`, `progress` or `yours` carries its `outcome`:
  the card would show no record, no session and no next step without it.
- **On an interactive page every option of an open decision carries its `ruling`**: its
  answer could not be recorded.
- **A decision with `multiSelect` true takes a list.** Its answer holds `choices`, where
  any other card's holds `choice`. One in the other card's form is refused, and so is a
  list that is empty, names an option the card lacks, names one twice, or joins an
  `exclusive` option with another. An answer holding neither, as one the owner gave in
  their own words, passes, unless the card is still `answered`, a state only the page's
  own pick sets. A single choice is not checked against its options: it never was, and a
  page in use has to build with the answers already saved on it. Such a card's option
  ids are checked before anyone answers: each a string of its own with no comma, since
  the comment joins them with one.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location(
    "wq_drafts", os.path.join(os.path.dirname(os.path.abspath(__file__)), "drafts.py"))
drafts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(drafts)

STATUSES = ("open", "answered", "progress", "yours", "done")


def blank(v):
    return not str(v or "").strip()


def misnamed(d):
    """Whether a card that takes several has option ids an answer could not name."""
    ids = [o.get("id") for o in d.get("options") or []]
    return d.get("multiSelect") is True and (
        any(not isinstance(i, str) or not i.strip() or "," in i for i in ids)
        or len(set(ids)) != len(ids))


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
    options = {o["id"]: o for o in d.get("options") or [] if isinstance(o.get("id"), str)}
    unknown = [str(c) for c in got if not isinstance(c, str) or c not in options]
    if unknown:
        return "no option " + ", ".join(unknown)
    if len(set(got)) != len(got):
        return "an option named twice"
    lone = [c for c in got if options[c].get("exclusive") is True]
    if lone and len(got) > 1:
        return f"{lone[0]} is exclusive and was joined with another"
    return None


def problems(st):
    """Every refusal the state's drafts and decisions earn, one string each."""
    out = []

    def say(text, named, after=""):
        if named:
            out.append(text + ", ".join(named) + after)

    ds = st.get("decisions") or []
    say("drafts lacking what their kind needs (work-queue.md, Drafts to post): ",
        [f'{d.get("id")} ({"; ".join(p)})' for d in st.get("drafts") or []
         for p in [drafts.problems(d)] if p])
    say("every decision carries a status, one of " + ", ".join(STATUSES)
        + " (work-queue.md, Building it); wrong on ",
        [f'{d.get("id")} (status {d.get("status")!r})' for d in ds if d.get("status") not in STATUSES])
    say("a decision naming a site carries the text to post on every option (work-queue.md, "
        "Drafts to post); missing on ",
        [f'{d.get("id")}/{o.get("id")}' for d in ds
         if d.get("site") and d.get("status") in ("open", "answered", "yours")
         for o in d.get("options") or [] if blank(o.get("post"))])
    say("a decision's site is not https: ",
        [str(d.get("id")) for d in ds if d.get("site") and not str(d["site"]).startswith("https://")])
    if st.get("interactive") is True:
        say("on an interactive page every option of an open decision carries its ruling "
            "(work-queue.md, Building it); missing on ",
            [f'{d.get("id")}/{o.get("id")}' for d in ds if d.get("status") == "open"
             for o in d.get("options") or [] if blank(o.get("ruling"))])
    say("a multiSelect decision's option ids are strings, each its own, with no comma "
        "(work-queue.md, Building it); wrong on ", [str(d.get("id")) for d in ds if misnamed(d)])
    say("multiSelect and exclusive are true or false, not text (work-queue.md, Building it); wrong on ",
        [str(d.get("id")) for d in ds if not isinstance(d.get("multiSelect", False), bool)
         or any(not isinstance(o.get("exclusive", False), bool) for o in d.get("options") or [])])
    say("a decision's saved answer does not fit its card (work-queue.md, Building it): ",
        [f'{d.get("id")} ({w})' for d in ds for w in [misanswered(d)] if w],
        ". Where the card's form or options changed under an answer, restore them, or ask the "
        "new question under a new id")
    say("a decision done, in progress or the owner's step carries its outcome (work-queue.md, "
        "Answers); missing on ",
        [str(d.get("id")) for d in ds
         if d.get("status") in ("done", "progress", "yours") and blank(d.get("outcome"))])
    return out
