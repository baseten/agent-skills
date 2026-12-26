#!/usr/bin/env python3
"""Run owner-channel's work-queue prdata.py and mergeq.py against a stubbed `gh`,
and its other steps against fake states.

    python3 -I scripts/test_work_queue_prdata.py

Standard library only. A fake `gh` on PATH answers each `gh api` route from a
fixture and fails every other route with HTTP 404, as GitHub does, so the
scripts run unchanged. The fixture is the shape reported from a live run
(owner's report, 2026-11-18): the owner's PENDING review on a PR, whose comment
ids appear in the thread listing but 404 on pulls/comments/{id}. Each case
asserts what the scripts emit, and that every other failed read still stops.

refresh.py, with snapshot.py and checks.py under it, is run on snapshot.example.json and on
snapshots with faults, over no page and over pages already in use (#359).

prdata.py's --from-json route is run on the GitHub MCP tools' reads, in the shapes
they returned live (2026-11-20), including what they cannot read, and on the same
fixture's REST reads in the document's REST form, which must emit what `gh` does.
refresh.py runs the whole pipeline over that REST document.

The drafts the owner posts (2026-11-27): every kind is checked by build.py, carried
and ticked by carry.py, and pruned by prune.py only where it is bound to a PR; a
state carrying only the earlier `replies` still loads; cards sharing an id are
collapsed, the build's copy winning bar a saved owner answer.
"""
import datetime
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WQ = os.path.join(ROOT, "skills", "owner-channel", "assets", "work-queue")
REPO, N, OWNER = "acme/api", "101", "owner"

FAKE_GH = r'''#!/usr/bin/env python3 -I
import json, os, sys
fx = json.load(open(os.environ["FAKE_GH_FIXTURE"]))
args = [a for a in sys.argv[2:] if a not in ("--paginate", "--slurp")]
slurp = "--slurp" in sys.argv
route = args[0]
if route == "graphql":
    g = fx.get("graphql")
    if g is None:
        sys.exit("gh: GitHub GraphQL is not available (HTTP 403)")
    print(json.dumps([g]))
    sys.exit(0)
key = route.split("?")[0]
if key not in fx:
    sys.stderr.write(f"gh: Not Found (HTTP 404) {key}\n")
    sys.exit(1)
print(json.dumps([fx[key]] if slurp else fx[key]))
'''


def run(tmp, args, **kw):
    """Run a script and return what it printed less the temporary directory's path, whose
    random name can hold a short id a check looks for, present or absent."""
    r = subprocess.run(args, capture_output=True, text=True, **kw)
    r.stdout, r.stderr = r.stdout.replace(tmp, ""), r.stderr.replace(tmp, "")
    return r


def comment(cid, login, body):
    return {"id": cid, "user": {"login": login}, "body": body}


def base_fixture():
    p = f"repos/{REPO}/pulls/{N}"
    reviewer_q = comment(1001, "rev", "Why this default?")
    owner_pending_reply = comment(5001, OWNER, "Because the API requires it")
    owner_pending_new = comment(5002, OWNER, "Note to self: rename")
    reviewer_q2 = comment(1002, "rev", "Typo here")
    owner_done = comment(1003, OWNER, "Fixed in abc1234")
    reviewer_open = comment(1004, "rev", "Please add a test")
    return {
        "user": {"login": OWNER},
        p: {"head": {"sha": "f" * 40}, "html_url": f"https://github.com/{REPO}/pull/{N}",
            "title": "Add thing", "base": {"ref": "main"}, "draft": False, "state": "open",
            "merged": False, "mergeable_state": "clean", "user": {"login": "author"},
            "requested_teams": [{"slug": "acme-platform", "name": "Acme Platform"}]},
        f"{p}/reviews": [
            {"id": 800, "state": "APPROVED", "user": {"login": "rev", "type": "User"}},
            {"id": 900, "state": "PENDING", "user": {"login": OWNER, "type": "User"}},
        ],
        f"{p}/reviews/900/comments": [owner_pending_reply, owner_pending_new],
        # submitted comments only: the pending review's are absent, as on GitHub
        f"{p}/comments": [reviewer_q, reviewer_q2, owner_done, reviewer_open],
        f"{p}/ccr/review_threads": [
            {"comment_ids": [1001, 5001], "resolved": False, "outdated": False},
            {"comment_ids": [5002], "resolved": False, "outdated": False},
            {"comment_ids": [1002, 1003], "resolved": False, "outdated": False},
            {"comment_ids": [1004], "resolved": False, "outdated": True},
        ],
        f"repos/{REPO}/commits/{'f' * 40}/check-runs": {
            "check_runs": [{"name": "ci", "status": "completed", "conclusion": "success"}]},
        f"repos/{REPO}/commits/{'f' * 40}/status": {"statuses": []},
    }


def graphql_threads(fx):
    def node(login, body, state="SUBMITTED"):
        return {"author": {"login": login}, "body": body, "state": state}
    nodes = [
        {"isResolved": False, "isOutdated": False,
         "comments": {"nodes": [node(OWNER, "Because the API requires it", "PENDING")]}},
        {"isResolved": False, "isOutdated": False,
         "comments": {"nodes": [node(OWNER, "Note to self: rename", "PENDING")]}},
        {"isResolved": False, "isOutdated": False,
         "comments": {"nodes": [node(OWNER, "Fixed in abc1234")]}},
        {"isResolved": False, "isOutdated": True,
         "comments": {"nodes": [node("rev", "Please add a test")]}},
    ]
    fx["graphql"] = {"data": {"repository": {"pullRequest": {"reviewThreads": {
        "nodes": nodes, "pageInfo": {"hasNextPage": False, "endCursor": None}}}}}}
    return fx


def run_prdata(tmp, fx):
    fxp = os.path.join(tmp, "fixture.json")
    with open(fxp, "w") as f:
        json.dump(fx, f)
    env = dict(os.environ, FAKE_GH_FIXTURE=fxp, PATH=tmp + os.pathsep + os.environ["PATH"])
    return run(tmp, [sys.executable, "-I", os.path.join(WQ, "prdata.py"),
                     "--repo", REPO, "--owner", OWNER, N], env=env)


def expect_counts(name, r):
    assert r.returncode == 0, f"{name}: prdata.py failed: {r.stderr}"
    d = json.loads(r.stdout)[0]
    got = {k: d[k] for k in ("unresolved", "answered", "needs_reply",
                             "owner_pending_drafts", "owner_pending_review")}
    want = {"unresolved": 1, "answered": 1, "needs_reply": 1,
            "owner_pending_drafts": 2, "owner_pending_review": 900}
    assert got == want, f"{name}: {got} != {want}"
    print(f"ok  {name}: {got}")
    return r.stdout


def mcp_doc(pending=False, draft=False, viewer=OWNER):
    """One PR's reads as the GitHub MCP tools return them (shapes read live, 2026-11-20)."""
    pull = {"number": int(N), "head": {"sha": "f" * 40}, "html_url": f"https://github.com/{REPO}/pull/{N}",
            "title": "Add thing", "base": {"ref": "main"}, "draft": draft, "state": "open",
            "merged": False, "mergeable_state": "unknown", "user": {"login": "author"}}
    reviews = [{"id": 700, "state": "APPROVED", "user": {"login": "chatgpt-codex-connector[bot]"}},
               {"id": 800, "state": "APPROVED", "user": {"login": "rev"}}]
    if pending:
        reviews.append({"id": 900, "state": "PENDING", "user": {"login": OWNER}})
    threads = [
        {"is_resolved": False, "is_outdated": False,
         "comments": [{"author": "rev", "body": "Typo here"},
                      {"author": OWNER, "body": "Fixed in abc1234"}]},
        {"is_resolved": False, "is_outdated": True,
         "comments": [{"author": "rev", "body": "Please add a test"}]},
        {"is_resolved": False, "is_outdated": False,
         "comments": [{"author": "rev", "body": "Why?"}, {"author": OWNER, "body": "Shall I?"}]},
        {"is_resolved": True, "is_outdated": False,
         "comments": [{"author": "rev", "body": "Nit"}]}]
    return {"viewer": viewer,
            "teams": {"acme-platform": {"name": "Acme Platform", "members": ["rev", "kim"]}},
            "prs": {N: {"pull": pull, "reviews": reviews, "review_threads": threads,
                        "check_runs": {"total_count": 1, "check_runs": [
                            {"name": "ci", "status": "completed", "conclusion": "success"}]},
                        "status": {"state": "pending", "statuses": [], "total_count": 0}}}}


def run_json(tmp, doc, stdin=False, team=()):
    args = [sys.executable, "-I", os.path.join(WQ, "prdata.py"), "--repo", REPO, "--owner", OWNER]
    for t in team:
        args += ["--team", t]
    env = {"PATH": "/nonexistent"}  # no gh: the JSON route must read nothing
    if stdin:
        return run(tmp, args + ["--from-json", "-"], input=json.dumps(doc), env=env)
    dp = os.path.join(tmp, "reads.json")
    with open(dp, "w") as f:
        json.dump(doc, f)
    return run(tmp, args + ["--from-json", dp], env=env)


def without_read_at(stdout):
    """The rows minus readAt, the wall-clock time of the read: two runs a moment
    apart straddle a second often enough to fail CI."""
    return [{k: v for k, v in d.items() if k != "readAt"} for d in json.loads(stdout)]


def json_route(tmp, gh_out):
    r = run_json(tmp, mcp_doc(), team=["acme-platform"])
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)[0]
    assert set(d) == set(json.loads(gh_out)[0]), "the JSON route emits the gh route's fields"
    got = {k: d[k] for k in ("unresolved", "answered", "needs_reply", "approvals", "reviewed_by",
                             "owner_pending_drafts", "owner_pending_review", "owner_pending_read",
                             "checks", "mergeable", "teams", "requested_teams",
                             "requested_teams_read")}
    want = {"unresolved": 2, "answered": 1, "needs_reply": 1, "approvals": ["rev"],
            "reviewed_by": ["rev"], "owner_pending_drafts": 0, "owner_pending_review": None,
            "owner_pending_read": True, "checks": 1, "mergeable": "unknown",
            "requested_teams": None, "requested_teams_read": False,
            "teams": {"acme-platform": {"name": "Acme Platform", "members": ["kim", "rev"]}}}
    assert got == want, f"MCP shape: {got} != {want}"
    print("ok  --from-json: the owner's non-question reply is answered, a question is not;"
          " a [bot] login never approves; mergeable unknown stays unknown")
    r2 = run_json(tmp, mcp_doc(), stdin=True, team=["acme-platform"])
    assert r2.returncode == 0, r2.stderr
    assert without_read_at(r2.stdout) == without_read_at(r.stdout), (r2.stdout, r.stdout)
    print("ok  --from-json - reads the document from stdin")
    doc = mcp_doc()
    doc["prs"][N]["status"]["statuses"] = [{"context": "UI Tests", "state": "pending"}]
    d = json.loads(run_json(tmp, doc).stdout)[0]
    assert (d["pending"], d["checks"]) == (["UI Tests"], 2), d
    print("ok  --from-json: a commit status counts beside the check runs")

    d = json.loads(run_json(tmp, mcp_doc(pending=True)).stdout)[0]
    got = (d["owner_pending_read"], d["owner_pending_drafts"], d["owner_pending_review"])
    assert got == (False, None, 900), got
    assert (d["answered"], d["unresolved"]) == (0, 1), d  # both owner-last threads held
    print("ok  --from-json: the owner's PENDING review is seen, its count unread (null), never 0;"
          " their own last reply is counted held, never answered")
    doc = mcp_doc()
    doc["prs"] = {}
    r = run_json(tmp, doc)
    assert r.returncode != 0 and "no PR" in r.stderr, r
    print("ok  --from-json: a document naming no PR stops the script")

    d = json.loads(run_json(tmp, mcp_doc(draft=True)).stdout)[0]
    assert (d["ever_ready"], d["ever_ready_read"]) == (None, False), d
    print("ok  --from-json: a draft's ready history is unread, ever_ready null")
    d = json.loads(run_json(tmp, mcp_doc(viewer=None)).stdout)[0]
    assert (d["owner_pending_read"], d["owner_pending_drafts"]) == (False, None), d
    print("ok  --from-json with no viewer: the owner's pending review is unread")
    d = json.loads(run_json(tmp, mcp_doc(), team=["other-team"]).stdout)[0]
    assert d["teams"]["other-team"] == {"name": None, "members": None}, d["teams"]
    print("ok  --from-json: a team with no reads has null members, unverified")

    for label, change in (("no check runs", lambda pr: pr.pop("check_runs")),
                          ("no review threads", lambda pr: pr.pop("review_threads")),
                          ("no reviews", lambda pr: pr.pop("reviews")),
                          ("no commit statuses", lambda pr: pr.pop("status"))):
        doc = mcp_doc()
        change(doc["prs"][N])
        r = run_json(tmp, doc)
        assert r.returncode != 0 and r.stderr, f"{label}: must stop, rc={r.returncode}"
        print(f"ok  --from-json: {label} stops the script")


def short_reads(doc, owner=OWNER):
    """The document cut to the fewest fields prdata.py's JsonSource asks for."""
    pick = lambda d, *ks: {k: d[k] for k in ks if k in d}
    prs = {}
    for n, pr in doc["prs"].items():
        p = pr["pull"]
        new = {"pull": dict(pick(p, "html_url", "title", "draft", "state", "merged", "mergeable_state"),
                            head=pick(p["head"], "sha"), base=pick(p["base"], "ref"), user=pick(p["user"], "login")),
               "reviews": [dict(pick(r, "id", "state"), user=pick(r["user"], "login")) for r in pr["reviews"]],
               "check_runs": [pick(r, "name", "status", "conclusion") for r in pr["check_runs"]["check_runs"]],
               "status": [pick(x, "context", "state") for x in pr["status"]["statuses"]], "review_threads": []}
        for t in pr["review_threads"]:
            last = t["comments"][-1]
            row = {"resolved": t["is_resolved"]}
            if not t["is_resolved"]:
                row.update(outdated=t["is_outdated"], last_author=last["author"])
                if last["author"] == owner:
                    row["last_body"] = last["body"]
            new["review_threads"].append(row)
        prs[n] = new
    return dict(doc, prs=prs)


def minimal_reads(tmp):
    """The fewest fields give the rows the whole reads do, and one fewer is refused by name."""
    for kw in ({}, {"pending": True}, {"draft": True}, {"viewer": None}):
        doc = mcp_doc(**kw)
        doc["prs"][N]["status"]["statuses"] = [{"context": "UI Tests", "state": "pending", "id": 4}]
        full, short = run_json(tmp, doc, team=["acme-platform"]), run_json(tmp, short_reads(doc), team=["acme-platform"])
        assert full.returncode == 0 and short.returncode == 0, (full.stderr, short.stderr)
        assert without_read_at(full.stdout) == without_read_at(short.stdout), kw
        assert len(json.dumps(short_reads(doc))) < len(json.dumps(doc))
    print("ok  --from-json: the fewest fields give the same row as the whole reads, pending review and draft too")

    def cut(path):
        doc = short_reads(mcp_doc())
        doc["prs"][N]["status"] = [{"context": "UI Tests", "state": "success"}]
        at = doc["prs"][N]
        for k in path[:-1]:
            at = at[k]
        del at[path[-1]]
        return doc
    for path, said in ((("pull", "draft"), "pull: draft"), (("pull", "merged"), "pull: merged"),
                       (("pull", "mergeable_state"), "pull: mergeable_state"), (("pull", "state"), "pull: state"),
                       (("pull", "head", "sha"), "pull: head.sha"), (("pull", "base", "ref"), "pull: base.ref"),
                       (("pull", "user"), "pull: user.login"), (("reviews", 0, "state"), "reviews: state"),
                       (("reviews", 0, "user"), "reviews: user.login"),
                       (("review_threads", 0, "resolved"), "review_threads: resolved"),
                       (("review_threads", 0, "outdated"), "review_threads: outdated"),
                       (("review_threads", 0, "last_author"), "review_threads: last_author"),
                       (("review_threads", 0, "last_body"), "review_threads: last_body"),
                       (("check_runs", 0, "status"), "check_runs: status"),
                       (("check_runs", 0, "conclusion"), "check_runs: conclusion"),
                       (("status", 0, "state"), "status: state")):
        r = run_json(tmp, cut(path))
        assert r.returncode != 0 and said in r.stderr and "Traceback" not in r.stderr, (path, r.stderr)
    doc = short_reads(mcp_doc())
    doc["prs"][N]["reviews"][1]["state"] = "changes_requested"
    doc["prs"][N]["pull"]["draft"] = "false"
    doc["prs"][N]["checks"] = []
    r = run_json(tmp, doc)
    assert r.returncode != 0 and all(x in r.stderr for x in (
        "state as GitHub writes it", "draft as true or false", "checks, which is no read's name")), r.stderr
    print("ok  --from-json: each field left out, or written as GitHub never writes it, stops the script by name")
    doc = short_reads(mcp_doc(pending=True))
    doc["prs"][N]["pending_review_comments"] = {"900": [{"id": 1, "user": {"login": OWNER}}]}
    d = json.loads(run_json(tmp, doc).stdout)[0]
    assert (d["owner_pending_drafts"], d["answered"]) == (1, 0), d
    print("ok  --from-json: a short thread the owner wrote last may sit in their unsubmitted review: never answered")


def rest_doc(fx):
    """The gh fixture's REST reads, written into the document's REST form."""
    p = f"repos/{REPO}/pulls/{N}"
    sha = fx[p]["head"]["sha"]
    pending = {str(r["id"]): fx[f"{p}/reviews/{r['id']}/comments"]
               for r in fx[f"{p}/reviews"] if r["state"] == "PENDING"}
    pr = {"pull": fx[p], "reviews": fx[f"{p}/reviews"], "pending_review_comments": pending,
          "ccr_review_threads": fx[f"{p}/ccr/review_threads"], "comments": fx[f"{p}/comments"],
          "check_runs": fx[f"repos/{REPO}/commits/{sha}/check-runs"],
          "status": fx[f"repos/{REPO}/commits/{sha}/status"]}
    if f"repos/{REPO}/issues/{N}/timeline" in fx:
        pr["timeline"] = fx[f"repos/{REPO}/issues/{N}/timeline"]
    return {"viewer": fx["user"]["login"], "prs": {N: pr}}


def rest_route(tmp, gh_out):
    fx = base_fixture()
    fx[f"repos/{REPO}/issues/{N}/timeline"] = []
    r = run_json(tmp, rest_doc(fx))
    assert r.returncode == 0, r.stderr
    assert without_read_at(r.stdout) == without_read_at(gh_out), \
        f"REST form differs from gh: {r.stdout} vs {gh_out}"
    print("ok  --from-json REST form: the gh route's output exactly, pending review and"
          " requested teams read, threads by the ccr route")
    doc = rest_doc(fx)
    doc["prs"][N]["comments"] = []
    r = run_json(tmp, doc)
    assert r.returncode != 0 and "neither" in r.stderr, r
    print("ok  --from-json REST form: a thread's last comment in no read stops the script")
    doc = rest_doc(fx)
    del doc["prs"][N]["timeline"]
    doc["prs"][N]["pull"] = dict(doc["prs"][N]["pull"], draft=True)
    d = json.loads(run_json(tmp, doc).stdout)[0]
    assert (d["ever_ready"], d["ever_ready_read"]) == (None, False), d
    print("ok  --from-json REST form: a draft with no timeline key is unread, never 'never ready'")

    refresh_reads(tmp, fx)


def now(minutes_ago=0):
    t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=minutes_ago)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def example(**kw):
    """snapshot.example.json as a sweep of this moment would have written it."""
    with open(os.path.join(WQ, "snapshot.example.json"), encoding="utf-8") as f:
        return dict(json.load(f), readAt=now(), **kw)


def page_state(path):
    page = open(path, encoding="utf-8").read()
    a = page.index('<script id="state" type="application/json">') + 43
    return json.loads(page[a:page.index("</script>", a)])


def live_page(path, state):
    with open(path, "w", encoding="utf-8") as f:
        f.write('<script id="state" type="application/json">' + json.dumps(state) + "</script>")
    return path


def refresher(tmp):
    """`go(snapshot, *flags)` runs refresh.py with no gh to reach and returns the run and
    the page's state, None where no page was written."""
    snapp, out = os.path.join(tmp, "r-snapshot.json"), os.path.join(tmp, "r-index.html")

    def go(snap, *flags, env=None):
        with open(snapp, "w") as f:
            json.dump(snap, f)
        if os.path.exists(out) and out not in flags:
            os.remove(out)
        args = [sys.executable, "-I", os.path.join(WQ, "refresh.py"), "--snapshot", snapp, *(flags or ("--first",))]
        r = run(tmp, args + ([] if "--needs" in flags else ["--out", out]), env=env or {"PATH": "/nonexistent"})
        assert json.load(open(snapp)) == snap, "the snapshot is never rewritten"
        assert "Traceback" not in r.stderr, r.stderr
        return r, page_state(out) if r.returncode == 0 and "--needs" not in flags else None
    return go, out


def snapshot_builds(tmp):
    go, out = refresher(tmp)
    snap = example()
    r, st = go(snap)
    assert r.returncode == 0, r.stderr
    assert {m["pr"]: m["ready"] for m in st["merge"]} == {"101": True, "103": False}, st["merge"]
    assert st["merge"][1]["blockers"] == ["UI Tests: snapshots to accept", "Waiting on the owner's copy review"]
    assert {p["pr"]: p["waitsOn"] for p in st["prs"]} == {"102": "team", "12": "owner"}, st["prs"]
    assert st["updated"] == snap["readAt"] and st["refresh"]["ready"] is True, st["updated"]
    assert any(d.get("multiSelect") for d in st["decisions"]) and "reads" not in st, st.keys()
    assert [x["id"] for x in st["sessions"]] == ["session_EXAMPLE123"], st["sessions"]
    assert {d["kind"] for d in st["drafts"]} == {"pr-thread", "pr-body", "notion", "linear", "slack", "post"}
    assert "decisions open: 2" in r.stdout and "merge: +['acme/api#101', 'acme/api#103'] -[]" in r.stdout, r.stdout
    print("ok  refresh.py builds snapshot.example.json into a first page with one command and no gh;"
          " its time is readAt's")
    r, again = go(snap, "--live", out)
    assert r.returncode == 0 and "merge:" not in r.stdout and "decisions:" not in r.stdout, (r.stdout, r.stderr)
    strip = lambda s: json.dumps({k: v for k, v in s.items() if k not in ("merge", "prs")}, sort_keys=True)
    assert strip(again) == strip(st)
    print("ok  and over the live page, --out naming the same file; nothing reported changed")

    # one refusal names every fault, of whatever kind, and nothing is built
    bad = example()
    bad["readAt"] = now(31)
    del bad["decisions"][0]["options"][1]["ruling"]
    del bad["reads"]["acme/api"]["prs"]["101"]["check_runs"][0]["conclusion"]
    r, st = go(bad)
    assert r.returncode != 0 and st is None and not os.path.exists(out), r
    assert "3 problems" in r.stderr and "within 30 minutes" in r.stderr, r.stderr
    assert "api-2011-retention/b" in r.stderr, r.stderr
    assert "reads acme/api#101 lacks: check_runs: conclusion (entry 1)" in r.stderr, r.stderr
    print("ok  refresh.py: a snapshot with three faults reports all three, and builds nothing")

    def edit(change):
        s = example()
        change(s)
        return s
    for label, change, said in (
            ("a key left out", lambda s: s.pop("drafts"), "drafts is missing"),
            ("a key it does not know", lambda s: s.update(merge=[]), "merge is not a key"),
            ("the earlier replies", lambda s: s.update(replies=[]), "replies is not a key"),
            ("a page key left out", lambda s: s["page"].pop("nextCheckin"), "page.nextCheckin is missing"),
            ("a time from the future", lambda s: s.update(readAt=now(-20)), "within 30 minutes"),
            ("no time", lambda s: s.update(readAt="today"), "read time in UTC"),
            ("a misspelt PR key", lambda s: s["prs"][2].update(awaiting_publish=True), "awaiting_publish is not one"),
            ("the merge setting on one PR", lambda s: s["prs"][0].update(owner_merges=True), "once per repository"),
            ("a PR twice", lambda s: s["prs"].append(dict(s["prs"][0])), "listed twice"),
            ("a session twice", lambda s: s["sessions"].append(dict(s["sessions"][0])), "session_EXAMPLE123 is listed twice"),
            ("a misspelt card key", lambda s: s["decisions"][1].update(multiselect=True), "multiselect is not one"),
            ("a misspelt option key", lambda s: s["decisions"][0]["options"][0].update(rulings="x"), "rulings is not one"),
            ("a misspelt draft key", lambda s: s["drafts"][3].update(notes="x"), "notes is not one"),
            ("a misspelt item key", lambda s: s["items"][0].update(urgency="today"), "urgency is not one"),
            ("a decision with no question", lambda s: s["decisions"][0].pop("question"), "has no question"),
            ("a ruling left false", lambda s: s["decisions"][0]["options"][0].update(ruling=False), "api-2011-retention/a"),
            ("a team that is no text", lambda s: s["prs"][1].update(team=7), "team is a team's slug"),
            ("a line that is no text", lambda s: s["doneRecent"].append({"t": 1}), "not a line of text"),
            ("a blocker that is no text", lambda s: s["mergeNotes"][1].update(blockers=[7]), "list of lines"),
            ("issues that are no list", lambda s: s["prs"][0].update(issues={"label": "x", "href": "y"}), "issues is a list"),
            ("a draft's repo that is no text", lambda s: s["drafts"][0].update(repo=["acme/api"]), "repo is text"),
            ("a review label that is no text", lambda s: s["prs"][0]["review"].update(label=7), "review is an object"),
            ("a login that is no text", lambda s: s["reads"]["acme/api"]["prs"]["101"]["reviews"][0]["user"].update(
                login=7), "user.login as text"),
            ("a viewer that is no login", lambda s: s["reads"]["acme/api"].update(viewer=7), "viewer is missing or no login"),
            ("an option id that is no text", lambda s: s["decisions"][1]["options"][0].update(id=["xml"]), "id"),
            ("a null head", lambda s: s["reads"]["acme/api"]["prs"]["101"]["pull"]["head"].update(sha=None), "head.sha as text"),
            ("teams that are no map", lambda s: s["reads"]["acme/api"].update(teams=[]), "teams, by slug"),
            ("a team asked with no slug", lambda s: s["reads"]["acme/api"]["prs"]["101"]["pull"].update(
                requested_teams=["x"]), "requested_teams as a list"),
            ("a bad pattern", lambda s: s["pendingBlockers"].append("(=x"), "is no pattern"),
            ("an unread session", lambda s: s["sessions"][0].pop("unmet"), "no list on session_EXAMPLE123"),
            ("a draft with no text", lambda s: s["drafts"][0].pop("text"), "1234567890 (no text)"),
            ("a clear item with no prompt", lambda s: s["page"]["refresh"].update(prompt=""), "no prompt"),
            ("options that are no list", lambda s: s["decisions"][0].update(options="a"), "options is not a list"),
            ("a repository with no document", lambda s: s["reads"].pop("acme/tools"),
             "reads has no document for acme/tools"),
            ("a listed PR with no reads", lambda s: s["reads"]["acme/api"]["prs"].pop("102"),
             "reads acme/api#102 lacks: no reads"),
            ("no viewer", lambda s: s["reads"]["acme/api"].pop("viewer"), "viewer is missing")):
        r, st = go(edit(change))
        assert r.returncode != 0 and said in r.stderr and "1 problem in" in r.stderr, (label, r.stderr)
    print("ok  refresh.py refuses a key left out, unknown or malformed, each by name")
    r, _ = go(edit(lambda s: (s["decisions"][0].update(options="a"), s["items"][0].update(links=7),
                              s["drafts"][0].pop("text"), s["decisions"][1].pop("status"))))
    assert "4 problems" in r.stderr and "no text" in r.stderr and "status None" in r.stderr, r.stderr
    print("ok  refresh.py: a card it cannot walk hides no other card's fault")
    for change in (lambda d: d.update(pr="#101"), lambda d: d.update(repo="api")):
        r, st = go(edit(lambda s: (change(s["drafts"][0]), s["closed"].append(77))))
        assert r.returncode == 0 and "name no PR" in st["drafts"][0]["prUnread"], (r.stderr, st)
        assert "decisions open: 2" in r.stdout and "dropped, ticked" not in r.stdout, r.stdout
    print("ok  refresh.py: a draft whose repo or pr names no PR stays, its card saying so; a numeric closed id is read")
    r, _ = go(example())
    assert "acme/api#101 at 00000000: Ready\n" in r.stdout and "acme/api#102: next, Team approves" in r.stdout, r.stdout
    assert "acme/api#103 at 00000000: UI Tests: snapshots to accept; Waiting on" in r.stdout, r.stdout
    print("ok  refresh.py prints each listed PR's state, for the outputs that outlive its working files")
    r, st = go(edit(lambda s: s.update(prs=[], mergeNotes=[], drafts=[], reads={}, readAt=now(31))))
    assert r.returncode != 0 and "within 30 minutes" in r.stderr, r.stderr
    r, st = go(edit(lambda s: s.update(prs=[], mergeNotes=[], drafts=[], reads={}, readAt=now(29))))
    assert r.returncode == 0 and "read: 0 PRs" in r.stdout, r.stderr
    print("ok  refresh.py: a page listing no PR is refused on an old read too")
    r, _ = go(example(), "--live", os.path.join(tmp, "fixture.json"))
    assert r.returncode != 0 and "no state block" in r.stderr, r.stderr

    # every value of the example replaced in turn by a wrong one: the check names it or passes it
    def leaves(v, at=()):
        yield at
        for k, x in (v.items() if isinstance(v, dict) else enumerate(v) if isinstance(v, list) else ()):
            yield from leaves(x, at + (k,))
    import importlib.util
    spec = importlib.util.spec_from_file_location("wq_snapshot_t", os.path.join(WQ, "snapshot.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    tried = 0
    for at in list(leaves(example()))[1:]:
        for wrong in (None, 7, "x", [], {}, [7], True):
            s = example()
            here = s
            for k in at[:-1]:
                here = here[k]
            here[at[-1]] = wrong
            mod.problems(s)
            mod.needs(s)
            tried += 1
    print(f"ok  the check itself never fails on a malformed value ({tried} tried)")

    # --needs: what is missing, per PR, with the fields wanted
    s = example()
    del s["reads"]["acme/tools"]
    del s["reads"]["acme/api"]["prs"]["102"]["reviews"]
    del s["reads"]["acme/api"]["prs"]["103"]["pull"]["merged"]
    s["mergeNotes"].append({"repo": "acme/web", "pr": 5, "after": 4})
    s["readAt"] = now(90)
    r, _ = go(s, "--needs")
    lines = r.stdout.split("\n")
    assert r.returncode == 0 and "within 30 minutes" in r.stderr, r
    said = {}
    for l in lines:
        if not l.startswith("    "):
            head = l.strip()
        else:
            said.setdefault(head, []).append(l.strip())
    assert [x.split(" (")[0] for x in said['prs["102"]']][:1] == ["reviews"] and "user.login" in said['prs["102"]'][0], said
    assert said['prs["103"]'][0] == "pull: merged", said
    assert [x.split(" (")[0] for x in said['prs["12"]']][:5] == ["pull", "reviews", "review_threads", "check_runs", "status"], said
    assert any(k.startswith('prs["4"]') and "builds without it" in k for k in said), said
    assert not [x for x in said['prs["101"]: complete'] if not x.startswith("where the route has it")], said
    print("ok  refresh.py --needs prints, per PR, the reads and fields still missing, and builds nothing")

    # the owner's setting, once per repository, reaches noted and unnoted PRs, held drafts included
    def unreviewed(s):
        doc = s["reads"]["acme/api"]["prs"]
        for n in ("101", "102", "103"):
            doc[n]["reviews"] = []
        doc["102"]["pull"]["draft"] = True
        doc["102"]["timeline"] = [{"event": "ready_for_review"}, {"event": "convert_to_draft"}]
    r, st = go(edit(unreviewed))
    held = {p["pr"]: p for p in st["prs"]}
    assert "102" in held and len(held["102"]["steps"]) == 4 and st["merge"] == [], st["prs"]
    r, st = go(edit(lambda s: (unreviewed(s), s.update(owner_merges=["acme/api"]))))
    held = {p["pr"]: p for p in st["prs"]}
    assert [x["label"] for x in held["102"]["steps"]][0] == "Held in draft" and len(held["102"]["steps"]) == 2, held
    assert held["102"]["waitsOn"] == "held" and {m["pr"]: m["ready"] for m in st["merge"]} == {"101": True, "103": False}, st
    print("ok  refresh.py: owner_merges, said once for a repository, drops the review steps of each of its"
          " PRs, a held draft's among them")

    r, st = go(edit(lambda s: s["reads"]["acme/api"]["teams"]["payments"].update(
        members=[{"login": "reviewer"}, {"login": "another"}])))
    assert r.returncode == 0 and st["prs"][0]["steps"][2]["label"] == "Team approves", (r.stderr, st)
    print("ok  refresh.py: a team's members pasted whole read as their logins")

    r, was = go(edit(lambda s: None))
    r, st = go(edit(lambda s: s["reads"]["acme/api"].update(viewer={"login": s["reads"]["acme/api"]["viewer"]})))
    untimed = lambda st: [{k: v for k, v in m.items() if k != "prdataReadAt"} for m in st["merge"]]
    assert r.returncode == 0 and untimed(st) == untimed(was), (r.stderr, st["merge"])
    print("ok  refresh.py: a viewer pasted whole reads as its login")
    s = edit(lambda s: s["reads"]["acme/api"]["teams"]["payments"].update(members="reviewer"))
    assert any("members as a list" in l for l in mod.needs(s)), mod.needs(s)
    print("ok  snapshot.py: --needs names a team's members no list holds")

    shown = lambda r: sorted(l for l in r.stdout.splitlines() if l.startswith("acme/"))
    lower, _ = go(edit(lambda s: s.update(owner_merges=["acme/api"])))
    upper, _ = go(edit(lambda s: s.update(owner_merges=["Acme/API"])))
    assert upper.returncode == 0 and shown(lower) == shown(upper) != shown(r), (upper.stderr, shown(upper))
    print("ok  refresh.py: owner_merges names a repository in any letter case")

    # copied reads: an ending GitHub never writes is refused, one that is no pass is red
    api = lambda s: s["reads"]["acme/api"]["prs"]["101"]
    for change, said in ((lambda p: p["check_runs"][0].update(conclusion="FAILURE"), "conclusion as GitHub writes it"),
                         (lambda p: p["pull"].update(mergeable_state="CONFLICTING"), "mergeable_state as GitHub")):
        r, st = go(edit(lambda s: change(api(s))))
        assert r.returncode != 0 and said in r.stderr, r.stderr
    def ready(change):
        r, st = go(edit(lambda s: change(api(s))))
        assert r.returncode == 0, r.stderr
        return {m["pr"]: m["ready"] for m in st["merge"]}.get("101")
    assert ready(lambda p: p["check_runs"][0].update(conclusion="startup_failure")) is False
    assert ready(lambda p: p.update(status={"state": "pending", "total_count": 0})) is True
    gone = lambda *states: lambda p: p.update(
        reviews=p["reviews"] * keep + [{"id": 8 + i, "state": s, "user": None} for i, s in enumerate(states)])
    keep = 0
    assert ready(gone("APPROVED")) is None  # nobody's approval: withheld
    keep = 1
    assert ready(gone("CHANGES_REQUESTED", "APPROVED")) is None and ready(gone("APPROVED")) is True
    ghost = lambda p: p["reviews"].extend(
        {"id": 8 + i, "state": s, "user": {"login": "ghost"}} for i, s in enumerate(("CHANGES_REQUESTED", "APPROVED")))
    assert ready(ghost) is None, "a login of ghost is one deleted account"
    print("ok  refresh.py: a check that ended badly is never green, and a deleted account's review never makes a PR Ready")
    # a read GitHub paged and only one page of which was copied is refused, whichever read it is
    for key, read in (("check_runs", "check_runs"), ("status", "statuses"), ("reviews", "reviews"),
                      ("review_threads", "review_threads")):
        for more in ({"total_count": 9}, {"totalCount": 9}, {"pageInfo": {"hasNextPage": True}}):
            s = edit(lambda s: api(s).update({key: dict({read: api(s)[key]}, **more)}))
            r, _ = go(s)
            assert r.returncode != 0 and f"{key}: every page" in r.stderr, (key, more, r.stderr)
            assert any(f"{key}: every page" in l for l in mod.needs(s)), (key, more, mod.needs(s))
        full = lambda p: p.update({key: {read: p[key], "total_count": len(p[key]), "pageInfo": {"hasNextPage": False}}})
        assert ready(full) is True, key
    cut = {"is_resolved": False, "is_outdated": False, "comments": [{"author": "owner", "body": "Done."}]}
    r, _ = go(edit(lambda s: api(s).update(review_threads=[dict(cut, total_count=2)])))
    assert r.returncode != 0 and "its comments: every page" in r.stderr, r.stderr
    assert ready(lambda p: p.update(review_threads=[dict(cut, total_count=1)])) is True
    print("ok  refresh.py: a read whose own count or next page says more was left out is refused, by name")
    # a draft's timeline reads the same bare or under its key, and an absent one stays unread
    tool = lambda s: s["reads"]["acme/tools"]["prs"]["12"]
    def drafted(change):
        r, st = go(edit(lambda s: change(tool(s))))
        assert r.returncode == 0, r.stderr
        return next(p["steps"] for p in st["prs"] if p["pr"] == "12")
    events = [{"event": "ready_for_review"}, {"event": "convert_to_draft"}]
    bare = drafted(lambda p: p.update(timeline=events))
    assert drafted(lambda p: p.update(timeline={"timeline": events})) == bare, bare
    assert drafted(lambda p: p.pop("timeline")) != bare
    print("ok  refresh.py: a draft's timeline reads the same bare or under its key")
    # the page is never written over the snapshot, by its own name or another
    held = os.path.join(tmp, "kept.json")
    for name, link in (("kept.json", None), ("soft.json", os.symlink), ("hard.json", os.link)):
        with open(held, "w") as f:
            json.dump(example(), f)
        was, to = open(held).read(), os.path.join(tmp, name)
        if link:
            link(held, to)
        r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "refresh.py"), "--snapshot", held, "--first",
                      "--out", to], env={"PATH": "/nonexistent"})
        assert r.returncode != 0 and "is the snapshot itself" in r.stderr, (name, r.stderr)
        assert open(held).read() == was, name
    print("ok  refresh.py: --out naming the snapshot, through a link too, is refused and leaves it whole")
    # a mark written as text would read as true: "false" on an unposted draft would drop it
    held = {"id": "d-tick", "kind": "pr-thread", "label": "Reply", "gist": "g", "text": "t", "repo": "acme/api",
            "pr": "101", "url": "https://github.com/acme/api/pull/101#discussion_r1"}
    def ticked(done):
        def change(s):
            s["drafts"] = [dict(held, done=done)]
            api(s)["pull"].update(state="closed")
        return go(edit(change))
    r, _ = ticked("false")
    assert r.returncode != 0 and "drafts: d-tick: done is true, false or null" in r.stderr, r.stderr
    for done, kept in ((False, ["d-tick"]), (None, ["d-tick"]), (True, [])):
        r, st = ticked(done)
        assert r.returncode == 0 and [d["id"] for d in st["drafts"]] == kept, (done, r.stderr)
    for change, said in (
            (lambda s: s["items"].append({"id": "i9", "what": "w", "done": "false"}), "items: i9: done is"),
            (lambda s: s["sessions"][0].update(done=0), ": done is"),
            (lambda s: s["sessions"][0].update(archived="false"), ": archived is"),
            (lambda s: s["sessions"][0].update(peer="no"), ": peer is"),
            (lambda s: s["sessions"][0].update({"self": "no"}), ": self is"),
            (lambda s: s["decisions"][0]["options"][0].update(recommended="false"), ": recommended is")):
        r, _ = go(edit(change))
        assert r.returncode != 0 and said + " true, false or null" in r.stderr, (said, r.stderr)
    print("ok  refresh.py: a mark is true, false or null, never text, and only a true tick drops a draft")
    for bad in ([], "x", None):
        r, _ = go(bad, "--needs")
        assert r.returncode != 0 and "the snapshot is one JSON object" in r.stderr, (bad, r.stderr)
    print("ok  refresh.py: --needs refuses a snapshot that is no object by saying so")
    # CI read at a commit the PR has moved on from says nothing of its head
    for change, said in (
            (lambda p: p["check_runs"][0].update(head_sha="a" * 40), "check_runs: read at another commit"),
            (lambda p: p.update(status={"sha": "a" * 40, "state": "success", "statuses": []}),
             "status: read at another commit")):
        s = edit(lambda s: change(api(s)))
        r, _ = go(s)
        assert r.returncode != 0 and said in r.stderr, (said, r.stderr)
        assert any(said in l for l in mod.needs(s)), (said, mod.needs(s))
    def same(p):
        head = p["pull"]["head"]["sha"]
        p["check_runs"][0].update(head_sha=head)
        p.update(status={"sha": head, "state": "success", "statuses": []})
    assert ready(same) is True
    print("ok  refresh.py: checks and statuses that name another commit than the PR's head are refused")
    # the page finds a card again by its id as text, so a number would lose the owner's mark
    for key in ("decisions", "drafts", "items"):
        for bad in (7, ["a"], True):
            r, _ = go(edit(lambda s: s.update({key: [dict(s[key][0], id=bad)]})))
            assert r.returncode != 0 and f"{key}[0]: its id is text" in r.stderr, (key, bad, r.stderr)
    print("ok  refresh.py: a card's id is text, as the page looks it up")
    # reads filed under another PR's number would close or clear the wrong one
    def swapped(s):
        prs = s["reads"]["acme/api"]["prs"]
        prs["101"] = json.loads(json.dumps(prs["102"]))
        prs["101"]["pull"].update(state="closed", merged=True)
    row = {"html_url": "https://github.com/acme/api/pull/102#discussion_r1"}
    for change, said in (
            (swapped, "pull: another PR's"),
            (lambda s: api(s)["pull"].update(number=102), "pull: another PR's"),
            (lambda s: api(s)["pull"].update(html_url="https://github.com/acme/web/pull/101"), "pull: another PR's"),
            (lambda s: api(s)["reviews"][0].update(row), "reviews: another PR's"),
            (lambda s: api(s)["reviews"][0].update(
                pull_request_url="https://api.github.com/repos/acme/api/pulls/102"), "reviews: another PR's"),
            (lambda s: api(s).update(review_threads=[{"is_resolved": True, "comments": [dict(row, author="x")]}]),
             "review_threads: another PR's"),
            (lambda s: api(s).update(ccr_review_threads=[], comments=[dict(row, id=1)]), "comments: another PR's")):
        s = edit(change)
        r, _ = go(s)
        assert r.returncode != 0 and said in r.stderr, (said, r.stderr)
        assert any(said in l for l in mod.needs(s)), (said, mod.needs(s))
    assert ready(lambda p: (p["pull"].update(number=101, html_url="https://github.com/Acme/API/pull/101"),
                            p["reviews"][0].update(html_url="https://github.com/acme/api/pull/101#pullrequestreview-1"))) is True
    print("ok  refresh.py: reads that name another PR than the one they are filed under are refused")
    # the page names the option picked by the first that carries its id
    def options(ids):
        def change(s):
            d = {k: v for k, v in s["decisions"][0].items() if k not in ("answer", "multiSelect", "site")}
            opts = [dict({"label": f"L{i}", "ruling": "r"}, **({} if x is None else {"id": x})) for i, x in enumerate(ids)]
            s["decisions"] = [dict(d, status="open", options=opts)]
        return change
    for ids in (["a", "a"], ["a", None], ["a", " "], ["1", 1]):
        r, _ = go(edit(options(ids)))
        assert r.returncode != 0 and "need each its own id" in r.stderr, (ids, r.stderr)
    r, _ = go(edit(options(["a", "b"])))
    assert r.returncode == 0, r.stderr
    r, _ = go(edit(lambda s: (options(["a", "a"])(s), s["decisions"][0].update(status="done", outcome="Recorded."))))
    assert r.returncode == 0, "a card no longer open keeps building: " + r.stderr
    print("ok  refresh.py: an open card's options each have their own id")
    # what the page shows as text is text: an open card's numeric label stopped the whole page
    for path in (("decisions", 0, "options", 0, "label"), ("decisions", 0, "options", 0, "ruling"),
                 ("decisions", 0, "question"), ("decisions", 0, "links", 0, "label"), ("drafts", 0, "gist"),
                 ("items", 0, "what"), ("sessions", 0, "title"), ("mergeNotes", 0, "note"), ("page", "title"),
                 ("page", "nextCheckin"), ("page", "refresh", "reason"), ("prs", 0, "issues", 0, "label")):
        for bad in (7, {}, ["x"]):
            def change(s):
                for k in path[:-1]:
                    s = s[k]
                s[path[-1]] = bad
            r, _ = go(edit(change))
            assert r.returncode != 0 and f"{path[-1]} is text" in r.stderr, (path, bad, r.stderr)
    for blank in ("", None):
        r, _ = go(edit(lambda s: s["decisions"][0]["options"][0].update(label=blank)))
        assert r.returncode != 0 and "options each carry a label" in r.stderr, (blank, r.stderr)
    print("ok  refresh.py: every field the page shows as text is text, and an open card's options have labels")
    # an open card with nothing to pick could never be answered on the page
    for options_ in ([], None):
        r, _ = go(edit(lambda s: s["decisions"][0].update(options=options_)))
        assert r.returncode != 0 and "has no option to pick" in r.stderr, (options_, r.stderr)
    r, _ = go(edit(lambda s: s["decisions"][0].pop("options")))
    assert r.returncode != 0 and "has no option to pick" in r.stderr, r.stderr
    r, _ = go(edit(lambda s: (s["decisions"][0].update(status="done", outcome="Recorded."),
                              s["decisions"][0].pop("options"))))
    assert r.returncode == 0, "a card no longer open keeps building: " + r.stderr
    print("ok  refresh.py: an open card on an interactive page has an option to pick")
    def rest(cid, listed):
        def change(p):
            p.pop("review_threads")
            p["ccr_review_threads"] = [{"resolved": False, "outdated": False, "comment_ids": [cid]}]
            p["comments"] = [dict({"user": {"login": "owner"}, "body": "Done."}, **listed)]
        return change
    assert ready(rest(5, {"id": "5"})) is True and ready(rest("5", {"id": 5})) is True
    r, _ = go(edit(lambda s: rest(5, {})(api(s))))
    assert r.returncode != 0 and "comments: id" in r.stderr and "Traceback" not in r.stderr, r.stderr
    print("ok  refresh.py: a thread's comment is found whether its id was copied as a number or as text")

    in_use(tmp, go, out)


def in_use(tmp, go, out):
    """A rebuild over a page already in use, as one built before the snapshot holds it."""
    snap = example()
    live = {"title": "Work queue", "interactive": True, "updated": "2026-01-01T09:00:00Z",
            "merge": [{"repo": "acme/api", "pr": "101", "ready": False}], "prs": [], "mergeWithheld": [],
            "decisions": [
                dict(snap["decisions"][0], status="answered", answer={"choice": "b", "note": "n", "messaged": False}),
                dict(snap["decisions"][1], status="answered", answer={"choices": ["xml", "tsv"], "messaged": True}),
                {"id": "gone", "status": "yours", "outcome": "Post it.", "options": [], "answer": {"choice": "a"}},
                {"id": "api-1990-old-decision", "status": "done", "outcome": "x", "options": []}],
            "drafts": [dict(snap["drafts"][0], id=1234567890, done=True, doneAt="2026-01-01T08:00:00Z"),
                       dict(snap["drafts"][2], done=True), dict(snap["drafts"][5], id="only-here")],
            "items": [dict(snap["items"][0], done=True)],
            "sessions": [{"id": "session_EXAMPLE123", "title": "t", "done": True}], "closed": []}
    path = live_page(os.path.join(tmp, "in-use.html"), live)
    r, st = go(snap, "--live", path)
    assert r.returncode == 0, r.stderr
    dec, dr = {d["id"]: d for d in st["decisions"]}, {str(d["id"]): d for d in st["drafts"]}
    assert dec["api-2011-retention"]["answer"] == live["decisions"][0]["answer"], dec
    assert dec["api-2012-formats"]["answer"] == live["decisions"][1]["answer"], dec
    assert {dec[i]["status"] for i in ("api-2011-retention", "api-2012-formats")} == {"answered"}, dec
    assert dec["gone"]["outcome"] == "Post it." and "api-1990-old-decision" not in dec, dec
    assert dr["1234567890"]["done"] is True and dr["notion-retention-1"]["done"] is True, dr
    assert "only-here" in dr and st["items"][0]["done"] is True and st["sessions"][0]["done"] is True, st
    assert "decision gone" in r.stderr and "draft only-here" in r.stderr, r.stderr
    print("ok  refresh.py over a page in use: saved answers of both kinds, ticks and the page's own drafts"
          " and decisions all survive")
    s = example()
    s["drafts"][0]["done"] = s["sessions"][0]["done"] = None
    r, st = go(s, "--live", path)
    assert r.returncode == 0 and st["drafts"][0]["done"] is True and st["sessions"][0]["done"] is True, (r.stderr, st)
    print("ok  carry.py: a null done in the snapshot never clears the owner's tick")
    snap["reads"]["acme/api"]["prs"]["101"]["pull"].update(merged=True, state="closed")
    # a reply only the page holds, its PR merged: ticked or not, its text is never dropped
    held = dict(live, drafts=[dict(snap["drafts"][0], id="page-only", done=True, prUnread="yesterday's")],
                decisions=[dict(live["decisions"][0], answer={"choice": "b", "note": "new"})])
    s = example()
    s["reads"] = snap["reads"]
    s["decisions"][0].update(status="open", answer={"choice": "a"})
    r, st = go(s, "--live", live_page(path, held))
    kept = {d["id"]: d for d in st["drafts"]}
    assert r.returncode == 0 and kept["page-only"]["done"] is True and "prUnread" not in kept["page-only"], (r.stderr, kept)
    assert "page-only" not in st["closed"] and "acme/api#103 at 00000000" in r.stdout and "after #101" not in r.stdout, r.stdout
    print("ok  refresh.py: a ticked reply only the live page holds outlives its PR; a merged PR holds no row behind it")
    assert st["decisions"][0]["answer"] == {"choice": "a"} and st["decisions"][0]["status"] == "open", st["decisions"][0]
    assert 'api-2011-retention ({"choice": "b", "note": "new"})' in r.stderr, r.stderr
    print("ok  carry.py: a pick the ledger's answer stands over is named, never dropped in silence")
    # one ticked on the page alone, its PR merged, stays until the snapshot holds the tick
    held = dict(live, drafts=[dict(snap["drafts"][0], done=True)])
    s = example()
    s["reads"] = snap["reads"]
    r, st = go(s, "--live", live_page(path, held))
    gone = str(snap["drafts"][0]["id"])
    assert r.returncode == 0 and {str(d["id"]): d for d in st["drafts"]}[gone]["done"] is True, (r.stderr, st["closed"])
    s["drafts"][0]["done"] = True
    r, st = go(s, "--live", live_page(path, held))
    assert r.returncode == 0 and gone in st["closed"] and gone not in {str(d["id"]) for d in st["drafts"]}, r.stderr
    assert f"their PR merged or closed: {gone}" in r.stdout, r.stdout
    print("ok  refresh.py: a tick the snapshot holds drops a draft whose PR merged; one only the live page holds does not")
    old = {"decisions": [], "replies": [{"id": "r1", "repo": REPO, "pr": N, "who": "rev", "gist": "g", "text": "t",
                                         "url": f"https://github.com/{REPO}/pull/{N}#discussion_r1"}]}
    r, st = go(example(), "--live", live_page(path, old))
    assert r.returncode == 0 and "r1" in {d["id"] for d in st["drafts"]}, r.stderr
    print("ok  refresh.py: a live page carrying only replies brings them back as drafts")
    # a tick the conductor read keeps its row, with what became of it
    for rec, want in (({"done": False, "why": "Archive refused."}, "Archive refused."),
                      ({"done": False, "why": "It is running again.", "state": "RUNNING"}, "It is running again."),
                      ({"outcome": "Archiving."}, "Finished: nothing of it is left open.")):
        s = example()
        s["sessions"][0].update(rec, unmet=["a report is unsent"])
        r, st = go(s, "--live", live_page(path, live))
        row = {x["id"]: x for x in st["sessions"]}["session_EXAMPLE123"]
        assert r.returncode == 0 and row["why"] == want and all(row[k] == v for k, v in rec.items() if k != "state"), (row, r.stderr)
    print("ok  sessions.py keeps a ticked row whose archive waits or failed, saying so")


def refresh_reads(tmp, fx):
    """refresh.py over the REST document, and the reads that never stop it."""
    go, out = refresher(tmp)

    def snap(**kw):
        base = example(mergeNotes=[{"repo": REPO, "pr": N}], owner_merges=[], teams=[], pendingBlockers=[],
                       prs=[{"repo": REPO, "pr": N, "team": "acme-platform"}],
                       sessions=[], reads={REPO: rest_doc(fx)})
        return dict(base, **kw)
    r, built = go(snap())
    assert r.returncode == 0, r.stderr
    assert [m["pr"] for m in built["merge"]] == [N] and built["merge"][0]["ready"] is False, built["merge"]
    assert "read: 1 PRs in 1 repositories" in r.stdout and "withheld" not in r.stdout, r.stdout
    print("ok  refresh.py: the REST document through mergeq, prsteps, prune and build;"
          " the owner's unsubmitted review keeps the row from Ready; drafts that name no PR are"
          " carried and never read from GitHub")
    unapproved = rest_doc(fx)
    unapproved["prs"][N]["reviews"] = [x for x in unapproved["prs"][N]["reviews"] if x["state"] != "APPROVED"]
    r, _ = go(snap(reads={REPO: unapproved}))
    assert r.returncode == 0 and f"withheld from the merge rows: {REPO}#{N} (No approval yet)" in r.stdout, r
    print("ok  refresh.py passes through each PR the merge rows withhold, with its reason")
    nogh = snap()
    del nogh["reads"]
    r, _ = go(nogh)
    assert r.returncode != 0 and "refresh stopped at prdata.py" in r.stderr, r
    print("ok  refresh.py: with no reads in the snapshot and no gh, the build stops")
    fxp = os.path.join(tmp, "fixture.json")
    with open(fxp, "w") as f:
        json.dump(fx, f)
    r, by_gh = go(nogh, env=dict(os.environ, FAKE_GH_FIXTURE=fxp, PATH=tmp + os.pathsep + os.environ["PATH"]))
    bare = lambda st: [{k: v for k, v in m.items() if k != "prdataReadAt"} for m in st["merge"]]
    assert r.returncode == 0 and bare(by_gh) == bare(built), (r.stderr, by_gh)
    print("ok  refresh.py: with no reads in the snapshot, gh's give the same row")
    r, built = go(snap(mergeNotes=[{"repo": REPO, "pr": N, "after": "55"}]))
    assert r.returncode == 0 and f"come after: {REPO}#55 (" in r.stderr, r
    assert "After #55, which was not read" in built["merge"][0]["blockers"], built["merge"]
    print("ok  refresh.py reads the PR a note's order names; unread, it blocks that row, never the page")
    others = [
        {"id": "w7", "kind": "pr-thread", "label": "#7", "repo": "acme/web", "pr": "7", "gist": "g",
         "text": "t", "url": "https://github.com/acme/web/pull/7#discussion_r7"},
        {"id": "u9", "kind": "pr-body", "label": "#999 body", "repo": REPO, "pr": "999", "gist": "g",
         "old": "o", "text": "t", "url": f"https://github.com/{REPO}/pull/999", "done": True},
        {"id": "u10", "kind": "pr-body", "label": "#101 body", "repo": REPO, "pr": N, "gist": "g", "prUnread": "stale",
         "old": "o", "text": "t", "url": f"https://github.com/{REPO}/pull/{N}", "done": True}]
    r, built = go(snap(drafts=others))
    assert r.returncode == 0, (r.stdout, r.stderr)
    got = {d["id"]: d for d in built["drafts"]}
    assert "no document for acme/web" in got["w7"]["prUnread"], got
    assert "no reads" in got["u9"]["prUnread"] and got["u9"]["done"] is True, got
    assert "prUnread" not in got["u10"] and [m["pr"] for m in built["merge"]] == [N], got
    assert "drafts kept with their PR unread: " in r.stderr and "acme/web#7" in r.stderr, r.stderr
    page = open(out).read()
    assert '"prUnread"' in page and "read the PR: " in page, "the template shows the warning"
    print("ok  refresh.py: a draft whose PR cannot be read is kept with a warning, ticked or not, and the rest"
          " of the page builds; one whose PR was read carries none")


def merge_rows(tmp, clean):
    """mergeq.py's rows and withheld PRs, and what prsteps.py says of each."""
    def flow(prs, notes, entries=None):
        paths = {}
        for name, v in (("prdata", [dict(clean, pr=n, mergeable=kw.pop("mergeable", "clean"), **kw)
                                    for n, kw in prs.items()]),
                        ("notes", [dict(repo=REPO, pr=n, **kw) for n, kw in notes.items()]),
                        ("prs", [dict(repo=REPO, pr=n, **(entries or {}).get(n, {})) for n in prs]),
                        ("state", {})):
            paths[name] = os.path.join(tmp, f"m-{name}.json")
            with open(paths[name], "w") as f:
                json.dump(v, f)
        said = ""
        for step, extra in (("mergeq.py", ["--notes", paths["notes"]]), ("prsteps.py", ["--prs", paths["prs"]])):
            r = run(tmp, [sys.executable, "-I", os.path.join(WQ, step), "--state", paths["state"],
                          "--prdata", paths["prdata"], *extra])
            assert r.returncode == 0, r.stderr
            said += r.stdout
        st = json.load(open(paths["state"]))
        return {m["pr"]: m for m in st["merge"]}, {p["pr"]: p for p in st["prs"]}, said

    mine = {"owner_merges": True}
    rows, items, said = flow(
        {"1": {"approvals": []}, "2": {"approvals": [], "fail": ["e2e"]},
         "3": {"approvals": [], "changes": ["dana"]}, "4": {"approvals": []}, "5": {"approvals": []},
         "6": {}, "7": {"approvals": []}, "8": {"approvals": [], "unresolved": 1},
         "9": {"approvals": [], "owner_pending_review": 9, "owner_pending_drafts": 1}},
        {"1": mine, "2": mine, "3": mine, "4": {}, "5": {"owner_merges": "false"}, "6": {"after": "4"},
         "7": dict(mine, after="1"), "8": mine, "9": mine})
    ready = {n: m["ready"] for n, m in rows.items()}
    assert ready == {"1": True, "2": False, "6": False, "7": False, "8": False, "9": False}, ready
    assert rows["1"]["owner_merges"] and rows["1"]["approvals"] == [], rows["1"]
    print(f"ok  mergeq.py: owner_merges waives the approval alone; CI, threads, order and review still block: {ready}")
    for n, why in (("3", "Changes requested by dana"), ("4", "No approval yet"), ("5", "No approval yet")):
        assert f"{REPO}#{n} ({why})" in said, said
        assert items[n]["steps"][-1]["label"] == why, items[n]
    assert said.count("withheld") == 3, said
    print("ok  mergeq.py names each PR it withholds with its reason, a flag that is not true included,"
          " and prsteps.py gives the same reason")
    assert rows["6"]["blockers"] == ["After #4, not listed: No approval yet"], rows["6"]
    print("ok  mergeq.py: a PR after a withheld one is not Ready, and says what it waits for")
    assert [s["label"] for s in items["3"]["steps"]] == ["Mark ready", "Changes requested by dana"], items["3"]
    assert items["3"]["waitsOn"] == "changes" and len(items["4"]["steps"]) == 4, items
    print("ok  prsteps.py gives an owner_merges PR no review steps")

    rows, _, _ = flow({"1": {"approvals": []}, "2": {}, "3": {}, "4": {}, "5": {}, "6": {"merged": True, "state": "closed"}},
                      {"2": {"after": "1"}, "3": {"after": 4}, "4": {}, "5": {"after": "6"}})
    assert {n: m["ready"] for n, m in rows.items()} == {"2": False, "3": False, "4": True, "5": True}, rows
    assert rows["2"]["blockers"] == ["After #1, not listed: Not in the merge notes"] and rows["3"]["after"] == "4", rows
    rows, _, _ = flow({"2": {}}, {"2": {"after": "1"}})
    assert rows["2"]["blockers"] == ["After #1, which was not read"] and not rows["2"]["ready"], rows
    print("ok  mergeq.py: a PR after an open one outside the notes, or an unread one, is not Ready;"
          " after a merged one it is")

    awaiting = {"awaitingPublish": True}
    rows, items, said = flow(
        {"1": {"draft": True, "ever_ready": True}, "2": {"draft": True, "ever_ready": False},
         "3": {"draft": True, "ever_ready": False}, "4": {"mergeable": "dirty"},
         "5": {"mergeable": "unknown"}, "6": {"mergeable": None}, "7": {"mergeable": "dirty"},
         "8": {"draft": True, "ever_ready": None, "ever_ready_read": False}},
        {"1": {}, "2": {}, "3": mine, "4": {}, "5": {}, "6": mine, "8": {}}, {"3": awaiting, "8": awaiting})
    assert not any(m["ready"] for m in rows.values()), rows
    got = {n: m["blockers"] for n, m in rows.items()}
    assert got == {"1": ["Held in draft"], "2": ["Draft"], "3": ["Draft: yours to mark ready"],
                   "4": ["Conflicts with its base"], "5": ["Mergeability unread"],
                   "6": ["Mergeability unread"],
                   "8": ["Draft awaiting your publish: its ready history is unread"]}, got
    assert f"build once more before publishing: {REPO}#5, {REPO}#6" in said, said
    print(f"ok  a draft, a conflict and an unread mergeable state are never Ready: {got}")
    assert items["7"]["steps"][-1]["label"] == "Blocked: conflicts with its base", items["7"]
    print("ok  prsteps.py names a conflict on a PR outside the merge notes")

    unmet = {"5": "Branch protection not met",
             "6": "Behind its base, which its branch protection doesn't allow"}
    rows, items, _ = flow(
        {"1": {"mergeable": "blocked"}, "2": {"mergeable": "behind"}, "3": {"mergeable": "unstable"},
         "4": {"mergeable": "has_hooks"}, "5": {"mergeable": "blocked", "approvals": []},
         "6": {"mergeable": "behind", "approvals": []}, "7": {"mergeable": "blocked"},
         "8": {"mergeable": "behind"}, "9": {"mergeable": "blocked", "approvals": []}},
        {"1": {}, "2": {}, "3": {}, "4": {}, "5": mine, "6": mine, "9": {}})
    got = {n: (m["ready"], m["blockers"]) for n, m in rows.items()}
    assert got == {"1": (False, [unmet["5"]]), "2": (False, [unmet["6"]]), "3": (True, []), "4": (True, []),
                   "5": (False, [unmet["5"]]), "6": (False, [unmet["6"]])}, got
    last = {n: items[n]["steps"][-1]["label"] for n in ("7", "8", "9")}
    assert last == {"7": "Blocked: branch protection not met",
                    "8": "Blocked: behind its base, which its branch protection doesn't allow",
                    "9": "No approval yet"}, last
    print(f"ok  unmet branch protection is never Ready, owner_merges or not; a state that lets it merge is: {got}")

    # the repository's setting, on the entry of a PR the merge notes don't name yet
    _, items, _ = flow(
        {"1": {"approvals": [], "reviewed_by": []}, "2": {"approvals": [], "reviewed_by": []},
         "3": {"approvals": [], "changes": ["dana"]}, "4": {"approvals": [], "reviewed_by": [], "fail": ["e2e"]},
         "5": {"approvals": [], "reviewed_by": []},
         "6": {"approvals": [], "reviewed_by": [], "draft": True, "ever_ready": False}},
        {}, {"1": mine, "3": mine, "4": mine, "5": {"owner_merges": "false"}, "6": dict(mine, **awaiting)})
    got = {n: ([s["label"] for s in i["steps"]], i["waitsOn"]) for n, i in items.items()}
    asks = (["Mark ready", "Request review", "Team approves", "Not in the merge notes"], "owner")
    assert got == {"1": (["Mark ready", "Not in the merge notes"], "blocked"), "2": asks,
                   "3": (["Mark ready", "Changes requested by dana"], "changes"),
                   "4": (["Mark ready", "Blocked: CI red (e2e)"], "blocked"), "5": asks,
                   "6": (["Mark ready", "Not in the merge notes"], "owner")}, got
    print("ok  prsteps.py asks for no review on an owner_merges repository's PR before the merge notes name it")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        gh = os.path.join(tmp, "gh")
        with open(gh, "w") as f:
            f.write(FAKE_GH.replace("#!/usr/bin/env python3 -I", f"#!{sys.executable} -I", 1))
        os.chmod(gh, 0o755)

        out = expect_counts("ccr route, owner's pending review",
                            run_prdata(tmp, base_fixture()))
        json_route(tmp, out)
        minimal_reads(tmp)
        rest_route(tmp, out)
        snapshot_builds(tmp)
        d = json.loads(out)[0]
        assert (d["requested_teams"], d["reviewed_by"]) == ([{"slug": "acme-platform", "name": "Acme Platform"}], ["rev"]), d
        assert d["teams"] == {"acme-platform": {"name": None, "members": None}} and d["ever_ready"] is False, d
        print("ok  prdata.py reads requested teams and who reviewed, for the PR steps;"
              " an unreadable team's members are null, not a stop")
        fx = base_fixture()
        fx["orgs/acme/teams/acme-platform"] = {"name": "Acme Platform"}
        fx["orgs/acme/teams/acme-platform/members"] = [{"login": "rev"}, {"login": "kim"}]
        fx[f"repos/{REPO}/pulls/{N}"]["draft"] = True
        fx[f"repos/{REPO}/issues/{N}/timeline"] = [{"event": "ready_for_review"}, {"event": "convert_to_draft"}]
        r = run_prdata(tmp, fx)
        assert r.returncode == 0, r.stderr
        d = json.loads(r.stdout)[0]
        assert d["teams"] == {"acme-platform": {"name": "Acme Platform", "members": ["kim", "rev"]}}, d["teams"]
        assert d["ever_ready"] is True, d
        print("ok  prdata.py reads a team's members where it can, and a draft's ready history from its timeline")
        del fx[f"repos/{REPO}/issues/{N}/timeline"]
        r = run_prdata(tmp, fx)
        assert r.returncode != 0, "an unreadable timeline must stop the script"
        print("ok  an unreadable timeline stops the script")
        expect_counts("graphql route, owner's pending review",
                      run_prdata(tmp, graphql_threads(base_fixture())))

        fx = base_fixture()
        fx[f"repos/{REPO}/pulls/{N}/ccr/review_threads"].append(
            {"comment_ids": [7777], "resolved": False, "outdated": False})
        r = run_prdata(tmp, fx)
        assert r.returncode != 0 and "404" in r.stderr, \
            f"a 404 outside a pending review must stop: rc={r.returncode} {r.stderr}"
        print("ok  a 404 on a comment in no pending review stops the script")

        fx = base_fixture()
        del fx[f"repos/{REPO}/pulls/{N}/reviews/900/comments"]
        r = run_prdata(tmp, fx)
        assert r.returncode != 0, "an unreadable pending review must stop the script"
        print("ok  an unreadable pending review stops the script")

        fx = base_fixture()
        fx[f"repos/{REPO}/pulls/{N}/reviews"].pop()
        fx[f"repos/{REPO}/pulls/{N}/ccr/review_threads"] = \
            fx[f"repos/{REPO}/pulls/{N}/ccr/review_threads"][2:]
        r = run_prdata(tmp, fx)
        d = json.loads(r.stdout)[0]
        assert (d["owner_pending_drafts"], d["owner_pending_review"]) == (0, None), d
        print("ok  no pending review: owner_pending_drafts 0, owner_pending_review null")

        unread_out = None
        for label, user in (("another account", {"login": "someone-else"}), ("no user read", None)):
            fx = base_fixture()
            fx[f"repos/{REPO}/pulls/{N}/reviews"].pop()  # its pending review is invisible
            fx[f"repos/{REPO}/pulls/{N}/ccr/review_threads"] = \
                fx[f"repos/{REPO}/pulls/{N}/ccr/review_threads"][2:]
            if user is None:
                del fx["user"]
            else:
                fx["user"] = user
            r = run_prdata(tmp, fx)
            assert r.returncode == 0, r.stderr
            d = json.loads(r.stdout)[0]
            got = (d["owner_pending_drafts"], d["owner_pending_review"], d["owner_pending_read"])
            assert got == (None, None, False), f"{label}: {got}"
            unread_out = r.stdout
            print(f"ok  read as {label}: the owner's pending review is unread (null), never 0")

        prp = os.path.join(tmp, "prdata.json")
        with open(prp, "w") as f:
            f.write(out)
        notes = os.path.join(tmp, "notes.json")
        with open(notes, "w") as f:
            json.dump([{"repo": REPO, "pr": N}], f)
        state = os.path.join(tmp, "state.json")
        with open(state, "w") as f:
            json.dump({}, f)
        r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "mergeq.py"), "--state", state,
                      "--notes", notes, "--prdata", prp])
        assert r.returncode == 0, r.stderr
        row = json.load(open(state))["merge"][0]
        assert row["blockers"] == ["Your unsubmitted review: 2 drafts"], row["blockers"]
        print(f"ok  mergeq.py blocks the row: {row['blockers']}")

        with open(prp, "w") as f:
            f.write(unread_out)
        with open(state, "w") as f:
            json.dump({}, f)
        r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "mergeq.py"), "--state", state,
                      "--notes", notes, "--prdata", prp])
        assert r.returncode == 0, r.stderr
        row = json.load(open(state))["merge"][0]
        assert any("unread" in b for b in row["blockers"]), row["blockers"]
        print(f"ok  mergeq.py shows an unread pending review as a blocker: {row['blockers']}")
        assert row["ready"] is False
        clean = dict(json.loads(unread_out)[0], owner_pending_drafts=0, owner_pending_review=None,
                     unresolved=0, approvals=["rev"], changes=[], fail=[], pending=[], checks=1)
        with open(prp, "w") as f:
            json.dump([clean, dict(clean, pr="102", url=clean["url"] + "2")], f)
        with open(notes, "w") as f:
            json.dump([{"repo": REPO, "pr": N}, {"repo": REPO, "pr": "102", "after": N}], f)
        with open(state, "w") as f:
            json.dump({}, f)
        r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "mergeq.py"), "--state", state,
                      "--notes", notes, "--prdata", prp])
        assert r.returncode == 0, r.stderr
        ready = {m["pr"]: m["ready"] for m in json.load(open(state))["merge"]}
        assert ready == {N: True, "102": False}, ready
        print(f"ok  mergeq.py marks only a clean row Ready, not one still after another: {ready}")

        merge_rows(tmp, clean)

        # build.py: an interactive page never carries an open option with no ruling
        def build(st):
            sp, out = os.path.join(tmp, "build-state.json"), os.path.join(tmp, "index.html")
            with open(sp, "w") as f:
                json.dump(st, f)
            return run(tmp, [sys.executable, "-I", os.path.join(WQ, "build.py"),
                             "--state", sp, "--template",
                             os.path.join(WQ, "template.html"), "--out", out])
        unruled = {"title": "Work queue", "decisions": [{"id": "d1", "status": "open",
                   "options": [{"id": "a", "label": "7 days", "ruling": "Owner ruling: 7 days."},
                               {"id": "b", "label": "30 days"}]}]}
        r = build(dict(unruled, interactive=True))
        assert r.returncode != 0 and "d1/b" in r.stderr, \
            f"an interactive state with an unruled option must not build: {r.returncode} {r.stderr}"
        print("ok  build.py refuses an interactive state with an unruled open option")
        r = build(dict(unruled, interactive=False))
        assert r.returncode == 0, r.stderr
        print("ok  build.py builds the same state read-only")
        stamp = now
        built = {"title": "Work queue", "merge": [{"repo": REPO, "pr": "101"}],
                 "prs": [{"repo": REPO, "pr": "102", "steps": [{"label": "Mark ready", "done": True}]}]}
        def restamp(st, minutes_ago):
            st = json.loads(json.dumps(st))
            for x in st.get("merge", []) + st.get("prs", []):
                x["prdataReadAt"] = stamp(minutes_ago)
            for x in st.get("prs", []):
                x["stepsReadAt"] = stamp(minutes_ago)
            return st
        r = build(restamp(built, 2))
        assert r.returncode == 0, r.stderr
        print("ok  build.py builds a PR list stamped this turn")
        r = build(restamp(built, 120))
        assert r.returncode != 0 and "Re-run refresh.py" in r.stderr and "acme/api#101" in r.stderr, r.stderr
        print("ok  build.py refuses a PR list read two hours ago, naming what to re-run")
        noprd = restamp(built, 2)
        del noprd["prs"][0]["prdataReadAt"]
        r = build(noprd)
        assert r.returncode != 0 and "PR item acme/api#102" in r.stderr, r.stderr
        print("ok  build.py refuses a PR item with steps stamped but no prdata stamp")
        for status in ("done", "progress", "yours"):
            bare = {"title": "Work queue", "decisions": [{"id": "d9", "status": status, "options": [],
                                                          "answer": {"choice": "a"}}]}
            r = build(bare)
            assert r.returncode != 0 and "d9" in r.stderr, (status, r.stderr)
            r = build({"title": "Work queue", "decisions": [dict(bare["decisions"][0],
                                                                 outcome="Session [B](https://x) is on it.")]})
            assert r.returncode == 0, (status, r.stderr)
        print("ok  build.py refuses a read answer's card with no outcome: done, in progress or your step")

        # work-queue bugs, issue #261: a status-less decision, the sessions rule, links in bold
        for bad in ({"id": "n1", "options": []}, {"id": "n1", "status": "waiting", "options": []}):
            r = build({"title": "Work queue", "decisions": [bad]})
            assert r.returncode != 0 and "n1" in r.stderr and "status" in r.stderr, r.stderr
        for ok in ("open", "answered", "progress", "yours", "done"):
            r = build({"title": "Work queue", "decisions": [{"id": "n2", "status": ok, "options": [],
                                                             "outcome": "x"}]})
            assert r.returncode == 0, (ok, r.stderr)
        print("ok  build.py refuses a decision with no status, or one the page does not count, naming its id")

        # one card for an answer the owner also posts, issue #263
        def sited(site="https://github.com/acme/api/pull/88", post="Go with A.", status="open"):
            return {"title": "Work queue", "decisions": [
                {"id": "n3", "status": status, "site": site, "outcome": "x",
                 "options": [{"id": "a", "label": "A", "post": "Go with A."}, {"id": "b", "label": "B", "post": post}]}]}
        for status in ("open", "answered", "yours"):
            for post in ("", "  ", None):
                r = build(sited(post=post, status=status))
                assert r.returncode != 0 and "n3/b" in r.stderr and "n3/a" not in r.stderr, r.stderr
        r = build(sited(site="http://github.com/acme/api/pull/88"))
        assert r.returncode != 0 and "n3" in r.stderr and "https" in r.stderr, r.stderr
        for ok in (sited(), sited(status="answered"), sited(status="yours"), sited(post="", status="done")):
            r = build(ok)
            assert r.returncode == 0, r.stderr
        print("ok  build.py refuses a decision with a site whose option has no text to post, or a site not https")

        sess_ledger = [
            {"id": "s-run", "as": "dispatched", "state": "merged", "title": "Worker A", "unmet": []},
            {"id": "s-adopt", "as": "adopted", "state": "closed", "unmet": []},
            {"id": "s-rev", "as": "reviewer", "state": "drafted", "unmet": []},
            {"id": "s-running", "as": "dispatched", "state": "working"},
            {"id": "s-open", "as": "dispatched", "state": "merged", "unmet": ["branch head not on the remote"]},
            {"id": "s-gone", "as": "dispatched", "state": "finished", "archived": True},
            {"id": "s-peer", "as": "dispatched", "state": "finished", "peer": True},
            {"id": "s-self", "as": "dispatched", "state": "finished", "self": True},
            {"id": "s-rev-live", "as": "reviewer", "state": "running"}]
        spl = os.path.join(tmp, "ledger-sessions.json")
        with open(spl, "w") as f:
            json.dump(sess_ledger, f)
        want = ["s-run", "s-adopt", "s-rev"]

        def build_s(st, ledger=spl):
            sp, out = os.path.join(tmp, "bs-state.json"), os.path.join(tmp, "bs.html")
            with open(sp, "w") as f:
                json.dump(st, f)
            return run(tmp, [sys.executable, "-I", os.path.join(WQ, "build.py"), "--state", sp,
                             "--template", os.path.join(WQ, "template.html"), "--out", out,
                             "--sessions", ledger])
        r = build_s({"title": "Work queue"})
        assert r.returncode != 0 and all(i in r.stderr for i in want), r.stderr
        for i in ("s-running", "s-open", "s-gone", "s-peer", "s-self", "s-rev-live"):
            assert i not in r.stderr, (i, r.stderr)
        r = build_s({"title": "Work queue", "sessions": [{"id": i, "title": i} for i in want[:2]]})
        assert r.returncode != 0 and "s-rev" in r.stderr and "s-adopt" not in r.stderr, r.stderr
        r = build_s({"title": "Work queue", "sessions": [{"id": i, "title": i} for i in want]})
        assert r.returncode == 0, r.stderr
        r = build_s({"title": "Work queue", "closed": ["s-rev"],
                     "sessions": [{"id": i, "title": i} for i in want[:2]]})
        assert r.returncode == 0, r.stderr
        print("ok  build.py with --sessions refuses a state missing an archivable session the ledger"
              " implies, and none of the running, open, archived, peer, own or live-reviewer ones")

        # the record is written in the table's own vocabulary, and unmet is read, never assumed
        import importlib.util as _ilu
        _sp = _ilu.spec_from_file_location("wq_sessions_t", os.path.join(WQ, "sessions.py"))
        sessions_mod = _ilu.module_from_spec(_sp)
        _sp.loader.exec_module(sessions_mod)
        with open(os.path.join(tmp, "unread-state.json"), "w") as f:
            json.dump({}, f)
        for st_word in ("merged", "closed", "failed", "finished"):
            rows = sessions_mod.derive([{"id": "x", "as": "dispatched", "state": st_word, "unmet": []}])
            assert [r["id"] for r in rows] == ["x"], st_word
        for rec in ({"id": "u1", "as": "dispatched", "state": "merged"},
                    {"id": "u1", "as": "adopted", "state": "failed", "unmet": None}):
            ul = os.path.join(tmp, "unread-ledger.json")
            with open(ul, "w") as f:
                json.dump([rec, {"id": "u2", "as": "dispatched", "state": "working"},
                           {"id": "u3", "as": "reviewer", "state": "drafted", "unmet": []},
                           {"id": "u4", "as": "dispatched", "state": "merged", "archived": True}], f)
            r = build_s({"title": "Work queue", "sessions": [{"id": "u3", "title": "u3"}]}, ledger=ul)
            assert r.returncode != 0 and "u1" in r.stderr and "unmet" in r.stderr, r.stderr
            for i in ("u2", "u3", "u4"):
                assert i not in r.stderr, (i, r.stderr)
            r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "sessions.py"), "--ledger", ul,
                          "--state", os.path.join(tmp, "unread-state.json")])
            assert r.returncode != 0 and "u1" in r.stderr, r.stderr
        bad_ledgers = (
            ([{"id": "v1", "as": "reviewer", "state": "drafted"}], "v1", "unmet"),
            ([{"id": "v1", "state": "merged", "unmet": []}], "v1", "as"),
            ([{"id": "v1", "as": "Dispatched", "state": "merged", "unmet": []}], "v1", "as"))
        for recs, rid, word in bad_ledgers:
            ul = os.path.join(tmp, "bad-ledger.json")
            with open(ul, "w") as f:
                json.dump(recs, f)
            r = build_s({"title": "Work queue"}, ledger=ul)
            assert r.returncode != 0 and rid in r.stderr and word in r.stderr, (recs, r.stderr)
        assert sessions_mod.derive([{"id": "w", "as": "reviewer", "state": "drafted",
                                     "unmet": ["RUNNING"]}]) == []
        with open(ul, "w") as f:
            json.dump([{}], f)
        r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "sessions.py"), "--ledger", ul,
                      "--state", os.path.join(tmp, "unread-state.json")])  # its refusal names the path
        assert r.returncode != 0 and "bad-ledger.json" in r.stderr, r.stderr
        assert os.path.basename(tmp) not in r.stderr, r.stderr
        print("ok  what a script prints is checked without the temporary directory's random name")
        print("ok  sessions.py lists a run at the table's merged, closed or failed, and refuses a finished"
              " run's or reviewer's record with no unmet list, naming it, and a record whose as it does"
              " not know; a running run and an archived session need none, and a drafted reviewer"
              " still RUNNING is not listed")

        sp = os.path.join(tmp, "derive-state.json")
        with open(sp, "w") as f:
            json.dump({"sessions": [{"id": "s-run", "title": "kept", "done": True}]}, f)
        r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "sessions.py"), "--ledger", spl,
                      "--state", sp])
        got = json.load(open(sp))["sessions"]
        assert r.returncode == 0 and [x["id"] for x in got] == ["s-run", "s-adopt", "s-rev"], (r.stderr, got)
        assert got[0]["title"] == "kept" and got[0]["done"] is True
        print("ok  sessions.py adds the rows the ledger implies, keeping the ones the state holds")

        live_s = {"sessions": [{"id": "s-adopt", "title": "t", "done": True}, {"id": "s-gone", "title": "g"},
                               {"id": "s-old", "title": "o"}]}
        lp, sp = os.path.join(tmp, "cs-live.html"), os.path.join(tmp, "cs-state.json")
        with open(lp, "w") as f:
            f.write('<script id="state" type="application/json">' + json.dumps(live_s) + "</script>")
        with open(sp, "w") as f:
            json.dump({"closed": ["s-old"]}, f)
        r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "carry.py"), "--live", lp, "--state", sp,
                      "--sessions", spl])
        got = {x["id"]: x for x in json.load(open(sp))["sessions"]}
        assert r.returncode == 0 and list(got) == ["s-adopt"] and got["s-adopt"]["done"] is True, (r.stderr, got)
        assert "session s-adopt" in r.stderr
        print("ok  carry.py brings back a session row the build dropped, unless closed or no longer"
              " archivable on the ledger, and keeps its tick")

        # template.html: a link inside bold renders as a bold link
        import re as _re
        tpl = open(os.path.join(WQ, "template.html"), encoding="utf-8").read()
        m = _re.search(r"  function rich\(text\) \{.*?\n  \}\n", tpl, _re.S)
        js = ("function h(tag, attrs, kids) { var o = {tag: tag, attrs: attrs || {}, kids: kids || []};"
              " return o; }\n" + m.group(0) + "\nvar r = rich(process.argv[1]);"
              " console.log(JSON.stringify(r));")
        def rich(text):
            o = subprocess.run(["node", "-e", js, text], capture_output=True, text=True)
            assert o.returncode == 0, o.stderr
            return json.loads(o.stdout)
        b = rich("see **at [its comment](https://x.test/c) now** ok")
        flag = [x for x in b if isinstance(x, dict) and x["attrs"].get("class") == "flag"]
        assert len(flag) == 1, b
        inner = flag[0]["kids"]
        assert any(isinstance(x, dict) and x["tag"] == "a" and x["attrs"]["href"] == "https://x.test/c"
                   and x["attrs"]["text"] == "its comment" for x in inner), inner
        assert "**" not in json.dumps(b) and "](" not in json.dumps(b), b
        assert rich("**[t](https://u.test)**")[0]["kids"][0]["tag"] == "a"
        print("ok  template.html: **[t](u)** renders as a bold link, with no brackets or URL left as text")

        # carry.py: the owner's answers and the conductor's own content both survive a rebuild
        def carry(live_state, new_state):
            lp, sp = os.path.join(tmp, "live.html"), os.path.join(tmp, "carry-state.json")
            with open(lp, "w") as f:
                f.write('<script id="state" type="application/json">' + json.dumps(live_state) + "</script>")
            with open(sp, "w") as f:
                json.dump(new_state, f)
            r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "carry.py"), "--live", lp,
                          "--state", sp])
            assert r.returncode == 0, r.stderr
            return json.load(open(sp)), r.stderr
        live = {"decisions": [
                    {"id": "d1", "status": "answered", "answer": "a", "options": []},
                    {"id": "d2", "status": "answered", "options": [],
                     "answer": {"option": "a", "messaged": False}},
                    {"id": "d5", "status": "answered", "options": [],
                     "answer": {"option": "b", "messaged": True}},
                    {"id": "d3", "status": "done", "answer": "a", "outcome": "Ruled: 7 days.", "options": []},
                    {"id": "d4", "status": "open", "options": []}],
                # a page built before drafts: its held replies are `replies`
                "replies": [{"id": "r1", "text": "Held reply one"}, {"id": "r2", "text": "Held reply two"},
                            {"id": "r3", "text": "Posted already"}]}
        new = {"decisions": [{"id": "d1", "status": "open", "options": []},
                             {"id": "d2", "status": "done", "options": [], "outcome": "Acted on B.",
                              "answer": {"option": "b", "messaged": True}},
                             {"id": "d5", "status": "open", "options": []}],
               "drafts": [], "closed": ["r3", "d4"]}
        got, err = carry(live, new)
        dec = {d["id"]: d for d in got["decisions"]}
        assert (dec["d1"]["status"], dec["d1"]["answer"]) == ("answered", "a"), dec["d1"]
        print("ok  carry.py keeps an answered decision answered where the rebuild reset it to open")
        assert (dec["d2"]["status"], dec["d2"]["answer"]["option"]) == ("done", "b"), dec["d2"]
        print("ok  carry.py never replaces the ledger's confirmed answer with a pick saved but never sent")
        assert (dec["d5"]["status"], dec["d5"]["answer"]["option"]) == ("answered", "b"), dec["d5"]
        print("ok  carry.py keeps the owner's saved answer over a build that reset its status")
        assert dec["d3"]["outcome"] == "Ruled: 7 days." and "d4" not in dec, dec
        assert [x["id"] for x in got["drafts"]] == ["r1", "r2"], got["drafts"]
        assert {x["kind"] for x in got["drafts"]} == {"pr-thread"} and "replies" not in got, got
        assert "draft r1" in err and "decision d3" in err and "r3" not in err, err
        print("ok  carry.py carries held replies from a page built before drafts, as review-thread drafts,"
              " and decisions the rebuild dropped, names them, and leaves out what closed lists")

        # drafts of every kind: carried, ticked and deduplicated like replies (2026-11-27)
        notion = {"id": "n1", "kind": "notion", "label": "Notion · ADR", "url": "https://www.notion.so/x?d=1",
                  "gist": "Why 7 days", "text": "Because `retention_days` is configurable."}
        slack = {"id": "s1", "kind": "slack", "label": "#eng-frontend", "gist": "Heads-up",
                 "text": "Heads-up: the list pages."}
        got, err = carry({"drafts": [dict(notion, done=True, doneAt="2026-11-27T10:00:00Z"), slack],
                          "decisions": []},
                         {"drafts": [dict(notion)], "decisions": []})
        dr = {x["id"]: x for x in got["drafts"]}
        assert dr["n1"]["done"] is True and dr["s1"]["text"] == slack["text"] and "draft s1" in err, (got, err)
        print("ok  carry.py keeps a Notion draft's posted tick and carries a Slack draft the build dropped")
        live = {"decisions": [{"id": "d7", "status": "answered", "answer": {"choice": "a"}, "options": [],
                               "question": "Old wording"}],
                "items": [{"id": "i1", "what": "Old", "done": True}], "drafts": []}
        new = {"decisions": [dict(live["decisions"][0]),
                             {"id": "d7", "status": "open", "options": [], "question": "New wording"}],
               "items": [dict(live["items"][0]), {"id": "i1", "what": "New"}], "drafts": [dict(slack), dict(slack)]}
        got, err = carry(live, new)
        assert len(got["decisions"]) == 1 and len(got["items"]) == 1 and len(got["drafts"]) == 1, got
        d7 = got["decisions"][0]
        assert (d7["question"], d7["status"], d7["answer"]) == ("New wording", "answered", {"choice": "a"}), d7
        assert (got["items"][0]["what"], got["items"][0]["done"]) == ("New", True), got["items"]
        assert "decision d7" in err and "item i1" in err and "draft s1" in err, err
        print("ok  carry.py collapses cards a build copied from the live page and wrote again:"
              " the build's copy wins, the owner's saved answer and tick are kept")
        got, _ = carry({"decisions": [{"id": "e1", "status": "progress", "outcome": "Drafting.", "options": []},
                                      {"id": "e2", "status": "answered", "answer": "a", "options": []}]},
                       {"decisions": [{"id": "e1", "status": "yours", "outcome": "Type go.", "options": []},
                                      {"id": "e2", "status": "progress", "outcome": "Run B.", "answer": "a",
                                       "options": []}]})
        dec = {d["id"]: d for d in got["decisions"]}
        assert (dec["e1"]["status"], dec["e1"]["outcome"]) == ("yours", "Type go."), dec["e1"]
        assert (dec["e2"]["status"], dec["e2"]["outcome"]) == ("progress", "Run B."), dec["e2"]
        print("ok  carry.py never puts a read card back to waiting, and the ledger's state wins between"
              " in progress and your step")
        # an answer read from the ledger is never replaced, nor the state it is given (#359)
        def card(status, choice=None, outcome=None):
            d = {"id": "g1", "status": status, "options": []}
            if choice:
                d["answer"] = {"choice": choice}
            return {"decisions": [dict(d, outcome=outcome) if outcome else d]}
        for was, build_has, want in (
                (card("done", "a", "Done."), card("yours", "b", "Post it."), ("yours", "b", "Post it.")),
                (card("done", "a", "Done."), card("yours", "a", "Post it."), ("yours", "a", "Post it.")),
                (card("done", "a", "Done."), card("answered", "b"), ("answered", "b", None)),
                (card("done", "a", "Done."), card("yours", "a"), ("yours", "a", None)),
                (card("done", "a", "Done."), card("answered", "a"), ("answered", "a", None)),
                (card("done", "a", "Done."), card("open", "a"), ("open", "a", None)),
                (card("done", "a", "Done."), card("open"), ("done", "a", "Done."))):
            d = carry(was, build_has)[0]["decisions"][0]
            assert (d["status"], d["answer"]["choice"], d.get("outcome")) == want, (d, want)
        print("ok  carry.py: a live page's done card never replaces an answer the ledger gives, nor moves on a"
              " state the ledger gives with it; a build with no answer still gets the page's")
        for label, item in (("no done", {"repo": REPO, "pr": "7", "steps": [{"label": "Merge"}],
                                          "stepsReadAt": "2026-11-19T09:00:00Z"}),
                            ("no stamp", {"repo": REPO, "pr": "7", "steps": [{"label": "Merge", "done": False}]})):
            r = build({"title": "Work queue", "prs": [item]})
            assert r.returncode != 0 and f"{REPO}#7" in r.stderr, (label, r.stderr)
        print("ok  build.py refuses a PR item without prsteps.py's stamp, or with a step lacking done")

        def built_state():
            page = open(os.path.join(tmp, "index.html")).read()
            a = page.index('<script id="state" type="application/json">') + 43
            return json.loads(page[a:page.index("</script>", a)])

        # a card that takes several answers, issue #358
        def multi(answer=None, status="answered", **kw):
            d = {"id": "m1", "status": status, "multiSelect": True, "question": "Which go?", "outcome": "x",
                 "options": [{"id": "a", "label": "A", "ruling": "Drop A."}, {"id": "b", "label": "B", "ruling": "Drop B."},
                             {"id": "c", "label": "C", "ruling": "Drop C."},
                             {"id": "none", "label": "None", "ruling": "Keep all.", "exclusive": True}]}
            if answer is not None:
                d["answer"] = answer
            return {"title": "Work queue", "interactive": True, "decisions": [dict(d, **kw)]}
        one = {"multiSelect": False}
        for label, bad, said in (
                ("an unknown option", multi({"choices": ["a", "zz"]}), "no option zz"),
                ("a repeated one", multi({"choices": ["a", "a"]}), "named twice"),
                ("an exclusive one joined", multi({"choices": ["a", "none"]}), "none is exclusive"),
                ("nothing ticked", multi({"choices": []}), "not a list of option ids"),
                ("no choices on a pick the page saved", multi({"note": "x"}), "no choices"),
                ("an answered card with no answer", multi(), "no choices"),
                ("an answered card with a null one",
                 {**multi(), "decisions": [dict(multi()["decisions"][0], answer=None)]}, "no choices"),
                ("a single choice", multi({"choice": "a"}), "takes a list"),
                ("a bare id", multi("a"), "takes a list"),
                ("an unknown option once read", multi({"choices": ["zz"]}, status="done"), "no option zz"),
                ("a list on a single-choice card", multi({"choices": ["a"]}, **one), "takes one option"),
                ("a list as a single choice", multi({"choice": ["a", "b"]}, **one), "takes one option")):
            r = build(bad)
            assert r.returncode != 0 and "m1" in r.stderr and said in r.stderr, (label, r.stderr)
        for ids in ([1, 2], ["a", "a"], ["a", ""], ["a", "b,c"]):
            r = build(multi(status="open", options=[{"id": i, "label": "L", "ruling": "R"} for i in ids]))
            assert r.returncode != 0 and "wrong on m1" in r.stderr, (ids, r.stderr)
        for bad in (multi(status="open", multiSelect="true"),
                    multi(status="open", options=[{"id": "a", "label": "A", "ruling": "R", "exclusive": "true"}])):
            r = build(bad)
            assert r.returncode != 0 and "true or false" in r.stderr and "m1" in r.stderr, r.stderr
        unruled = multi(status="open")
        del unruled["decisions"][0]["options"][1]["ruling"]
        r = build(unruled)
        assert r.returncode != 0 and "m1/b" in r.stderr, r.stderr
        for ok in (multi(status="open"), multi({"choices": ["a", "c"]}), multi({"choices": ["none"]}),
                   multi({"note": "in my own words"}, status="done")):
            r = build(ok)
            assert r.returncode == 0, r.stderr
        print("ok  build.py refuses a list naming an unknown option, one twice, or an exclusive one with"
              " another, an empty one, and either card's answer in the other's form")
        for kept in ({"choice": "a"}, {"choice": "gone"}, "a", {"note": "in my own words"}):
            r = build(multi(kept, **one))
            assert r.returncode == 0 and built_state()["decisions"][0]["answer"] == kept, r.stderr
        print("ok  build.py builds a single-choice card with whatever answer a page in use has saved on it")
        saved = {"choices": ["a", "c"], "note": "n", "at": "2026-12-25T10:00:00Z", "messaged": True}
        got, _ = carry(multi(saved), multi(status="open"))
        assert (got["decisions"][0]["status"], got["decisions"][0]["answer"]) == ("answered", saved), got
        r = build(got)
        assert r.returncode == 0 and built_state()["decisions"][0]["answer"] == saved, r.stderr
        got, _ = carry(multi(saved), multi({"choices": ["b"]}, status="progress"))
        assert got["decisions"][0]["answer"] == {"choices": ["b"]}, got
        got, _ = carry(multi(saved), {"decisions": []})
        assert got["decisions"][0]["answer"] == saved, got
        print("ok  carry.py carries a saved list whole, and never merges it with the ledger's")

        # template.html: what a tick leaves chosen, and the comment's line
        def js_fn(name):
            return _re.search(r"  function " + name + r"\(.*?(?:\n  )?\}\n(?=\n|  function|  //)", tpl, _re.S).group(0)
        levels = _re.search(r"  var LEVELS = .*?;\n", tpl).group(0)
        js2 = ("".join(js_fn(n) for n in ("find", "optLabel", "many", "alone", "chosenIds", "fits", "dropStale", "tickOption", "clean"))
               + levels + js_fn("commentText")
               + "var a = JSON.parse(process.argv[1]); console.log(JSON.stringify(eval(a[0]).apply(null, a.slice(1))));")
        def page_fn(name, *args):
            o = subprocess.run(["node", "-e", js2, json.dumps([name, *args])], capture_output=True, text=True)
            assert o.returncode == 0, o.stderr
            return json.loads(o.stdout)
        card = multi()["decisions"][0]
        opt = {o["id"]: o for o in card["options"]}
        for have, tick, want in ((["c"], "a", ["a", "c"]), (["a", "c"], "a", ["c"]), (["a", "c"], "none", ["none"]),
                                 (["none"], "b", ["b"]), (["none"], "none", [])):
            assert page_fn("tickOption", card, have, opt[tick]) == want, (have, tick, want)
        assert page_fn("fits", card, ["a", "c"]) and not page_fn("fits", card, ["a", "none"]) \
            and not page_fn("fits", card, ["zz"]) and not page_fn("fits", card, None)
        def stale(d, pick):
            o = subprocess.run(["node", "-e", js2.rsplit("var a =", 1)[0] + "var a = JSON.parse(process.argv[1]);"
                                " dropStale(a[0], a[1]); console.log(JSON.stringify(a[1]));", json.dumps([d, pick])],
                               capture_output=True, text=True)
            assert o.returncode == 0, o.stderr
            return json.loads(o.stdout)
        one = {k: v for k, v in card.items() if k != "multiSelect"}
        for d, pick in ((card, {"choices": ["a", "zz"], "note": "n"}), (card, {"choice": "a", "note": "n"}),
                        (one, {"choices": ["a"], "note": "n"})):
            assert stale(d, pick) == {"note": "n", "dropped": True}, (d, pick)
        for d, pick in ((card, {"choices": ["a", "c"]}), (card, {"note": "n"}), (one, {"choice": "a"}), (one, {"note": "n"}),
                        (card, {"choices": []}), (one, {"choices": []})):
            assert stale(d, dict(pick)) == pick, (d, pick)
        # the page's own start-up code, run once per rebuild over one tab's storage
        start = tpl[tpl.index("  try { var saved = JSON.parse(sessionStorage"):tpl.index("  function find(list, id)")]
        def reload(decisions, stored):
            js = (js2.rsplit("var a =", 1)[0] + "var box = JSON.parse(process.argv[1]), KEY = 'k', picks = {}, ticks = {};"
                  "var state = { decisions: box.decisions }; var sessionStorage = { getItem: function () { return box.stored; },"
                  " setItem: function (k, v) { box.stored = v; } };" + start
                  + "console.log(JSON.stringify([picks, box.stored]));")
            o = subprocess.run(["node", "-e", js, json.dumps({"decisions": decisions, "stored": stored})],
                               capture_output=True, text=True)
            assert o.returncode == 0, o.stderr
            return json.loads(o.stdout)
        whole = multi(status="open")["decisions"][0]
        fewer = dict(whole, options=[o for o in whole["options"] if o["id"] != "b"])
        first = json.dumps({"picks": {"m1": {"choices": ["a", "b"], "note": "n"}}, "ticks": {}})
        assert reload([whole], first)[0]["m1"]["choices"] == ["a", "b"]
        got, stored = reload([fewer], first)
        assert got["m1"] == {"note": "n", "dropped": True}, got
        got, _ = reload([whole], stored)
        assert got["m1"] == {"note": "n", "dropped": True}, got
        print("ok  template.html: a pick cleared by one rebuild stays cleared when the next brings its option back")
        print("ok  template.html: a list that no longer fits, or a pick in the other form, goes and its note stays")
        print("ok  template.html: an exclusive option and any other clear each other, and ticks keep the card's order")
        at = "2026-12-25T10:00:00.000Z"
        single = {"id": "s1", "question": "Keep 7 or 30?", "options": [{"id": "a", "label": "7 days"}],
                  "answer": {"choice": "a", "note": "ok"}}
        card["answer"] = {"choices": ["a", "c"]}
        lines = page_fn("commentText", {"decisions": [single, card]}, ["s1", "m1"], at).split("\n")
        assert lines[1:4] == ["- Keep 7 or 30? (s1): 7 days (a)", "  Note: ok", "- Which go? (m1): A; C (a, c)"], lines
        big = [dict(card, id=f"m{n}", question="Q" * 200, answer={"choices": [f"option-{k}" for k in range(8)]},
                    options=[{"id": f"option-{k}", "label": "L" * 200} for k in range(8)]) for n in range(25)]
        text = page_fn("commentText", {"decisions": big}, [d["id"] for d in big], at)
        ids_whole = "(" + ", ".join(f"option-{k}" for k in range(8)) + ")"
        assert len(text) <= 3900 and text.count(ids_whole) == 25, (len(text), text.count(ids_whole))
        print("ok  template.html: the comment names every chosen id, whole when labels are cut, and a"
              " single-choice line is as it was")

        # prune.py: only a PR-bound draft is pruned on its PR's state
        def prune(state_in, prdata_in):
            sp, pp = os.path.join(tmp, "prune-state.json"), os.path.join(tmp, "prune-prdata.json")
            for path, v in ((sp, state_in), (pp, prdata_in)):
                with open(path, "w") as f:
                    json.dump(v, f)
            r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "prune.py"), "--state", sp,
                          "--prdata", pp])
            assert r.returncode == 0, r.stderr
            return json.load(open(sp))
        merged = [{"repo": REPO, "pr": "7", "merged": True, "state": "closed"}]
        got = prune({"drafts": [
            {"id": "t1", "kind": "pr-thread", "repo": REPO, "pr": "7", "done": True},
            {"id": "t2", "kind": "pr-thread", "repo": REPO, "pr": "7"},
            {"id": "b1", "kind": "pr-body", "repo": REPO, "pr": "7", "done": True},
            {"id": "n1", "kind": "notion", "repo": REPO, "pr": "7", "done": True},
            {"id": "s1", "kind": "slack", "done": True},
            {"id": "l1", "kind": "linear", "url": "https://linear.app/x"}], "closed": ["l1"]}, merged)
        assert [x["id"] for x in got["drafts"]] == ["t2", "n1", "s1"], got["drafts"]
        assert got["closed"] == ["l1", "t1", "b1"], got["closed"]
        lp = os.path.join(tmp, "prune-live.html")
        with open(lp, "w") as f:
            f.write('<script id="state" type="application/json">' + json.dumps(
                {"drafts": [{"id": "t1", "kind": "pr-thread", "repo": REPO, "pr": "7", "done": True}]})
                    + "</script>")
        r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "carry.py"), "--live", lp, "--state",
                      os.path.join(tmp, "prune-state.json")])
        assert r.returncode == 0 and "t1" not in [x["id"] for x in json.load(
            open(os.path.join(tmp, "prune-state.json")))["drafts"]], (r.stderr,)
        print("ok  prune.py lists what it pruned under closed, so a later build brings no copy back from a live page")
        print("ok  prune.py drops a posted review-thread reply or body edit once its PR merged, keeps an"
              " unposted one, never prunes a Notion or Slack draft on a PR's state, and drops what closed lists")
        got = prune({"replies": [{"id": "r1", "repo": REPO, "pr": "7", "done": True},
                                 {"id": "r2", "repo": REPO, "pr": "7"}]}, merged)
        assert [x["id"] for x in got["drafts"]] == ["r2"] and "replies" not in got, got
        print("ok  prune.py reads a state with only replies as review-thread drafts")

        # build.py: drafts are checked by kind; an old state with only replies still builds
        whole = {
            "pr-thread": {"repo": REPO, "pr": "7", "url": f"https://github.com/{REPO}/pull/7#discussion_r1"},
            "pr-body": {"repo": REPO, "pr": "7", "url": f"https://github.com/{REPO}/pull/7", "old": "Old line."},
            "notion": {"url": "https://www.notion.so/x?d=1"},
            "linear": {"url": "https://linear.app/acme/issue/ACME-1#comment-1"},
            "slack": {},
            "post": {"url": "https://forum.example.com/t/1"}}
        for kind, extra in whole.items():
            d = dict(id="x-" + kind, kind=kind, label="Somewhere", gist="One line", text="Exact text", **extra)
            r = build({"title": "Work queue", "drafts": [d]})
            assert r.returncode == 0, (kind, r.stderr)
            for k in ("label", "gist", "text") + tuple(extra):
                r = build({"title": "Work queue", "drafts": [{x: v for x, v in d.items() if x != k}]})
                assert r.returncode != 0 and f"no {k}" in r.stderr and "x-" + kind in r.stderr, (kind, k, r.stderr)
        r = build({"title": "Work queue", "drafts": [dict(id="h", kind="post", label="L", gist="g", text="t",
                                                          url="http://example.com")]})
        assert r.returncode != 0 and "not https" in r.stderr, r.stderr
        r = build({"title": "Work queue", "drafts": [dict(id="k", kind="email", label="L", gist="g", text="t")]})
        assert r.returncode != 0 and "not one of" in r.stderr, r.stderr
        print("ok  build.py builds a whole draft of each kind, a Slack one with no url, and refuses one lacking"
              " any field its kind needs, an http url or an unknown kind")
        old_page = {"title": "Work queue", "replies": [
            {"id": "123", "repo": REPO, "pr": "7", "url": f"https://github.com/{REPO}/pull/7#discussion_r123",
             "who": "rev", "gist": "Asked for a test", "text": "Added in abc1234.", "note": "Fix in abc1234."}]}
        r = build(old_page)
        assert r.returncode == 0, r.stderr
        st_out = built_state()
        assert "replies" not in st_out and st_out["drafts"][0]["kind"] == "pr-thread" \
            and st_out["drafts"][0]["label"] == "#7", st_out
        print("ok  build.py builds an old state carrying only replies, as review-thread drafts")
        r = build({"title": "Work queue", "decisions": [{"id": "d1", "status": "open", "options": []}] * 2,
                   "drafts": [dict(id="s", kind="slack", label="#c", gist="g", text="t")] * 2})
        st_out = built_state()
        assert r.returncode == 0 and len(st_out["decisions"]) == 1 and len(st_out["drafts"]) == 1, st_out
        assert "decision d1" in r.stderr and "draft s" in r.stderr, r.stderr
        print("ok  build.py collapses cards that share an id to one, and names them")

        # prsteps.py: the "Your PRs" items, steps read from prdata, never ticked
        def pr(n, **kw):
            base = dict(repo=REPO, pr=n, url=f"https://github.com/{REPO}/pull/{n}", title=f"PR {n}",
                        draft=False, state="open", merged=False, approvals=[], changes=[],
                        requested_teams=[], reviewed_by=[], readAt=stamp())
            base.update(kw)
            return base
        prdata = [pr("1", draft=True), pr("12", draft=True), pr("13", draft=True, ever_ready=True), pr("14", draft=True, ever_ready=None, ever_ready_read=False), pr("2", requested_teams=[{"slug": "acme-platform", "name": "Acme Platform"}]),
                  pr("9", draft=True, ever_ready=True),
                  pr("10", reviewed_by=["out"], approvals=["out"],
                     teams={"acme-platform": {"name": "Acme Platform", "members": ["kim"]}}),
                  pr("11", reviewed_by=["kim"], approvals=["kim"], fail=["e2e"],
                     teams={"acme-platform": {"name": "Acme Platform", "members": ["kim"]}}),
                  pr("3", reviewed_by=["rev"], approvals=["rev"]), pr("4", merged=True, state="closed"),
                  pr("5", approvals=["rev"]),
                  pr("6", reviewed_by=["rev", "dana"], approvals=["rev"], changes=["dana"]),
                  pr("8", requested_teams=[{"slug": "acme-platform", "name": "Acme Platform"}]),
                  pr("15", requested_teams=None, requested_teams_read=False)]
        prs = [{"repo": REPO, "pr": "1", "team": "payments"},
               {"repo": REPO, "pr": "12", "awaitingPublish": True},
               {"repo": REPO, "pr": "13", "awaitingPublish": True},
               {"repo": REPO, "pr": "14", "awaitingPublish": True},
               {"repo": REPO, "pr": "2", "team": "Acme Platform",
                "review": {"href": "https://tracker.example.com/r/2", "label": "Tracker review", "drafts": 2},
                "issues": [{"label": "#9", "href": f"https://github.com/{REPO}/issues/9"}]},
               {"repo": REPO, "pr": "3", "team": "payments",
                "review": {"href": "https://tracker.example.com/r/3", "label": "Tracker review", "drafts": None},
                "issues": [{"k": "tr", "label": "T-1", "href": "https://tracker.example.com/T-1"}]},
               {"repo": REPO, "pr": "4"},
               {"repo": REPO, "pr": "6", "team": "payments"},
               {"repo": REPO, "pr": "8", "team": "acme platform"},
               {"repo": REPO, "pr": "15", "team": "payments"},
               {"repo": REPO, "pr": "9", "team": "payments"},
               {"repo": REPO, "pr": "10", "team": "Acme Platform"},
               {"repo": REPO, "pr": "11", "team": "acme-platform"},
               {"repo": REPO, "pr": "5", "session": "https://claude.ai/code/session_X",
                "review": {"href": "https://tracker.example.com/r/5", "label": "Tracker review"}}]
        for name, val in (("prdata.json", prdata), ("prs.json", prs),
                          ("state.json", {"merge": [{"repo": REPO, "pr": "5", "blockers": [],
                                                     "prdataReadAt": stamp()}],
                                          "doneRecent": []})):
            with open(os.path.join(tmp, name), "w") as f:
                json.dump(val, f)
        r = run(tmp, [sys.executable, "-I", os.path.join(WQ, "prsteps.py"), "--state", state,
                      "--prs", os.path.join(tmp, "prs.json"), "--prdata", os.path.join(tmp, "prdata.json")])
        assert r.returncode == 0, r.stderr
        st = json.load(open(state))
        steps = {p["pr"]: [s["done"] for s in p["steps"]] for p in st["prs"]}
        assert steps == {"1": [False, False, False, False], "12": [False, False, False, False],
                         "13": [False, False, False, False], "14": [False, False, False, False], "2": [True, True, False, False],
                         "3": [True, True, True, False], "6": [True, True, False, False],
                         "8": [True, True, False, False], "15": [True, False, False, False], "9": [False, False, False, False],
                         "10": [True, True, False, False], "11": [True, True, True, False]}, steps
        print(f"ok  prsteps.py reads each step from prdata: {steps}")
        by = {p["pr"]: p for p in st["prs"]}
        assert by["2"]["steps"][1]["label"] == "Request Acme Platform"
        print("ok  the caller's team matches the forge team's name or slug, ignoring case")
        assert by["6"]["steps"][2]["label"] == "Changes requested" and by["6"]["waitsOn"] == "team"
        print("ok  an outstanding change request holds Team approves, shown as Changes requested, never Merge next")
        assert by["9"]["steps"][0]["label"] == "Held in draft" and by["9"]["waitsOn"] == "held"
        assert by["13"]["steps"][0]["label"] == "Held in draft" and by["13"]["waitsOn"] == "held"
        assert by["1"]["steps"][0]["label"] == "Draft" and by["1"]["waitsOn"] == "draft"
        assert by["14"]["steps"][0]["label"] == "Draft" and by["14"]["waitsOn"] == "unread"
        assert by["12"]["steps"][0]["label"] == "Mark ready" and by["12"]["waitsOn"] == "owner"
        print("ok  a draft is offered to mark ready only where its run reported it awaiting the owner's publish;"
              " one ever ready stays held even so; one awaiting publish with unread history is not offered and"
              " waits as unread; any other is a plain Draft")
        assert by["15"]["steps"][1]["label"] == "Request payments — check: requests not read"
        print("ok  unread team requests leave Request the owner's step, labelled unverified")
        assert by["10"]["steps"][2] == {"label": "Team approves", "done": False}
        assert by["3"]["steps"][2]["label"] == "Team approves — approved (team not verified)"
        print("ok  where the team's members were read only a member's approval counts; otherwise it is labelled unverified")
        assert all(p["steps"][3]["label"] != "Merge" for p in st["prs"])
        assert by["3"]["steps"][3]["label"] == "Not in the merge notes" and by["3"]["waitsOn"] == "blocked"
        assert by["11"]["steps"][3]["label"] == "Blocked: CI red (e2e)" and by["11"]["waitsOn"] == "blocked"
        print("ok  an approved PR that is not a Ready merge row names its blocker, never Merge")
        assert {k: p["waitsOn"] for k, p in by.items()} == {"1": "draft", "12": "owner", "13": "held", "14": "unread", "2": "team", "3": "blocked",
                                                           "6": "team", "8": "team", "15": "owner", "9": "held",
                                                           "10": "team", "11": "blocked"}
        assert all(p.get("stepsReadAt") for p in st["prs"])
        print("ok  each item says whose step is next and carries prsteps.py's stamp")
        labels = {p["pr"]: [(l["k"], l["label"]) for l in p["links"]] for p in st["prs"]}
        assert labels["2"] == [("gh", "#2"), ("rv", "Tracker review · 2 drafts"), ("iss", "#9")], labels["2"]
        assert labels["3"] == [("gh", "#3"), ("rv", "Tracker review"), ("tr", "T-1")], labels["3"]
        assert by["1"]["noIssue"] and not by["2"]["noIssue"]
        print("ok  the review link sits right after the PR link, with a count only where one was read;"
              " an issue keeps a caller's kind, and none says so")
        assert st["doneRecent"] and "#4" in st["doneRecent"][0] and "merged" in st["doneRecent"][0], st["doneRecent"]
        assert "4" not in steps
        print(f"ok  a merged PR leaves the section for Done recently: {st['doneRecent'][0]}")
        assert "5" not in steps and [l["k"] for l in st["merge"][0]["links"]] == ["ses", "gh", "rv"], st["merge"]
        print("ok  a PR that is a merge row is not listed twice, and its row takes the links")
        r = build(dict(st, title="Work queue"))
        assert r.returncode == 0, r.stderr
        print("ok  build.py builds the prsteps.py output")


if __name__ == "__main__":
    main()
