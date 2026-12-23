"""One work-queue refresh: the whole pipeline in its order, from one command.

    python3 -I refresh.py --state state.json --prs prs.json --notes merge-notes.json \
        --owner LOGIN --sessions ledger-sessions.json [--team SLUG] [--from-json owner/name=reads.json] \
        [--pending-blocker 'REGEX=Text'] (--live live.html | --first) --out index.html

Run it after writing state.json from the turn's snapshot, prs.json and the merge
notes from the ledger, ledger-sessions.json as *Sessions to archive* says (owner-channel,
work-queue.md, *Building it*), and reading the
live page (--live: the file the Artifact tool's `read` saved) or, where none is
published yet, --first. It reads no watch listing and publishes nothing: choosing
the page's row (*Which page*) and the publish stay the session's.

The PRs it reads are exactly the ones the build shows: each in prs.json, each the
merge notes name, as `after` included, and each PR-bound draft's in state.json — a review-thread reply
or a PR body edit (drafts.py) — grouped by repository, bar a draft carry.py brings
back from the live page, which it names for the ledger. **A draft bound to no PR —
Notion, Linear, Slack, any other site — is never read from GitHub**: it is skipped
here, and never stops the refresh. A state carrying only `replies` is read as
review-thread drafts. Repositories are read through `gh api`, or, with any --from-json, each from
its document (prdata.py's `JsonSource`: the MCP or REST route) and never through
`gh`: a session that may not use `gh` passes one per repository, and one missing
stops the refresh for a PR in prs.json or the merge notes.

**A PR that only a draft names is read on its own, and a failed read never stops
the refresh** (owner's ruling, 2026-11-27): the draft is kept, stamped `prUnread`
with the reason, which the page shows as a warning, and prune.py, finding no read
of its PR, never prunes it. So is a PR that only a note's `after` names: unread, it blocks
the row that comes after it. Every other draft's `prUnread` is cleared. The PRs the
page lists itself still fail closed. Then, over that one read: prdata.py -> mergeq.py -> prsteps.py
-> prune.py -> sessions.py -> carry.py (unless --first) -> build.py. Any step that fails stops
the refresh, naming it, and no page is written; state.json may be part-rebuilt,
and a re-run rebuilds it.

It prints the page's path, each open PR the merge notes name and mergeq.py withheld
from the merge rows with its reason, each row whose mergeable state GitHub had not
computed, and what changed against the live page: the merge rows,
PR items, decisions, drafts, items and sessions added or dropped, and the merge
rows now Ready, and the open decisions it rendered (`decisions open: N`). carry.py's own lines (what it carried back) pass through on stderr;
each is read back into the ledger before the next build.
"""
import argparse
import json
import os
import re
import importlib.util
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("wq_drafts", os.path.join(HERE, "drafts.py"))
drafts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(drafts)


def run(step, *args, stdout=None):
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, step), *args],
                       stdout=stdout if stdout is not None else subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.exit(f"refresh stopped at {step} (exit {r.returncode}); nothing was built")
    return r.stdout


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def live_state(path):
    page = open(path, encoding="utf-8").read()
    m = re.search(r'<script id="state" type="application/json">(.*?)</script>', page, re.S)
    return drafts.normalise(json.loads(m.group(1))) if m else {}


def ids(st, key):
    out = set()
    for x in st.get(key) or []:
        if isinstance(x, dict):
            out.add(str(x.get("id") or f'{x.get("repo")}#{x.get("pr")}'))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", required=True)
    ap.add_argument("--prs", required=True)
    ap.add_argument("--notes", required=True)
    ap.add_argument("--owner", required=True)
    ap.add_argument("--sessions", required=True,
                    help="the ledger's sessions as a JSON list (sessions.py); [] where it has none")
    ap.add_argument("--team", action="append", default=[])
    ap.add_argument("--from-json", action="append", default=[], metavar="REPO=FILE")
    ap.add_argument("--pending-blocker", action="append", default=[])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--live", help="the live page as the Artifact tool's read saved it")
    g.add_argument("--first", action="store_true", help="no page is published yet")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    docs = {}
    for spec in a.from_json:
        repo, sep, path = spec.partition("=")
        if not sep or "/" not in repo:
            ap.error(f"--from-json takes owner/name=FILE, not {spec!r}")
        docs[repo] = path
    by_repo = {}
    for e in load(a.prs) + load(a.notes):
        by_repo.setdefault(e["repo"], set()).add(str(e["pr"]))
    # a note's order holds only against a read of the PR its `after` names
    after = {(e["repo"], str(e["after"])) for e in load(a.notes) if e.get("after")}
    st = drafts.normalise(load(a.state))
    # a PR only a draft or an `after` names is read on its own; its failed read marks the
    # draft, or blocks the row that waits for it (mergeq.py), and never stops
    drafted = {(d.get("repo"), str(d.get("pr"))) for d in st["drafts"] if drafts.pr_bound(d)}
    alone = sorted({(r, n) for r, n in drafted | after if n not in by_repo.get(r, set())},
                   key=lambda x: (str(x[0]), x[1]))

    # read before build.py runs: --out may name the live page itself
    old = live_state(a.live) if a.live else {}
    work = os.path.dirname(os.path.abspath(a.state))
    rows = []
    for repo in sorted(by_repo):
        args = ["--repo", repo, "--owner", a.owner]
        for t in a.team:
            args += ["--team", t]
        if repo in docs:
            args += ["--from-json", docs[repo]]
        elif docs:
            sys.exit(f"refresh stopped: {repo} has no --from-json document, and with any "
                     "document no repository is read through gh; nothing was built")
        rows += json.loads(run("prdata.py", *args, *sorted(by_repo[repo], key=int)))
    unread = {}
    for repo, pr in alone:
        args = ["--repo", str(repo), "--owner", a.owner]
        for t in a.team:
            args += ["--team", t]
        if repo in docs:
            args += ["--from-json", docs[repo]]
        elif docs:
            unread[(repo, pr)] = f"no --from-json document for {repo}"
            continue
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "prdata.py"), *args, pr],
                           capture_output=True, text=True)
        if r.returncode != 0:
            last = (r.stderr.strip().splitlines() or [f"exit {r.returncode}"])[-1]
            unread[(repo, pr)] = last[:200]
            continue
        rows += json.loads(r.stdout)
    for d in st["drafts"]:
        why = unread.get((d.get("repo"), str(d.get("pr")))) if drafts.pr_bound(d) else None
        if why:
            d["prUnread"] = why
        else:
            d.pop("prUnread", None)
    with open(a.state, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
    for said, named in (("drafts kept with their PR unread: ", drafted),
                        ("rows blocked by an unread PR they come after: ", after)):
        lost = [f"{r}#{n} ({w})" for (r, n), w in sorted(unread.items(), key=lambda x: (str(x[0][0]), x[0][1]))
                if (r, n) in named]
        if lost:
            print(said + ", ".join(lost), file=sys.stderr)
    prdata = os.path.join(work, "prdata.json")
    with open(prdata, "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=1)

    mq = ["--state", a.state, "--notes", a.notes, "--prdata", prdata]
    for b in a.pending_blocker:
        mq += ["--pending-blocker", b]
    withheld = run("mergeq.py", *mq)
    run("prsteps.py", "--state", a.state, "--prs", a.prs, "--prdata", prdata)
    run("prune.py", "--state", a.state, "--prdata", prdata)
    run("sessions.py", "--ledger", a.sessions, "--state", a.state)
    if a.live:
        run("carry.py", "--live", a.live, "--state", a.state, "--sessions", a.sessions)
    run("build.py", "--state", a.state, "--template", os.path.join(HERE, "template.html"),
        "--out", a.out, "--sessions", a.sessions)

    new = load(a.state)
    print(f"page: {os.path.abspath(a.out)}")
    print(f"read: {len(rows)} PRs in {len(set(by_repo) | {r for r, _ in alone})} repositories"
          + (f", {', '.join(sorted(docs))} from JSON" if docs else ""))
    print(withheld, end="")
    for key in ("merge", "prs", "decisions", "drafts", "items", "sessions"):
        added, dropped = ids(new, key) - ids(old, key), ids(old, key) - ids(new, key)
        if added or dropped:
            print(f"{key}: +{sorted(added)} -{sorted(dropped)}")
    print("decisions open: " + str(sum(1 for d in new.get("decisions") or [] if d.get("status") == "open")))
    was = {f'{x.get("repo")}#{x.get("pr")}' for x in old.get("merge") or [] if x.get("ready")}
    now = {f'{x.get("repo")}#{x.get("pr")}' for x in new.get("merge") or [] if x.get("ready")}
    if now != was:
        print(f"ready to merge: {sorted(now)} (was {sorted(was)})")


if __name__ == "__main__":
    main()
