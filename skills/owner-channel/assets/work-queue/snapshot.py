"""Check the one file a build takes, and say which GitHub reads it still lacks.

Not run on its own: refresh.py loads it. `problems` returns everything wrong with a
snapshot, so one run of the build names every fault; `needs` is `refresh.py --needs`.
The form is in refresh.py's header, the fields a read must hold in prdata.py's
`JsonSource`, and what a decision, a draft or a session must carry in checks.py,
drafts.py and sessions.py. A decision also carries its question, and an item its id and what.

A key this does not know is a problem, as is one left out: either is how a build
loses what the snapshot was written to say. A list the ledger has nothing for is [].
"""
import datetime
import importlib.util
import os
import re


def by_path(name):
    spec = importlib.util.spec_from_file_location(
        "wq_" + name, os.path.join(os.path.dirname(os.path.abspath(__file__)), name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


checks, prdata, sessions = by_path("checks"), by_path("prdata"), by_path("sessions")
drafts = checks.drafts

FRESH_MINUTES = 30
STAMP = "%Y-%m-%dT%H:%M:%SZ"
LISTS = ("teams", "owner_merges", "pendingBlockers", "prs", "mergeNotes", "sessions",
         "decisions", "drafts", "items", "doneRecent", "closed")
OBJECTS = ("prs", "mergeNotes", "sessions", "decisions", "drafts", "items")
TOP = ("readAt", "owner", "page") + LISTS
PAGE = ("title", "session", "interactive", "readonlyReason", "nextCheckin", "refresh")
PR_KEYS = ("repo", "pr", "team", "session", "awaitingPublish", "review", "issues")
NOTE_KEYS = ("repo", "pr", "after", "blockers", "group", "note")
SESSION_KEYS = ("id", "title", "as", "state", "unmet", "archived", "peer", "self", "links",
                "why", "done", "doneAt", "outcome")
# of the cards: what template.html shows, and what the page and the ledger save on one
DECISION_KEYS = ("id", "area", "question", "context", "links", "options", "multiSelect", "site",
                 "status", "answer", "outcome", "doneAt")
OPTION_KEYS = ("id", "label", "recommended", "ruling", "post", "exclusive")
DRAFT_KEYS = ("id", "kind", "label", "gist", "text", "repo", "pr", "url", "old", "who", "note",
              "threadId", "done", "doneAt", "prUnread")
ITEM_KEYS = ("id", "kind", "urg", "what", "why", "links", "group", "done", "doneAt")
# the marks each kind of entry holds: as text, "false" would read as true
MARKS = {"drafts": ("done",), "items": ("done",), "sessions": ("done", "archived", "peer", "self")}
# what the page shows of each kind of entry, all of it text; of its links and options too
LINK_TEXT, OPTION_TEXT = ("k", "label", "href"), ("label", "ruling", "post")
SHOWN = {"decisions": ("area", "question", "context", "site", "outcome", "doneAt"),
         "drafts": ("kind", "label", "gist", "text", "repo", "url", "old", "who", "note", "doneAt"),
         "items": ("kind", "urg", "what", "why", "group", "doneAt"),
         "sessions": ("title", "why", "outcome", "doneAt"), "mergeNotes": ("group", "note"), "prs": ("session",)}
PAGE_TEXT = ("title", "session", "readonlyReason", "nextCheckin")
REPO = re.compile(r"^[^/\s]+/[^/\s]+$")


def objects(snap, key):
    """The snapshot's list of objects, whatever else is wrong with it."""
    v = snap.get(key)
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def names_pr(x, pr="pr"):
    return bool(isinstance(x.get("repo"), str) and REPO.match(x["repo"])
                and not isinstance(x.get(pr), bool) and re.fullmatch(r"[1-9]\d*", str(x.get(pr))))


def listed(snap):
    """The PRs the page lists itself, by repository: a failed read of one stops the build."""
    out = {}
    for x in objects(snap, "prs") + objects(snap, "mergeNotes"):
        if names_pr(x):
            out.setdefault(x["repo"], set()).add(str(x["pr"]))
    return out


def alone(snap):
    """The PRs only a draft or a note's `after` names: unread, one never stops the build."""
    named = {(x["repo"], str(x["after"])) for x in objects(snap, "mergeNotes")
             if x.get("after") and names_pr(x, "after")}
    named |= {(x["repo"], str(x["pr"])) for x in objects(snap, "drafts")
              if drafts.pr_bound(x) and names_pr(x)}
    have = listed(snap)
    return sorted(((r, n) for r, n in named if n not in have.get(r, set())),
                  key=lambda x: (x[0], int(x[1])))


def content(snap):
    """The page's state as the snapshot gives it, before any step has added to it."""
    page = snap.get("page") if isinstance(snap.get("page"), dict) else {}
    return dict({k: page.get(k) for k in PAGE}, updated=snap.get("readAt"),
                **{k: snap.get(k) for k in ("decisions", "drafts", "items", "doneRecent", "closed")})


def stale(read_at, now):
    try:
        t = datetime.datetime.strptime(read_at, STAMP).replace(tzinfo=datetime.timezone.utc)
    except (TypeError, ValueError):
        return "readAt is the sweep's read time in UTC, as 2026-01-31T12:00:00Z"
    if not datetime.timedelta(minutes=-5) <= now - t <= datetime.timedelta(minutes=FRESH_MINUTES):
        return (f"readAt {read_at} is not within {FRESH_MINUTES} minutes of now "
                f"({now.strftime(STAMP)}): sweep again and write the snapshot from that read")
    return None


def problems(snap, now=None, reads=True):
    """Everything wrong with the snapshot, one string each. With `reads` false the GitHub
    reads are not looked at, as while they are still being gathered."""
    if not isinstance(snap, dict):
        return ["the snapshot is one JSON object"]
    now = now or datetime.datetime.now(datetime.timezone.utc)
    out = [f"{k} is missing" for k in TOP if k not in snap]
    out += [f"{k} is not a key of the snapshot" for k in snap if k not in TOP + ("reads",)]
    if "readAt" in snap and stale(snap["readAt"], now):
        out.append(stale(snap["readAt"], now))
    if "owner" in snap and (not isinstance(snap["owner"], str) or not snap["owner"].strip()):
        out.append("owner is the owner's GitHub login")
    out += [f"{k} is not a list" for k in LISTS if k in snap and not isinstance(snap[k], list)]
    for k in OBJECTS:
        if isinstance(snap.get(k), list) and len(objects(snap, k)) != len(snap[k]):
            out.append(f"{k} holds an entry that is not an object")
    out += page_problems(snap.get("page")) if "page" in snap else []
    for k, what in (("teams", "a team's slug"), ("owner_merges", "a repository, owner/name"),
                    ("pendingBlockers", "REGEX=Text")):
        for x in snap[k] if isinstance(snap.get(k), list) else []:
            if not isinstance(x, str) or not x or (k == "owner_merges" and not REPO.match(x)):
                out.append(f"{k}: {x!r} is not {what}")
            elif k == "pendingBlockers":
                try:
                    re.compile(x.partition("=")[0])
                except re.error as e:
                    out.append(f"{k}: {x!r} is no pattern ({e})")
    for k, keys in (("prs", PR_KEYS), ("mergeNotes", NOTE_KEYS), ("sessions", SESSION_KEYS)):
        out += entry_problems(k, objects(snap, k), keys)
    for k, keys in (("decisions", DECISION_KEYS), ("drafts", DRAFT_KEYS), ("items", ITEM_KEYS)):
        for x in objects(snap, k):
            out += [f'{k}: {x.get("id")}: {f} is not one of its keys' for f in x if f not in keys]
            if k == "decisions" and checks.blank(x.get("question")):
                out.append(f'decisions: {x.get("id")} has no question')
            for o in prdata.dicts(x.get("options")) if k == "decisions" else []:
                out += [f'decisions: {x.get("id")}/{o.get("id")}: {f} is not one of an option\'s keys'
                        for f in o if f not in OPTION_KEYS]
    marked = [(f'{k}: {x.get("id")}', x, fs) for k, fs in MARKS.items() for x in objects(snap, k)]
    marked += [(f'decisions: {x.get("id")}/{o.get("id")}', o, ("recommended",))
               for x in objects(snap, "decisions") for o in prdata.dicts(x.get("options"))]
    out += [f"{name}: {f} is true, false or null" for name, x, fs in marked for f in fs
            if x.get(f) is not None and not isinstance(x[f], bool)]
    out += text_problems(snap)
    out += [f'decisions: {x.get("id")} is open, and its options each carry a label' for x in objects(snap, "decisions")
            if x.get("status") == "open" and any(checks.blank(o.get("label")) for o in prdata.dicts(x.get("options")))]
    if isinstance(snap.get("doneRecent"), list) and any(not isinstance(t, str) for t in snap["doneRecent"]):
        out.append("doneRecent holds an entry that is not a line of text")
    out += sessions.problems([x for x in objects(snap, "sessions") if "id" in x])
    named = [str(x["id"]) for x in objects(snap, "sessions") if "id" in x]
    out += [f"sessions: {i} is listed twice" for i in sorted({i for i in named if named.count(i) > 1})]
    if isinstance(snap.get("page"), dict) and snap["page"].get("interactive") is True:
        for x in objects(snap, "decisions"):
            ids = [o.get("id") for o in prdata.dicts(x.get("options"))]
            if x.get("status") == "open" and x.get("options") in (None, []):
                out.append(f'decisions: {x.get("id")} is open and has no option to pick')
            if x.get("status") == "open" and (any(checks.blank(i) for i in ids) or len({str(i) for i in ids}) != len(ids)):
                out.append(f'decisions: {x.get("id")}: its options need each its own id, which the pick is sent by')
    for k in ("sessions", "decisions", "drafts", "items"):
        for i, x in enumerate(objects(snap, k)):
            if checks.blank(x.get("id")):
                out.append(f"{k}[{i}] has no id")
            elif k != "sessions" and not isinstance(x["id"], str):  # sessions.py writes its rows' as text
                out.append(f"{k}[{i}]: its id is text, which the page finds it by")
    out += [f'items: {x.get("id")} has no what' for x in objects(snap, "items") if checks.blank(x.get("what"))]
    out += nested_problems(snap)
    out += checks.problems(dict(content(snap), drafts=objects(snap, "drafts"),
                                decisions=[walkable(d) for d in objects(snap, "decisions")]))
    if reads and "reads" in snap and snap["reads"] is not None:
        out += read_problems(snap)
    return out


def not_text(x, fields):
    # false shows as nothing, and is named already where the field is owed
    return [f"{f} is text" for f in fields
            if x.get(f) is not None and x[f] is not False and not isinstance(x[f], str)]


def text_problems(snap):
    """The fields the page shows that hold anything but text: it would print them raw, or stop."""
    page = snap.get("page") if isinstance(snap.get("page"), dict) else {}
    out = ["page." + g for g in not_text(page, PAGE_TEXT)]
    if isinstance(page.get("refresh"), dict):
        out += ["page.refresh: " + g for g in not_text(page["refresh"], ("reason", "prompt"))]
    for k, fields in SHOWN.items():
        for x in objects(snap, k):
            name = f"{k}: " + str(x.get("id") if "id" in x else f'{x.get("repo")}#{x.get("pr")}')
            out += [f"{name}: {g}" for g in not_text(x, fields)]
            for part, of in (("links", LINK_TEXT), ("options", OPTION_TEXT), ("issues", LINK_TEXT)):
                out += [f"{name}: {part}: {g}" for y in prdata.dicts(x.get(part)) for g in not_text(y, of)]
    return out


def page_problems(page):
    if not isinstance(page, dict):
        return ["page is an object: " + ", ".join(PAGE)]
    out = [f"page.{k} is missing" for k in PAGE if k not in page]
    out += [f"page.{k} is not a key of the page" for k in page if k not in PAGE]
    if "title" in page and checks.blank(page["title"]):
        out.append("page.title names the workstream")
    if "interactive" in page and not isinstance(page["interactive"], bool):
        out.append("page.interactive is true or false")
    card = page.get("refresh")
    if card is not None:
        if not isinstance(card, dict) or not isinstance(card.get("ready"), bool):
            out.append("page.refresh is null, or carries ready as true or false")
        elif card["ready"]:
            out += [f"page.refresh has no {k}" for k in ("reason", "prompt") if checks.blank(card.get(k))]
    return out


def entry_problems(key, rows, keys):
    """What prs, mergeNotes and sessions entries carry that they may not, or lack."""
    out, seen = [], set()
    for i, x in enumerate(rows):
        name = f'{key}[{i}]' if key == "sessions" else f'{key}[{i}] ({x.get("repo")}#{x.get("pr")})'
        for k in x:
            if k == "owner_merges" and key != "sessions":
                out.append(f"{name}: owner_merges is said once per repository, in the snapshot's own list")
            elif k not in keys:
                out.append(f"{name}: {k} is not one of its keys")
        if key == "sessions":
            continue
        if not names_pr(x):
            out.append(f"{name}: repo is owner/name and pr a number")
        elif (x["repo"], str(x["pr"])) in seen:
            out.append(f"{name} is listed twice")
        else:
            seen.add((x["repo"], str(x["pr"])))
        if x.get("after") and not names_pr(dict(x, repo="a/b"), "after"):
            out.append(f"{name}: after is a PR's number")
        if x.get("team") is not None and not isinstance(x["team"], str):
            out.append(f"{name}: team is a team's slug or name")
        if not isinstance(x.get("awaitingPublish", False), bool):
            out.append(f"{name}: awaitingPublish is true or false")
        if not isinstance(x.get("blockers", []), list) or any(not isinstance(b, str) for b in x.get("blockers", [])):
            out.append(f"{name}: blockers is a list of lines")
        rv = x.get("review")
        if rv is not None and (not isinstance(rv, dict) or not_text(rv, ("label", "href"))):
            out.append(f"{name}: review is an object: href, label, drafts")
        if x.get("issues") is not None and not isinstance(x["issues"], list):
            out.append(f"{name}: issues is a list")
        for l in x["issues"] if isinstance(x.get("issues"), list) else []:
            if not isinstance(l, dict) or checks.blank(l.get("label")) or checks.blank(l.get("href")):
                out.append(f"{name}: each of its issues carries a label and an href")
                break
    return out


def nested_problems(snap):
    """Lists inside a card that are not lists of objects, which checks.py could not walk."""
    return [f'{k}: {x.get("id")}: {f} is not a list of objects'
            for k, f in (("decisions", "options"), ("decisions", "links"), ("items", "links"),
                         ("sessions", "links"))
            for x in objects(snap, k)
            if x.get(f) is not None and (not isinstance(x[f], list)
                                         or any(not isinstance(o, dict) for o in x[f]))]


def walkable(d):
    """A decision checks.py can walk: options it cannot are left out, with the answer that
    names them, since nested_problems has reported them."""
    v = d.get("options")
    if v is None or (isinstance(v, list) and all(isinstance(o, dict) for o in v)):
        return d
    return {k: x for k, x in d.items() if k not in ("options", "answer", "multiSelect")}


def documents(snap):
    """`reads`, or None where the session reads GitHub through `gh`."""
    return snap.get("reads")


def viewer_read(doc):
    return "viewer" in doc and (doc["viewer"] is None or isinstance(prdata.login_of(doc["viewer"]), str))


def read_problems(snap):
    reads = documents(snap)
    if not isinstance(reads, dict) or any(not isinstance(d, dict) or not isinstance(d.get("prs", {}), dict)
                                          for d in reads.values()):
        return ["reads holds one document per repository, by owner/name (prdata.py, JsonSource)"]
    out = []
    for repo, prs in sorted(listed(snap).items()):
        if repo not in reads:
            out.append(f"reads has no document for {repo}, and with any document no repository "
                       "is read through gh")
            continue
        if not viewer_read(reads[repo]):
            out.append(f"reads {repo}: viewer is missing or no login: the login read as, or null")
        out += [f"reads {repo}: {g}" for g in prdata.team_gaps(reads[repo])]
        for n in sorted(prs, key=int):
            got = prdata.gaps(reads[repo], n, snap.get("owner"), repo)
            if got:
                out.append(f"reads {repo}#{n} lacks: " + "; ".join(got))
    return out


def needs(snap):
    """Per PR, the reads still missing with the fields wanted of each, as lines to print."""
    reads = documents(snap) if isinstance(documents(snap), dict) else {}
    only = alone(snap)
    repos = listed(snap)
    out = []
    for repo in sorted(set(repos) | {r for r, _ in only}):
        doc = reads.get(repo) if isinstance(reads.get(repo), dict) else {}
        out.append(f'reads["{repo}"]')
        if not viewer_read(doc):
            out.append("  viewer: the login the reads are made as, or null")
        out += ["  " + g for g in prdata.team_gaps(doc)]
        for slug in snap["teams"] if isinstance(snap.get("teams"), list) else []:
            if str(slug) not in (doc["teams"] if isinstance(doc.get("teams"), dict) else {}):
                out.append(f'  teams["{slug}"]: name, members; without it an approval reads "team not verified"')
        for n in sorted(repos.get(repo, set()), key=int) + [n for r, n in only if r == repo]:
            kept = "" if n in repos.get(repo, set()) else \
                "  (named only by a draft or an order: the page builds without it, marked unread)"
            pr = doc["prs"].get(n) if isinstance(doc.get("prs"), dict) else None
            short = {**doc, "prs": {n: pr if isinstance(pr, dict) else {}}}
            lines = ["    " + g for g in prdata.gaps(short, n, snap.get("owner"), repo)]
            out.append(f'  prs["{n}"]{kept}' + ("" if lines else ": complete"))
            out += lines
            out += ["    where the route has it: " + u for u in prdata.unread(short, n, snap.get("owner"))]
    return out or ["no PR to read: the snapshot names none"]
