#!/usr/bin/env python3
"""Run owner-channel's work-queue prdata.py and mergeq.py against a stubbed `gh`,
and build.py and prsteps.py against fake states.

    python3 -I scripts/test_work_queue_prdata.py

Standard library only. A fake `gh` on PATH answers each `gh api` route from a
fixture and fails every other route with HTTP 404, as GitHub does, so the
scripts run unchanged. The fixture is the shape reported from a live run
(owner's report, 2026-11-18): the owner's PENDING review on a PR, whose comment
ids appear in the thread listing but 404 on pulls/comments/{id}. Each case
asserts what the scripts emit, and that every other failed read still stops.

prdata.py's --from-json route is run on the GitHub MCP tools' reads, in the shapes
they returned live (2026-11-20), including what they cannot read, and on the same
fixture's REST reads in the document's REST form, which must emit what `gh` does.
refresh.py runs the whole pipeline over that REST document.

The drafts the owner posts (2026-11-27): every kind is checked by build.py, carried
and ticked by carry.py, and pruned by prune.py only where it is bound to a PR; a
state carrying only the earlier `replies` still loads; cards sharing an id are
collapsed, the build's copy winning bar a saved owner answer.
"""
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

    st = json.load(open(os.path.join(WQ, "state.example.json")))
    # the example's drafts: a review-thread reply and a body edit on #101, and Notion, Linear,
    # Slack and forum drafts that name no PR and must never be read from GitHub
    st.update(merge=[], prs=[], interactive=False)
    paths = {}
    for name, v in (("state", st), ("prs", [{"repo": REPO, "pr": N, "team": "acme-platform"}]),
                    ("notes", [{"repo": REPO, "pr": N}]), ("reads", rest_doc(fx)),
                    ("sessions", [])):
        paths[name] = os.path.join(tmp, f"r-{name}.json")
        with open(paths[name], "w") as f:
            json.dump(v, f)
    out = os.path.join(tmp, "r-index.html")
    args = [sys.executable, "-I", os.path.join(WQ, "refresh.py"), "--state", paths["state"],
            "--prs", paths["prs"], "--notes", paths["notes"], "--owner", OWNER,
            "--from-json", f"{REPO}={paths['reads']}", "--sessions", paths["sessions"], "--out", out]
    env = {"PATH": "/nonexistent"}  # no gh: a repository with a document reads nothing else
    r = run(tmp, args + ["--first"], env=env)
    assert r.returncode == 0, r.stderr
    built = json.load(open(paths["state"]))
    assert [m["pr"] for m in built["merge"]] == [N] and built["merge"][0]["ready"] is False, built["merge"]
    assert "merge: +['acme/api#101']" in r.stdout and os.path.exists(out), r.stdout
    assert "read: 1 PRs in 1 repositories" in r.stdout and "withheld" not in r.stdout, r.stdout
    opened = sum(1 for d in built["decisions"] if d.get("status") == "open")
    assert f"decisions open: {opened}" in r.stdout and opened >= 1, r.stdout
    with open(paths["sessions"], "w") as f:
        json.dump([{"id": "s-new", "as": "dispatched", "state": "merged", "title": "Ledger run", "unmet": []}], f)
    r2 = run(tmp, args + ["--first"], env=env)
    assert r2.returncode == 0 and "s-new" in [x["id"] for x in json.load(open(paths["state"]))["sessions"]], r2.stderr
    with open(paths["sessions"], "w") as f:
        json.dump([], f)
    print("ok  refresh.py prints the open-decision count, and adds a session row the ledger implies")
    assert {d["kind"] for d in built["drafts"]} == {"pr-thread", "pr-body", "notion", "linear", "slack", "post"}
    print("ok  refresh.py: the REST document through mergeq, prsteps, prune and build;"
          " the owner's unsubmitted review keeps the row from Ready; drafts that name no PR are"
          " carried and never read from GitHub")
    r = run(tmp, args + ["--live", out], env=env)
    assert r.returncode == 0 and "merge:" not in r.stdout, (r.stdout, r.stderr)
    unapproved = rest_doc(fx)
    unapproved["prs"][N]["reviews"] = [x for x in unapproved["prs"][N]["reviews"] if x["state"] != "APPROVED"]
    with open(paths["reads"], "w") as f:
        json.dump(unapproved, f)
    r = run(tmp, args + ["--first"], env=env)
    assert r.returncode == 0 and f"withheld from the merge rows: {REPO}#{N} (No approval yet)" in r.stdout, r
    with open(paths["reads"], "w") as f:
        json.dump(rest_doc(fx), f)
    r = run(tmp, args + ["--first"], env=env)
    assert r.returncode == 0, r.stderr
    print("ok  refresh.py passes through each PR the merge rows withhold, with its reason")
    print("ok  refresh.py --live: carry.py over the published page; nothing reported changed")
    page = open(out).read()
    a, b = page.index('<script id="state" type="application/json">'), page.index("</script>", page.index('id="state"'))
    head = page[:a] + '<script id="state" type="application/json">'
    live = json.loads(page[len(head):b].replace("\\u003c", "<"))
    live["merge"] = []  # the live page as it stood before #101's row
    with open(out, "w") as f:
        f.write(head + json.dumps(live).replace("<", "\\u003c") + page[b:])
    r = run(tmp, args + ["--live", out], env=env)
    assert r.returncode == 0 and "merge: +['acme/api#101']" in r.stdout, (r.stdout, r.stderr)
    print("ok  refresh.py --live onto --out: the change is read against the live page, not the new build")
    r = run(tmp, args[:-6] + ["--sessions", paths["sessions"], "--out", out, "--first"], env=env)
    assert r.returncode != 0 and "refresh stopped at prdata.py" in r.stderr, r
    print("ok  refresh.py: a repository with no document and no gh stops the refresh")
    with open(paths["notes"], "w") as f:
        json.dump([{"repo": REPO, "pr": N}, {"repo": "acme/web", "pr": "7"}], f)
    r = run(tmp, args + ["--first"], env=env)
    assert r.returncode != 0 and "acme/web has no --from-json" in r.stderr, r
    print("ok  refresh.py: with any document, a repository without one stops; gh is never tried")
    with open(paths["notes"], "w") as f:
        json.dump([{"repo": REPO, "pr": N, "after": "55"}], f)
    r = run(tmp, args + ["--first"], env=env)
    row = json.load(open(paths["state"]))["merge"][0]
    assert r.returncode == 0 and f"come after: {REPO}#55 (" in r.stderr, r
    assert "After #55, which was not read" in row["blockers"], row
    print("ok  refresh.py reads the PR a note's order names; unread, it blocks that row, never the page")
    with open(paths["notes"], "w") as f:
        json.dump([{"repo": REPO, "pr": N}], f)
    with open(paths["state"], "w") as f:
        json.dump(dict(st, drafts=st["drafts"] + [
            {"id": "w7", "kind": "pr-thread", "label": "#7", "repo": "acme/web", "pr": "7", "gist": "g",
             "text": "t", "url": "https://github.com/acme/web/pull/7#discussion_r7"}]), f)
    r = run(tmp, args + ["--first"], env=env)
    assert r.returncode == 0, (r.stdout, r.stderr)
    w7 = [d for d in json.load(open(paths["state"]))["drafts"] if d["id"] == "w7"]
    assert w7 and "no --from-json document for acme/web" in w7[0]["prUnread"], w7
    assert "drafts kept with their PR unread: acme/web#7" in r.stderr and os.path.exists(out), r.stderr
    print("ok  refresh.py: a draft whose PR cannot be read (no document) is kept with a warning;"
          " the rest of the page builds")
    with open(paths["state"], "w") as f:
        json.dump(dict(st, drafts=st["drafts"] + [
            {"id": "u9", "kind": "pr-body", "label": "#999 body", "repo": REPO, "pr": "999", "gist": "g",
             "old": "o", "text": "t", "url": f"https://github.com/{REPO}/pull/999", "done": True}]), f)
    r = run(tmp, args + ["--first"], env=env)
    assert r.returncode == 0, (r.stdout, r.stderr)
    built = json.load(open(paths["state"]))
    u9 = [d for d in built["drafts"] if d["id"] == "u9"]
    assert u9 and u9[0].get("prUnread") and u9[0]["done"] is True, u9
    assert [m["pr"] for m in built["merge"]] == [N], built["merge"]
    page = open(out).read()
    assert '"prUnread"' in page and "read the PR: " in page, "the template shows the warning"
    print("ok  refresh.py: a ticked body edit whose PR the document lacks is kept, never pruned, with"
          " its warning, and the merge rows still build")
    with open(paths["state"], "w") as f:
        json.dump(dict(st, drafts=st["drafts"] + [dict(u9[0], pr=N, id="u10")]), f)
    r = run(tmp, args + ["--first"], env=env)
    assert r.returncode == 0 and not [d for d in json.load(open(paths["state"]))["drafts"]
                                      if d.get("prUnread")], (r.stdout, r.stderr)
    print("ok  refresh.py: a draft whose PR was read carries no warning, a stale one cleared")
    old = {k: v for k, v in st.items() if k != "drafts"}
    old["replies"] = [{"id": "r1", "repo": REPO, "pr": N, "who": "rev", "gist": "g", "text": "t",
                       "url": f"https://github.com/{REPO}/pull/{N}#discussion_r1"}]
    with open(paths["state"], "w") as f:
        json.dump(old, f)
    r = run(tmp, args + ["--first"], env=env)
    assert r.returncode == 0 and "read: 1 PRs" in r.stdout, (r.stdout, r.stderr)
    assert [d["id"] for d in json.load(open(paths["state"]))["drafts"]] == ["r1"]
    print("ok  refresh.py: an old state carrying only replies reads their PR and builds them as drafts")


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
        rest_route(tmp, out)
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
        import datetime
        def stamp(minutes_ago=0):
            t = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=minutes_ago)
            return t.strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(os.path.join(WQ, "state.example.json")) as f:
            example = json.load(f)
        r = build(example)
        assert r.returncode != 0 and "Re-run refresh.py" in r.stderr and "acme/api#101" in r.stderr, r.stderr
        print("ok  build.py refuses state.example.json as it stands: its PR stamps are not this turn's")
        def restamp(st, minutes_ago):
            st = json.loads(json.dumps(st))
            for x in st.get("merge", []) + st.get("prs", []):
                x["prdataReadAt"] = stamp(minutes_ago)
            for x in st.get("prs", []):
                x["stepsReadAt"] = stamp(minutes_ago)
            return st
        r = build(restamp(example, 2))
        assert r.returncode == 0, r.stderr
        print("ok  build.py builds state.example.json stamped this turn")
        r = build(restamp(example, 120))
        assert r.returncode != 0 and "not read this turn" in r.stderr, r.stderr
        print("ok  build.py refuses a PR list read two hours ago, naming what to re-run")
        noprd = restamp(example, 2)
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
        print("ok  prune.py lists what it pruned under closed, so carry.py does not bring it back from the live page")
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
