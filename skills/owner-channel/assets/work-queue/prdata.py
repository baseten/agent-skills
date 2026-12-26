"""Read one repository's PR facts from GitHub for the work queue's "Your PRs" section.

    python3 -I prdata.py --repo owner/name --owner LOGIN [--team SLUG] 101 102 > prdata.json
    python3 -I prdata.py --repo owner/name --owner LOGIN [--team SLUG] --from-json reads.json [101 102]

The first form reads GitHub through `gh api`. The second reads nothing: it takes
reads made some other way as one JSON document, `-` for stdin, and emits the same
output — the GitHub MCP tools' reads, with what those tools cannot read written
unread, or plain REST reads, where neither `gh` nor the MCP tools are available
(a cloud session whose instructions bar `gh`). Both feed one transform, `pr_row`.
The document's form, down to the fewest fields it may hold, is at `JsonSource` below.
refresh.py hands it one document per repository, the snapshot's `reads`.

Run as part of the sweep: its output is that sweep's read of these PRs (conductor,
*The status snapshot*), and mergeq.py and prsteps.py render from it rather than
reading GitHub again. Any read that fails stops the script: a count it
could not read is never written as zero. Two reads are the exceptions, each
written as unread rather than stopping: the owner's pending review (below), and a
team's membership (`teams[slug].members` null), which the token may not see.

For the PR steps it also reports `ever_ready`, for a draft only, from the PR's
timeline (a `ready_for_review` or `convert_to_draft` event): a draft that was ever
ready is held (draft state); and `teams`, each requested team and each --team
slug with its name and members.

An unresolved thread counts as answered, not open, only where its last comment's
author login is the --owner login and the comment holds no "?". An open thread that
is outdated is also counted as fixed, needing the owner's reply. Authorship is the
login, never the text. This is how the work queue reads a PR; it never
resolves a thread and is not the merge gate's reading.

Threads are read over GraphQL where it answers. Where it is refused with HTTP 403,
as it is from a Claude Code cloud session, they are read from the REST route
pulls/{n}/ccr/review_threads, with one REST read of each unresolved thread's last
comment, taken from one paginated read of pulls/{n}/comments; both routes feed
the same rule above. Where neither answers, the script stops. It only reads: the
ccr routes that resolve or unresolve a thread are never called, since the work
queue never resolves one.

A review still PENDING is visible only to the account that wrote it, and its
comments are absent from pulls/{n}/comments and 404 on pulls/comments/{id}. So
every PENDING review the reviews list returns has its comments read from
pulls/{n}/reviews/{id}/comments, before any single-comment read, and the GraphQL
route reads each comment's state. A thread whose last comment is in the owner's
own pending review is held by the owner: counted neither unresolved nor answered.
The owner's pending review is emitted as owner_pending_drafts (its comment count,
0 for none) and owner_pending_review (its id, or null). Where `gh api user` is not
the --owner login, or cannot be read, the owner's pending review cannot be seen:
owner_pending_drafts is null and owner_pending_read false, never 0. A pending last
comment by any other login counts as unresolved. Every other failed read still stops the
script.

`ever_ready_read` is false only where the timeline had no read (the MCP route):
`ever_ready` is then null, and prsteps.py offers that draft no "Mark ready".

A review counts as a bot's where its user's type is Bot or, where the type is not
given (the MCP tools omit it), its login ends in [bot]. A deleted account's approval
counts as nobody's and its review completes no step, while its change request stands:
which account wrote which is unread.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys

THREADS = """query($owner:String!,$name:String!,$n:Int!,$endCursor:String){
 repository(owner:$owner,name:$name){pullRequest(number:$n){
  reviewThreads(first:100,after:$endCursor){nodes{isResolved isOutdated
   comments(last:1){nodes{author{login} body state}}}
   pageInfo{hasNextPage endCursor}}}}}"""


class GhError(Exception):
    pass


def gh_try(*args):
    try:
        r = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    except OSError as e:
        raise GhError(f"no gh to read GitHub with ({e}): a session without one writes the "
                      "snapshot's reads, which refresh.py --needs lists")
    if r.returncode != 0:
        raise GhError(f"gh api {' '.join(args[:1])} failed: {(r.stderr or r.stdout).strip()}")
    return json.loads(r.stdout)


def gh(*args):
    try:
        return gh_try(*args)
    except GhError as e:
        sys.exit(str(e))


def pages(path):
    return gh("--paginate", "--slurp", path)


def threads_graphql(repo, n):
    owner, name = repo.split("/", 1)
    out = []
    for page in gh_try("graphql", "--paginate", "--slurp", "-f", f"query={THREADS}",
                       "-f", f"owner={owner}", "-f", f"name={name}", "-F", f"n={n}"):
        for t in page["data"]["repository"]["pullRequest"]["reviewThreads"]["nodes"]:
            last = (t["comments"]["nodes"] or [None])[-1] or {}
            out.append(dict(resolved=t["isResolved"], outdated=t["isOutdated"],
                            login=(last.get("author") or {}).get("login"),
                            body=last.get("body") or "",
                            pending=last.get("state") == "PENDING"))
    return out


def ccr_rows(entries, by_id, pending_comments, single):
    """Threads from pulls/{n}/ccr/review_threads, each unresolved one's last comment
    looked up in by_id (pulls/{n}/comments), then in the pending review's comments,
    then through `single`, the one-comment read."""
    by_id = {**by_id, **pending_comments}
    out = []
    for t in entries:
        login, body, pending = None, "", False
        if not t["resolved"] and t.get("comment_ids"):
            cid = t["comment_ids"][-1]  # thread order, so the last is the newest
            c = by_id.get(cid) or single(cid)
            login, body = (c.get("user") or {}).get("login"), c.get("body") or ""
            pending = cid in pending_comments
        out.append(dict(resolved=t["resolved"], outdated=bool(t.get("outdated")),
                        login=login, body=body, pending=pending))
    return out


def threads_ccr(repo, n, pending_comments):
    entries = [t for page in gh_try("--paginate", "--slurp",
                                    f"repos/{repo}/pulls/{n}/ccr/review_threads")
               for t in (page if isinstance(page, list) else [page])]
    # one paginated read of the PR's review comments; a single read only for a miss
    by_id = {c["id"]: c for page in pages(f"repos/{repo}/pulls/{n}/comments?per_page=100")
             for c in page}
    return ccr_rows(entries, by_id, pending_comments,
                    lambda cid: gh(f"repos/{repo}/pulls/comments/{cid}"))


def threads(repo, n, pending_comments):
    try:
        return threads_graphql(repo, n)
    except GhError as e:
        if "403" not in str(e):
            sys.exit(str(e))
    try:
        return threads_ccr(repo, n, pending_comments)
    except GhError as e:
        sys.exit(f"review threads unreadable over GraphQL (403) and the ccr route: {e}")


def count_threads(ts, owner_login):
    """The one settled-thread rule, whichever route read the threads."""
    unresolved = answered = needs_reply = 0
    for t in ts:
        if t["resolved"]:
            continue
        if t.get("pending") and t["login"] == owner_login:
            continue  # held in the owner's unsubmitted review: neither open nor answered
        if t.get("pending"):
            unresolved += 1
        elif t["login"] == owner_login and "?" not in t["body"]:
            answered += 1
        else:
            unresolved += 1
            needs_reply += bool(t["outdated"])
    return unresolved, answered, needs_reply


def is_bot(user):
    return user.get("type") == "Bot" or (user.get("login") or "").endswith("[bot]")


class GhSource:
    """The default route: every read is a `gh api` call; any failure stops."""

    def __init__(self, repo):
        self.repo = repo

    def viewer(self):
        try:
            return gh_try("user").get("login")
        except GhError:
            return None

    def pull(self, n):
        return gh(f"repos/{self.repo}/pulls/{n}")

    def timeline(self, n):
        return [ev for page in pages(f"repos/{self.repo}/issues/{n}/timeline?per_page=100")
                for ev in page]

    def team(self, org, slug):
        try:  # membership may be unreadable to this token: then unverified, never a stop
            name = gh_try(f"orgs/{org}/teams/{slug}").get("name")
            members = sorted(m["login"] for pg in gh_try("--paginate", "--slurp",
                             f"orgs/{org}/teams/{slug}/members?per_page=100") for m in pg)
        except GhError:
            name, members = None, None
        return {"name": name, "members": members}

    def reviews(self, n):
        return [r for page in pages(f"repos/{self.repo}/pulls/{n}/reviews?per_page=100")
                for r in page]

    def review_comments(self, n, rid):
        return [c for cp in pages(f"repos/{self.repo}/pulls/{n}/reviews/{rid}"
                                  "/comments?per_page=100") for c in cp]

    def threads(self, n, pending_comments):
        return threads(self.repo, n, pending_comments)

    def check_runs(self, n, sha):
        return [r for page in pages(f"repos/{self.repo}/commits/{sha}/check-runs?per_page=100")
                for r in page["check_runs"]]

    def statuses(self, n, sha):
        return [s for page in pages(f"repos/{self.repo}/commits/{sha}/status?per_page=100")
                for s in page["statuses"]]


# the fields pr_row uses of each read: what `gaps` names, and `refresh.py --needs` prints
WANTED = {
    "pull": "head.sha, html_url, title, base.ref, draft, state, merged, mergeable_state, user.login",
    "reviews": "every review, oldest first, each: id, state, user.login, and user.type where given",
    "review_threads": "every thread, each: resolved; and where it is not, outdated, last_author, "
                      "and last_body whole where the owner wrote it; over REST, ccr_review_threads and "
                      "comments in its place",
    "check_runs": "every run on the head, each: name, status, conclusion once completed",
    "status": "every commit status on the head, each: context, state",
}
REST_ONLY = ("timeline", "pending_review_comments", "ccr_review_threads", "comments")
LIST_KEY = {"status": "statuses"}  # where a read's list sits under another name than the read's
REVIEW_STATES = ("APPROVED", "CHANGES_REQUESTED", "COMMENTED", "DISMISSED", "PENDING")
STATUS_STATES = ("success", "pending", "failure", "error")
# a check that ended any other way than these is no pass
PASSED = ("success", "neutral", "skipped")
FAILED = ("failure", "timed_out", "cancelled", "action_required", "startup_failure", "stale")
MERGEABLE = (None, "clean", "dirty", "unknown", "blocked", "behind", "unstable", "has_hooks", "draft")


def lacks(entry, *fields):
    """The dotted fields an entry does not hold. A null `user` is a deleted account."""
    out = []
    for path in fields:
        at = entry
        for k in path.split("."):
            if k == "login" and at is None:
                break
            if not isinstance(at, dict) or k not in at:
                out.append(path)
                break
            at = at[k]
    return out


def not_bool(entry, *fields):
    return [f"{k} as true or false" for k in fields if k in entry and not isinstance(entry[k], bool)]


def not_text(entry, *fields):
    """The dotted fields an entry holds as anything but text."""
    out = []
    for path in fields:
        at = entry
        for k in path.split("."):
            at = at.get(k) if isinstance(at, dict) else None
        if not lacks(entry, path) and (not isinstance(at, str) or not at):
            out.append(f"{path} as text")
    return out


def team_gaps(doc):
    ts = doc.get("teams")
    if ts is None:
        return []
    if not isinstance(ts, dict) or any(not isinstance(t, dict) for t in ts.values()):
        return ["teams, by slug, each: name, members"]
    return [f'teams["{s}"]: members as a list of logins' for s, t in ts.items()
            if t.get("members") is not None and (not isinstance(t["members"], list)
                                                 or any(not isinstance(login_of(m), str) for m in t["members"]))]


def rows_of(read, key):
    """A read's list, bare or under the key GitHub gives it; None where it holds neither."""
    v = read
    if isinstance(read, dict):  # a tool may leave an empty list out beside its count
        v = read.get(key, [] if read.get("total_count") == 0 else None)
    return v if isinstance(v, list) and all(isinstance(x, dict) for x in v) else None


def cut_short(read, key):
    """Whether a read says itself that its list is not whole: by its count, or by a further page."""
    if not isinstance(read, dict):
        return False
    page = read.get("pageInfo")
    counts = [read[k] for k in ("total_count", "totalCount") if type(read.get(k)) is int]
    return (any(c > len(read.get(key) or []) for c in counts)
            or isinstance(page, dict) and page.get("hasNextPage") is True)


def dicts(v):
    """The objects of a list, whatever else was written there."""
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def login_of(user):
    return user if isinstance(user, str) else user.get("login") if isinstance(user, dict) else None


def author_of(comment):
    return login_of(comment.get("author") or comment.get("user"))


def held_comments(pr):
    """The comments of the pending reviews a REST document gives."""
    held = pr.get("pending_review_comments")
    return [c for cs in held.values() for c in dicts(cs)] if isinstance(held, dict) else []


def other_pr(row, repo, n):
    """Whether a row's own links or number name another PR than repo#n; one naming none is no evidence."""
    named = [re.search(r"([^/]+/[^/]+)/pulls?/(\d+)(?![^/#?])", str(row.get(k) or "")) for k in ("html_url", "pull_request_url")]
    return (any(m and (m[1].lower(), m[2]) != (repo.lower(), str(n)) for m in named)
            or row.get("number") is not None and str(row["number"]) != str(n))


def gaps(doc, n, owner, repo):
    """Every field `pr_row` needs that the document's reads of one PR lack, one string each.
    What a route cannot read (JsonSource) is not a gap: it comes out unread."""
    pr = (doc.get("prs") or {}).get(str(n))
    if not isinstance(pr, dict):
        return ["no reads"]
    out = [f"{k}, which is no read's name" for k in pr if k not in WANTED and k not in REST_ONLY]

    def each(name, rows, what):
        """`what(row)` gives a row's gaps: each is named once, with the rows it is missing on."""
        seen = {}
        for i, r in enumerate(rows):
            for f in what(r):
                seen.setdefault(f, []).append(str(i + 1))
        out.extend(f"{name}: {f} (entry {', '.join(at)})" for f, at in seen.items())

    out += [f"{k}: every page, since what it holds says more was left out" for k in pr
            if rows_of(pr[k], LIST_KEY.get(k, k)) is not None and cut_short(pr[k], LIST_KEY.get(k, k))]
    pull = pr.get("pull")
    if not isinstance(pull, dict):
        out.append(f"pull ({WANTED['pull']})")
    else:
        out += [f"pull: {f}" for f in lacks(pull, *WANTED["pull"].split(", "))
                + not_bool(pull, "draft", "merged") + not_text(pull, "head.sha", "html_url", "title", "base.ref")]
        asked = pull.get("requested_teams")
        if asked is not None and (not isinstance(asked, list) or len(dicts(asked)) != len(asked)
                                  or any(not isinstance(t.get("slug"), str) for t in asked)):
            out.append("pull: requested_teams as a list, each: slug, name")
        if "state" in pull and pull["state"] not in ("open", "closed"):
            out.append("pull: state as open or closed")
        if pull.get("mergeable_state") not in MERGEABLE:
            out.append("pull: mergeable_state as GitHub writes it")
    filed = {"pull": [pull] if isinstance(pull, dict) else [], "reviews": rows_of(pr.get("reviews"), "reviews"),
             "review_threads": [c for t in rows_of(pr.get("review_threads"), "review_threads") or []
                                for c in dicts(t.get("comments"))],
             "comments": rows_of(pr.get("comments"), "comments"), "pending_review_comments": held_comments(pr)}
    out += [f"{k}: another PR's, by its own link or number" for k, rows in filed.items()
            if any(other_pr(x, repo, n) for x in rows or [])]
    head = pull.get("head") if isinstance(pull, dict) else None
    head = head.get("sha") if isinstance(head, dict) else None
    ci = {"check_runs": [x.get("head_sha") for x in rows_of(pr.get("check_runs"), "check_runs") or []],
          "status": [pr["status"].get("sha")] if isinstance(pr.get("status"), dict) else []}
    out += [f"{k}: read at another commit than pull's head.sha; read both again" for k, shas in ci.items()
            if head and any(x not in (None, head) for x in shas)]
    rows = rows_of(pr.get("reviews"), "reviews")
    if rows is None:
        out.append(f"reviews ({WANTED['reviews']})")
    else:
        each("reviews", rows, lambda r: lacks(r, "state", "user.login")
             + (not_text(r, "user.login") if r.get("user") is not None else [])
             + (["id"] if r.get("state") == "PENDING" and "id" not in r else [])
             + (["state as GitHub writes it"] if r.get("state", "PENDING") not in REVIEW_STATES else []))
    if pr.get("ccr_review_threads") is not None:
        out += ccr_gaps(pr, owner)
    else:
        rows = rows_of(pr.get("review_threads"), "review_threads")
        if rows is None:
            out.append(f"review_threads ({WANTED['review_threads']})")
        else:
            each("review_threads", rows, lambda t: thread_gaps(t, owner))
    rows = rows_of(pr.get("check_runs"), "check_runs")
    if rows is None:
        out.append(f"check_runs ({WANTED['check_runs']})")
    else:
        each("check_runs", rows, lambda r: lacks(r, "name", "status") + not_text(r, "name", "status")
             + ([] if r.get("status") != "completed" else ["conclusion"] if not r.get("conclusion")
                else ["conclusion as GitHub writes it"] if r["conclusion"] not in PASSED + FAILED else []))
    rows = rows_of(pr.get("status"), "statuses")
    if rows is None:
        out.append(f"status ({WANTED['status']})")
    else:
        each("status", rows, lambda s: lacks(s, "context", "state") + not_text(s, "context")
             + (["state as GitHub writes it"] if s.get("state", "error") not in STATUS_STATES else []))
    held = pr.get("pending_review_comments")
    if held is not None and (not isinstance(held, dict) or any(
            not isinstance(cs, list) or len(dicts(cs)) != len(cs) or any(lacks(c, "id", "user.login") for c in cs)
            for cs in held.values())):
        out.append("pending_review_comments (by review id, every comment, each: id, user.login)")
    if pr.get("timeline") is not None:
        rows = rows_of(pr["timeline"], "timeline")
        if rows is None:
            out.append("timeline (every event, each: event)")
        else:
            each("timeline", rows, lambda ev: lacks(ev, "event"))
    return out


def thread_gaps(t, owner):
    if "is_resolved" not in t:  # the short form
        got = lacks(t, "resolved") + not_bool(t, "resolved", "outdated")
        if t.get("resolved") is False:
            got += lacks(t, "outdated", "last_author")
            if t.get("last_author") == owner and not isinstance(t.get("last_body"), str):
                got.append("last_body")
        return got
    got = not_bool(t, "is_resolved", "is_outdated")
    if t["is_resolved"] is False:
        got += lacks(t, "is_outdated", "comments")
        last = (dicts(t.get("comments")) or [{"author": None}])[-1]
        if "comments" in t and dicts(t["comments"]) != t["comments"]:
            got.append("comments as a list of them")
        elif "comments" in t and cut_short(t, "comments"):
            got.append("its comments: every page, since the thread counts more")
        if "author" not in last and "user" not in last:
            got.append("the last comment's author")
        elif author_of(last) == owner and not isinstance(last.get("body"), str):
            got.append("the last comment's body")
    return got


def ccr_gaps(pr, owner):
    threads = rows_of(pr["ccr_review_threads"], "ccr_review_threads")
    comments = rows_of(pr.get("comments"), "comments")
    if threads is None:
        return ["ccr_review_threads (every thread, each: resolved; and where it is not, outdated, "
                "comment_ids, of which only the last is used)"]
    if comments is None:
        return ["comments (each unresolved thread's last, each: id, user.login, body)"]
    held = held_comments(pr)
    by_id = {str(c.get("id")): c for c in comments + held}
    out = ["comments: id"] if any("id" not in c for c in comments) else []
    for i, t in enumerate(threads):
        got = lacks(t, "resolved") + not_bool(t, "resolved", "outdated")
        if t.get("resolved") is False:
            got += lacks(t, "outdated", "comment_ids")
            named = t.get("comment_ids")
            if named is not None and not isinstance(named, list):
                got.append("comment_ids as a list")
            last = named[-1] if isinstance(named, list) and named else None
            c = by_id.get(str(last))
            if last is not None and c is None:
                got.append(f"comment {last}, which is in neither comments nor a pending "
                           "review's comments")
            elif c is not None:
                got += [f"comment {last}: {f}" for f in lacks(c, "user.login")
                        + (["body"] if login_of(c.get("user")) == owner
                           and c not in held and not isinstance(c.get("body"), str) else [])]
        out += [f"ccr_review_threads: {f} (entry {i + 1})" for f in got]
    return out


def unread(doc, n, owner):
    """What the document's reads leave unread, the page then saying so, one string each."""
    pr = (doc.get("prs") or {}).get(str(n)) or {}
    pull = pr.get("pull") if isinstance(pr.get("pull"), dict) else {}
    out = []
    if pull.get("requested_teams") is None:
        out.append("pull: requested_teams, each: slug, name (REST)")
    known = doc.get("teams") if isinstance(doc.get("teams"), dict) else {}
    out += [f'teams["{t.get("slug")}"], requested on it: name, members (REST)'
            for t in dicts(pull.get("requested_teams")) if str(t.get("slug")) not in known]
    if pull.get("draft") is not False and pr.get("timeline") is None:
        out.append("timeline, where the PR is a draft: every event, each: event (REST)")
    held = pr.get("pending_review_comments")
    for r in rows_of(pr.get("reviews"), "reviews") or []:
        if (r.get("state") == "PENDING" and login_of(r.get("user")) == owner
                and str(r.get("id")) not in (held if isinstance(held, dict) else {})):
            out.append(f'pending_review_comments["{r.get("id")}"], each: id, user.login (REST)')
    return out


class JsonSource:
    """One repository's reads handed over as one document, from the GitHub MCP tools or
    from REST. Gather every page of each read (`page`, or `after` for review threads)
    before writing it. **A read may be pasted whole, or cut to the fields below, which
    are all `pr_row` uses**: both give the same rows.

    {"viewer": "LOGIN",                         # get_me; null where it cannot be read
     "teams": {"SLUG": {"name": ..., "members": [LOGIN, ...]}},   # get_team_members
     "prs": {"101": {
        "pull": {"head": {"sha": ...}, "html_url": ..., "title": ..., "base": {"ref": ...},
                 "draft": false, "state": "open", "merged": false,
                 "mergeable_state": "clean", "user": {"login": ...}},
                                                # pull_request_read get
        "reviews": [{"id": 1, "state": "APPROVED", "user": {"login": ...}}],
                                                # get_reviews, oldest first; the user's `type` where given
        "review_threads": [{"resolved": true},
                           {"resolved": false, "outdated": false, "last_author": LOGIN,
                            "last_body": ...}], # get_review_comments
        "check_runs": [{"name": ..., "status": "completed", "conclusion": "success"}],
                                                # get_check_runs
        "status": [{"context": ..., "state": "success"}]}}}      # get_status

    A thread's `last_body` is asked for only where the owner wrote that comment, and whole:
    a `?` anywhere in it keeps the thread open. Pasted whole, a thread is the tool's own
    (`is_resolved`, `is_outdated`, `comments`), and the checks and statuses may stay under
    the `check_runs` and `statuses` keys they came in.

    **A field left out stops the script by name** (`gaps`): never guessed, never zero, bar a
    list the tool itself left out beside a `total_count` of 0, which is empty. A
    read whose own count is above its list, or whose `pageInfo` names a next page, stops it too, and
    so do checks or statuses naming another commit (`head_sha`, `sha`) than the pull's head,
    and a pull, review or comment whose own link names another PR than its key. A
    value GitHub itself gave as null, such as a mergeable state, is written null.
    **What these tools cannot read is unread instead**, and the page says so (`unread`):
    a draft's ready history (`ever_ready` null, `ever_ready_read` false: no
    timeline read); the PR's requested teams (`requested_teams` null,
    `requested_teams_read` false: `get` omits them); and, where the owner has a
    PENDING review, its draft count (`owner_pending_read` false,
    `owner_pending_drafts` null, `owner_pending_review` its id), since its
    comments have no read and thread comments carry no state. Each thread whose
    last comment is the owner's is then counted held in that review: neither open
    nor answered. So it is in `review_threads` even with that review's comments read, unless
    they are none: only `ccr_review_threads` says which comment a thread ends in. A team missing from `teams` has null name and members. `status` is
    never one of these: an external check (a visual-diff service, a deploy preview) may
    report only there.

    Plain REST reads, with every page of each, where neither `gh` nor the MCP tools are
    available, write the same document and can read more:

     "viewer": GET user's login, else null
     "teams": orgs/{org}/teams/{slug} and its /members, where readable
     "prs": {"101": {
        "pull": pulls/{n},                      # with requested_teams, each slug and name: read
        "timeline": issues/{n}/timeline,        # each `event`: the ready history, read
        "reviews": pulls/{n}/reviews,
        "pending_review_comments": {"<review id>": pulls/{n}/reviews/{id}/comments},
                                                # one per PENDING review returned: id, user.login
        "ccr_review_threads": pulls/{n}/ccr/review_threads,
                                                # resolved, outdated, the last of comment_ids
        "comments": pulls/{n}/comments,         # id, user.login, body; in place of review_threads
        "check_runs": commits/{sha}/check-runs,
        "status": commits/{sha}/status}}

    GraphQL is not needed: the ccr threads route is the one the gh route falls
    back to, read by the same rule. Absent `timeline` is unread, as on the MCP
    route, never "never ready". `pending_review_comments` is required for each
    PENDING review the reviews list returns: without it the review's count is
    unread, and a thread whose last comment is in it is found in no read, which
    stops the script, as does any thread comment found in neither read.
    """

    def __init__(self, doc):
        self.doc = doc

    def _pr(self, n):
        pr = self.doc.get("prs", {}).get(str(n))
        if pr is None:
            sys.exit(f"--from-json: PR {n} lacks: no reads")
        return pr

    def _need(self, n, key):
        return self._pr(n)[key]  # `gaps` has shown it is there

    def viewer(self):
        return login_of(self.doc.get("viewer"))

    def pull(self, n):
        p = dict(self._need(n, "pull"))
        p.setdefault("requested_teams", None)  # `get` omits it: unread, never none requested
        return p

    def timeline(self, n):
        return rows_of(self._pr(n).get("timeline"), "timeline")  # absent on the MCP route: unread, None

    def team(self, org, slug):
        t = (self.doc.get("teams") or {}).get(slug) or {}
        m = t.get("members")
        return {"name": t.get("name"), "members": sorted(map(login_of, m)) if m is not None else None}

    def reviews(self, n):
        return rows_of(self._need(n, "reviews"), "reviews")

    def review_comments(self, n, rid):
        # no MCP read of a pending review's comments: unread unless REST gave them
        return (self._pr(n).get("pending_review_comments") or {}).get(str(rid))

    def threads(self, n, pending_comments):
        if self._pr(n).get("ccr_review_threads") is not None:  # the REST route
            # ids as text, as `gaps` matched them: a copied one may be either
            by_id = {str(c["id"]): c for c in rows_of(self._need(n, "comments"), "comments")}
            ts = [dict(t, comment_ids=[str(i) for i in t.get("comment_ids") or []])
                  for t in rows_of(self._pr(n)["ccr_review_threads"], "ccr_review_threads")]
            return ccr_rows(ts, by_id, {str(k): c for k, c in pending_comments.items()}, lambda cid: {})
        out = []
        for t in rows_of(self._need(n, "review_threads"), "review_threads"):
            if "is_resolved" in t:  # as the tool returned it
                last = (t.get("comments") or [{}])[-1]
                t = {"resolved": t["is_resolved"], "outdated": t.get("is_outdated"),
                     "last_author": author_of(last), "last_body": last.get("body")}
            # neither form says whether a comment sits in an unsubmitted review: pending None
            out.append(dict(resolved=t["resolved"], outdated=bool(t.get("outdated")),
                            login=t.get("last_author"), body=t.get("last_body") or "", pending=None))
        return out

    def check_runs(self, n, sha):
        return rows_of(self._need(n, "check_runs"), "check_runs")

    def statuses(self, n, sha):
        return rows_of(self._need(n, "status"), "statuses")


def pr_row(src, repo, n, owner, owner_reads, extra_teams):
    """One PR's row: the one transform both routes share."""
    p = src.pull(n)
    sha = p["head"]["sha"]
    # a draft that was ever ready is held (draft state): read from the timeline,
    # never from a record; a failed read stops the script like any other
    ever_ready = False
    if p["draft"]:
        events = src.timeline(n)
        ever_ready = None if events is None else any(
            ev.get("event") in ("ready_for_review", "convert_to_draft") for ev in events)
    org = repo.split("/", 1)[0]
    teams = {}
    requested_read = p.get("requested_teams") is not None or isinstance(src, GhSource)
    for slug in sorted({t.get("slug") for t in p.get("requested_teams") or []} | set(extra_teams)):
        if slug:
            teams[slug] = src.team(org, slug)
    latest, pending_comments, own_pending, reviewed_by = {}, {}, None, set()
    author = (p.get("user") or {}).get("login")
    for r in src.reviews(n):  # chronological, so the last state per reviewer wins
        u = r.get("user") or {}
        if (r["state"] in ("APPROVED", "CHANGES_REQUESTED", "COMMENTED")
                and not is_bot(u) and u.get("login") not in (None, "", "ghost", author)):
            reviewed_by.add(u["login"])
        if u.get("login") in (None, "", "ghost"):  # a deleted account: GitHub names them all "ghost"
            if r["state"] == "CHANGES_REQUESTED":
                latest["ghost"] = (r["state"], False)
        elif r["state"] in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            latest[u["login"]] = (r["state"], is_bot(u))
        elif r["state"] == "PENDING":
            cs = src.review_comments(n, r["id"])
            pending_comments.update({c["id"]: c for c in cs or []})
            if u.get("login") == owner:
                own_pending = (r["id"], None if cs is None else len(cs))
    # where its comments could not be read, the owner's pending review is unread
    owner_read = owner_reads and not (own_pending and own_pending[1] is None)
    approvals = [u for u, (s, bot) in latest.items() if s == "APPROVED" and not bot]
    changes = [u for u, (s, _) in latest.items() if s == "CHANGES_REQUESTED"]
    ts = src.threads(n, pending_comments)
    if own_pending:
        # where which comments sit in the owner's pending review is unread, each thread
        # whose last comment is theirs may be held there: counted held, never answered
        for t in ts:
            if t["login"] == owner and (own_pending[1] is None or (own_pending[1] and t["pending"] is None)):
                t["pending"] = True
    unresolved, answered, needs_reply = count_threads(ts, owner)
    runs, statuses = src.check_runs(n, sha), src.statuses(n, sha)
    fail = sorted({r["name"] for r in runs
                   if r["status"] == "completed" and r.get("conclusion") not in PASSED}
                  | {s["context"] for s in statuses if s["state"] in ("failure", "error")})
    pending = sorted({r["name"] for r in runs if r["status"] != "completed"}
                     | {s["context"] for s in statuses if s["state"] == "pending"})
    return dict(repo=repo, pr=str(n), url=p["html_url"], title=p["title"],
                sha=sha, base=p["base"]["ref"], draft=p["draft"], state=p["state"],
                merged=p["merged"], mergeable=p.get("mergeable_state"),
                requested_teams=[{"slug": t.get("slug"), "name": t.get("name")}
                                 for t in p.get("requested_teams") or []]
                if requested_read else None,
                requested_teams_read=requested_read,
                reviewed_by=sorted(reviewed_by), ever_ready=ever_ready, teams=teams,
                approvals=approvals, changes=changes, unresolved=unresolved, answered=answered,
                needs_reply=needs_reply,
                ever_ready_read=ever_ready is not None,
                owner_pending_drafts=(own_pending[1] if own_pending else 0)
                if owner_read else None,
                owner_pending_review=own_pending[0] if own_pending and owner_reads
                else None,
                owner_pending_read=owner_read,
                checks=len(runs) + len(statuses), fail=fail, pending=pending)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="owner/name")
    ap.add_argument("--owner", required=True, help="the owner's account login")
    ap.add_argument("--team", action="append", default=[],
                    help="a team slug whose membership the PR steps check, beside requested teams")
    ap.add_argument("--from-json", metavar="FILE",
                    help="read nothing: take the reads from this JSON document, - for stdin")
    ap.add_argument("prs", nargs="*")
    a = ap.parse_args()
    if a.from_json:
        with (sys.stdin if a.from_json == "-" else open(a.from_json, encoding="utf-8")) as f:
            src = JsonSource(json.load(f))
        prs = a.prs or list(src.doc.get("prs") or {})
        if not prs:
            sys.exit("--from-json: the document names no PR")
        wrong = team_gaps(src.doc) + [f"PR {n} lacks: " + "; ".join(g) for n in prs
                                      for g in [gaps(src.doc, n, a.owner, a.repo)] if g]
        if wrong:
            sys.exit("--from-json: " + " | ".join(wrong))
    else:
        if not a.prs:
            ap.error("name the PRs to read")
        src, prs = GhSource(a.repo), a.prs
    # a pending review is shown only to its author: read as anyone else, it is unread
    owner_reads = src.viewer() == a.owner
    rows = [pr_row(src, a.repo, n, a.owner, owner_reads, a.team) for n in prs]
    # the read's time, carried by mergeq.py and prsteps.py, which build.py checks is this turn's
    read_at = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for r in rows:
        r["readAt"] = read_at
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
