"""Build the work queue's page from one file, with one command.

    python3 -I refresh.py --snapshot snapshot.json (--live live.html | --first) --out index.html
    python3 -I refresh.py --snapshot snapshot.json --needs

`--live` is the live page, read to a file this turn; `--first` is for a conductor whose
ledger records no page. snapshot.example.json shows a snapshot, on made-up data.
Every key is written, [] or null where there is nothing, but `reads`, which a session
reading through `gh` leaves out:

    readAt           when this turn's sweep read the ledger and the forge, UTC; the page's
                     "Read ..." time, kept on a re-run of that turn. One over 30 minutes
                     old, or over 5 ahead, is refused
    owner            the owner's GitHub login
    teams            slugs whose membership the PR steps check beside the requested teams
    owner_merges     each repository whose PRs the ledger records, in the owner's own words,
                     that they merge without approval: said once, for every PR of it
    pendingBlockers  "REGEX=Text": a pending check matching REGEX waits on a person
    page             title, naming the workstream; session, this session's link; interactive
                     and readonlyReason, the row chosen; nextCheckin; and refresh: null, or
                     the standing clear item (ready, reason, session, prompt)
    prs              every open PR of a run in this ledger (prsteps.py's header); one
                     merged since the last build stays in it once, for its *Done recently* line
    mergeNotes       the owner's order and blockers (mergeq.py's header)
    sessions         a record per run and reviewer of the ledger (sessions.py's header)
    decisions        id, question, status, options (id, label, recommended, ruling, post,
                     exclusive) and what checks.py names; area, context, links and doneAt show on it
    drafts           drafts.py's header
    items            id and what; kind, urg, why, links and group show on it
    doneRecent       the *Done recently* lines, each text
    closed           ids the ledger shows finished: a draft posted, a decision acted on,
                     a session archived
    reads            by repository, the GitHub reads made without `gh` (prdata.py, JsonSource)

**The whole snapshot is checked before anything is read or built, and every problem is
printed at once** (snapshot.py); any of them stops the build. The snapshot is only read:
the steps work on copies in a temporary directory, removed at the end. `--needs` builds
nothing: it prints, per PR, the reads the snapshot's `reads` still lacks and the fields
wanted of each, and any other problem on stderr.

The PRs read are exactly the ones the build shows: each in `prs`, each the merge notes
name, `after` included, and each PR-bound draft's (drafts.py), bar a draft carry.py
brings back from the live page, which it names for the ledger. **A draft bound to no
PR, whatever its site, is never read from GitHub**, so no read of it stops the build. Repositories
are read through `gh api`, or, where the snapshot holds `reads`, as a session that may not
use `gh` writes, each from its document and never through `gh`: one missing for a PR in `prs` or the merge notes is a problem like any other.

**A PR that only a draft names is read on its own, and a failed read never stops
the build** (owner's ruling, 2026-11-27): the draft is kept, stamped `prUnread`
with the reason, which the page shows as a warning, and prune.py, finding no read
of its PR, never prunes it; one whose PR was read loses any earlier stamp. So is a PR that only a note's `after` names: unread, it blocks
the row that comes after it. The PRs the page lists itself still fail closed. Then,
over that one read: prdata.py -> mergeq.py -> prsteps.py -> sessions.py -> carry.py
(unless --first) -> prune.py -> build.py. Any step that fails stops the build, naming it,
and no page is written. What build.py alone refuses comes of the live page, a card it
brought back or an answer that no longer fits: put it right in the snapshot.

It prints the page's path, the state of each open PR the page lists, for the turn's
other outputs, each open PR the merge notes name and mergeq.py withheld
from the merge rows with its reason, each row whose mergeable state GitHub had not
computed, each draft prune.py dropped, whole, and what changed against the live page: the merge
rows, PR items, decisions, drafts, items and sessions added or dropped, and the merge
rows now Ready, and the open decisions it rendered (`decisions open: N`). carry.py's own
lines (what it carried back) pass through on stderr; each is read back into the ledger
before the next build. It makes no watch check and publishes nothing: choosing the
page's row (owner-channel, work-queue.md, *Which page*) and the publish stay the session's.
"""
import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("wq_snapshot", os.path.join(HERE, "snapshot.py"))
snapshot = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(snapshot)
drafts = snapshot.drafts


def run(step, *args):
    r = subprocess.run([sys.executable, "-I", os.path.join(HERE, step), *args],
                       stdout=subprocess.PIPE, text=True)
    if r.returncode != 0:
        sys.exit(f"refresh stopped at {step} (exit {r.returncode}); nothing was built")
    return r.stdout


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def live_state(path):
    """The live page's state block, or None where the file holds none."""
    try:
        with open(path, encoding="utf-8") as f:
            page = f.read()
        m = re.search(r'<script id="state" type="application/json">(.*?)</script>', page, re.S)
        return drafts.normalise(json.loads(m.group(1))) if m else None
    except (OSError, ValueError):
        return None


def ids(st, key):
    out = set()
    for x in st.get(key) or []:
        if isinstance(x, dict):
            out.add(str(x.get("id") or f'{x.get("repo")}#{x.get("pr")}'))
    return out


def read_prs(snap, put):
    """prdata.py's rows for every PR the page shows, and why each unread one is."""
    docs = snapshot.documents(snap)
    files = {r: put(f"reads-{i}", d) for i, (r, d) in enumerate(sorted((docs or {}).items()))}

    def args(repo):
        out = ["--repo", repo, "--owner", snap["owner"]]
        for t in snap["teams"]:
            out += ["--team", t]
        return out + (["--from-json", files[repo]] if repo in files else [])

    rows, unread = [], {}
    for repo, prs in sorted(snapshot.listed(snap).items()):
        rows += json.loads(run("prdata.py", *args(repo), *sorted(prs, key=int)))
    for repo, pr in snapshot.alone(snap):
        if docs is not None and repo not in docs:
            unread[(repo, pr)] = f"no document for {repo} in reads"
            continue
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "prdata.py"), *args(repo), pr],
                           capture_output=True, text=True)
        if r.returncode != 0:
            unread[(repo, pr)] = (r.stderr.strip().splitlines() or [f"exit {r.returncode}"])[-1][:200]
            continue
        rows += json.loads(r.stdout)
    for d in snapshot.objects(snap, "drafts"):
        if drafts.pr_bound(d) and not snapshot.names_pr(d):
            unread[(d.get("repo"), str(d.get("pr")))] = "its repo and pr name no PR"
    return rows, unread


def build(snap, a, old, work):
    def put(name, v):
        path = os.path.join(work, name + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(v, f, ensure_ascii=False, indent=1)
        return path

    rows, unread = read_prs(snap, put)
    read = {(r["repo"], r["pr"]) for r in rows}

    def stamp(ds):
        for d in ds:
            key = (d.get("repo"), str(d.get("pr")))
            d.pop("prUnread", None)
            if drafts.pr_bound(d) and key not in read:
                d["prUnread"] = unread.get(key, "only the live page holds this draft, so its PR was not read")
    st = snapshot.content(snap)
    own = {str(d.get("id")) for d in st["drafts"]}
    stamp(st["drafts"])
    drafted = {(d.get("repo"), str(d.get("pr"))) for d in st["drafts"] if drafts.pr_bound(d)}
    after = {(n["repo"], str(n["after"])) for n in snap["mergeNotes"] if n.get("after")}
    for said, named in (("drafts kept with their PR unread: ", drafted),
                        ("rows blocked by an unread PR they come after: ", after)):
        lost = [f"{r}#{n} ({w})" for (r, n), w in sorted(unread.items(), key=str) if (r, n) in named]
        if lost:
            print(said + ", ".join(lost), file=sys.stderr)

    # the owner's setting, said once per repository, on each of its PRs
    mine = {r.lower() for r in snap["owner_merges"]}
    flagged = {k: [dict(x, owner_merges=x["repo"].lower() in mine) for x in snap[k]] for k in ("prs", "mergeNotes")}
    state, prd, ledger = put("state", st), put("prdata", rows), put("sessions", snap["sessions"])
    blockers = [x for b in snap["pendingBlockers"] for x in ("--pending-blocker", b)]
    withheld = run("mergeq.py", "--state", state, "--notes", put("notes", flagged["mergeNotes"]),
                   "--prdata", prd, *blockers)
    run("prsteps.py", "--state", state, "--prs", put("prs", flagged["prs"]), "--prdata", prd)
    run("sessions.py", "--ledger", ledger, "--state", state)
    if a.live:
        run("carry.py", "--live", a.live, "--state", state, "--sessions", ledger)
        st = load(state)
        stamp(st["drafts"])
        put("state", st)
    before = load(state)["drafts"]
    # after carry.py: a tick saved on the live page is what prunes a posted draft, but never
    # one carry.py has just brought back, whose text only that page may hold
    run("prune.py", "--state", state, "--prdata", prd,
        *(f'--keep={d["id"]}' for d in load(state)["drafts"] if str(d["id"]) not in own))
    run("build.py", "--state", state, "--template", os.path.join(HERE, "template.html"),
        "--out", a.out, "--sessions", ledger)

    new = load(state)
    repos = set(snapshot.listed(snap)) | {r for r, _ in snapshot.alone(snap)}
    print(f"page: {os.path.abspath(a.out)}")
    print(f"read: {len(rows)} PRs in {len(repos)} repositories"
          + ("" if snapshot.documents(snap) is None else ", from the snapshot's reads"))
    shown = {(r["repo"], r["pr"]) for r in new["merge"]}
    for r in new["merge"]:
        waits = r["blockers"] + [{"threads": "open threads", "ci": f'CI {r["ci"]}'}[k] for k in r["auto"]]
        if (r["repo"], r["after"]) in shown:
            waits.append(f'after #{r["after"]}')
        print(f'{r["repo"]}#{r["pr"]} at {r["sha"]}: ' + ("Ready" if r["ready"] else "; ".join(waits)))
    for r in new["prs"]:
        nxt = next((s["label"] for s in r["steps"] if not s["done"]), "")
        print(f'{r["repo"]}#{r["pr"]}: next, {nxt} (waits on: {r["waitsOn"]})')
    print(withheld, end="")
    known = {str(c) for c in snap["closed"]}
    pruned = [str(i) for i in new["closed"] if str(i) not in known]
    if pruned:
        print("dropped, ticked posted and their PR merged or closed: " + ", ".join(pruned)
              + ". A tick is no proof of a post: read each at its site before the ledger closes it, "
              "and put one never posted back in the next snapshot, unticked. Each whole, since the "
              "ledger may only name it:")
        for d in before:
            if str(d["id"]) in pruned:
                print("  " + json.dumps(d, ensure_ascii=False))
    for key in ("merge", "prs", "decisions", "drafts", "items", "sessions"):
        added, dropped = ids(new, key) - ids(old, key), ids(old, key) - ids(new, key)
        if added or dropped:
            print(f"{key}: +{sorted(added)} -{sorted(dropped)}")
    print("decisions open: " + str(sum(1 for d in new.get("decisions") or [] if d.get("status") == "open")))
    was = {f'{x.get("repo")}#{x.get("pr")}' for x in old.get("merge") or [] if x.get("ready")}
    now = {f'{x.get("repo")}#{x.get("pr")}' for x in new.get("merge") or [] if x.get("ready")}
    if now != was:
        print(f"ready to merge: {sorted(now)} (was {sorted(was)})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", required=True, help="the one file a build takes (this script's header)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--live", help="the live page, read to a file")
    g.add_argument("--first", action="store_true", help="the ledger records no page yet")
    g.add_argument("--needs", action="store_true", help="print the GitHub reads still missing; build nothing")
    ap.add_argument("--out", help="where to write the page")
    a = ap.parse_args()
    if not a.needs and not a.out:
        ap.error("--out names the page to write")
    try:
        snap = load(a.snapshot)
    except (OSError, ValueError) as e:
        sys.exit(f"refused: the snapshot cannot be read: {e}")
    if a.needs and isinstance(snap, dict):
        print("\n".join(snapshot.needs(snap)))
        for p in snapshot.problems(snap, reads=False):
            print("also wrong: " + p, file=sys.stderr)
        return
    wrong = snapshot.problems(snap)
    # read before build.py runs: --out may name the live page itself
    old = live_state(a.live) if a.live else {}
    if old is None:
        wrong.append(f"{a.live} is no page of the queue: no state block in it")
    if wrong:
        sys.exit(f"refused: {len(wrong)} problem{'' if len(wrong) == 1 else 's'} in the snapshot; "
                 "nothing was read or built" + "".join("\n- " + p for p in wrong))
    with tempfile.TemporaryDirectory(prefix="work-queue-") as work:
        build(snap, a, old, work)


if __name__ == "__main__":
    main()
