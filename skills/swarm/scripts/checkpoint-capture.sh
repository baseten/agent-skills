#!/bin/sh
# checkpoint-capture.sh — ref-neutral parent-side capture of a live worker's
# uncommitted work, pushed to a recovery ref. The tested implementation of the
# capture sequence in SKILL.md (Checkpoint compliance). Run
# test-checkpoint-capture.sh after ANY edit to this file: every defect this
# sequence has ever had was found by executing it, none by reading it.
#
# Usage:
#   checkpoint-capture.sh <worktree> <issue-branch> <worker-head-sha> \
#                         <issue-owned-paths-file> [remote [recorded-capture]]
#
# [recorded-capture]: the commit this caller recorded pushing to the branch's
# fallback recovery ref (the second field of an earlier `pushed` line); only
# a fallback branch whose head is that commit is replaced.
#
# <issue-owned-paths-file>: one repo-relative path per line; both the paths
# staged into the capture and the allowlist the capture is validated against.
#
# Guarantees (SKILL.md allows no substitute for this script):
#   - moves NOTHING the worker holds: not its index (GIT_INDEX_FILE isolates a
#     scratch index), not its branches or HEAD (commit-tree attaches the commit
#     to no ref), not its worktree. A
#     push to the fallback branch does leave git's own remote-tracking ref for
#     it (refs/remotes/<remote>/checkpoints/...), which the worker does not
#     hold; pushing to a bare URL instead would avoid it at the cost of the
#     remote's own configuration, which is the proxy path the fallback is for;
#   - seeds the scratch index from the worker's head BEFORE overlaying paths,
#     so unlisted files are never recorded as deletions;
#   - validates the capture against its parent BEFORE pushing, and fails
#     closed: no construction or validation step can fail into the push;
#   - diff-tree runs alone (never piped), and grep's exit status is checked
#     explicitly, so a failed validator never reads as an empty match;
#   - pathnames are compared in raw form (diff-tree -z), never the C-quoted
#     line form, so non-ASCII/backslash names match the literal allowlist;
#   - pushes to exactly one ref per issue branch, replaced on each capture:
#     refs/checkpoints/<encoded>, or, where the remote refuses that push or
#     the branch already has it, the fallback branch
#     refs/heads/checkpoints/<encoded>. It reads the remote first (ls-remote)
#     and writes whichever of the two the branch already has, never the other
#     beside it, re-reading the hidden name after its push fails; it replaces a
#     fallback branch only when its head is the [recorded-capture] commit, and
#     every push is leased on the value it read. Both names present, or a
#     fallback branch at any other commit, pushes nothing. Prints the ref and
#     the commit it wrote on stdout as `pushed <ref> <commit>`;
#   - encodes the branch name into a single ref component, escaping % before /,
#     so the mapping is injective and no branch's ref can occupy a path
#     another branch's ref needs.
#
# Exit status: 0 = capture pushed (to either name) and contains at least one
# changed path;
# 3 = nothing to capture (empty allowlist or no staged difference — nothing
# pushed; the caller must re-check what it thought needed capturing rather
# than treat the work as secured); any other non-zero = a step failed,
# nothing pushed, existing ref untouched — an unreadable remote, both
# names present, and a fallback name held by a branch that is not a capture
# among them. Deliberately &&-chained rather
# than relying on `set -e`:
# errexit is not honoured inside a subshell in every host shell, and this
# logic must not depend on the host shell's state.
#
# Why (moved from swarm NOTES.md, Checkpoint compliance):
#
# Why validation precedes the push: commit-tree writes the commit locally, so
# the check needs no remote at all — and once the ref is single and force-
# updated, publishing first would let a malformed capture destroy the last
# known-good snapshot, discarding both the current work and the thing the
# mechanism exists to protect. Validating first costs nothing and removes that
# window entirely; a temporary ref promoted after validation would achieve the
# same and is only worth reaching for where a check genuinely needs the
# remote, which this one does not.
#
# Why one ref per branch, force-replaced: a ref-neutral capture leaves the
# worktree untouched, so a worker that stays dirty is captured again on the
# next supervision cycle, and a commit-keyed ref name would accumulate
# siblings. Siblings have no safe ender: reconciling the newest does not make
# an older one an ancestor of the branch head, so an ancestor test never
# retires it, and merging every sibling invites conflicts wherever a later
# snapshot supersets an earlier one. Replacement is safe for a reason specific
# to how these commits are built — every capture is seeded from the worker's
# head and overlays the same issue-owned path list, so a later capture carries
# the earlier one's content except where the worker itself changed it.
#
# Why a branch fallback, and why on any failure of the first push: a session
# proxy that governs git pushes may refuse every ref outside refs/heads/ (one
# answered refs/checkpoints/* with HTTP 403 while accepting a branch), and
# without a fallback the capture is lost at the moment it is needed. Telling a
# refusal from a network failure would mean parsing transport-specific stderr;
# trying the fallback on any failure costs one more push in the network case,
# which usually fails too and exits non-zero; where it succeeds, the branch
# keeps the fallback from then on (below). The fallback keeps the same encoded
# single component, so it inherits the injectivity argument below; it lives
# under refs/heads/checkpoints/, so a real branch named `checkpoints` on the
# remote blocks it (the push fails, and the script exits non-zero).
#
# Why the remote is read before the forced write: falling back on any failure
# means a transient failure on a remote that accepts hidden refs also lands a
# fallback branch, and the next capture's hidden push then succeeds beside it
# — two refs for one branch, the sibling case above. And the fallback name is
# in the ordinary branch namespace, so a plain --force would replace whatever
# branch already holds it, orphaning its commit. So the branch keeps whichever
# name it already has, the hidden name is re-read before a fallback is first
# written (a push can fail after the remote accepted it), a fallback is
# replaced only when its head is the commit the caller recorded writing —
# known by that id, never by its shape, which a person's branch off the issue
# branch can share and a rebased branch can lose — and each push is leased on
# what was read; anything else fails closed, since a capture that pushes
# nothing is reported, while one that destroys a branch is not recoverable
# from here. refs/checkpoints/ is this mechanism's own namespace, so the
# hidden ref is replaced on the lease alone, as before.
#
# Why the branch name is encoded rather than nested or suffixed: a ref cannot
# exist where another ref needs a directory, so any scheme that keeps the
# branch's slashes creates a collision between prefix-related branches
# (feature/foo blocks the directory feature/foo/bar needs — git rejects the
# push outright, so the worker cannot be checkpointed at all). A fixed
# trailing component only moves the collision to branches whose names contain
# that component. Encoding % before / keeps the mapping injective —
# feature/foo → feature%2Ffoo while the equally legal branch feature%2Ffoo →
# feature%252Ffoo — and keeps the ref readable for the person reading these
# during recovery, which a hash would not.

WORKTREE=$1
BRANCH=$2
WORKER_HEAD=$3
PATHS_FILE=$4
REMOTE=${5:-origin}
RECORDED=${6:-}

[ -n "$WORKTREE" ] && [ -n "$BRANCH" ] && [ -n "$WORKER_HEAD" ] && [ -n "$PATHS_FILE" ] || {
  echo "usage: checkpoint-capture.sh <worktree> <issue-branch> <worker-head-sha> <issue-owned-paths-file> [remote [recorded-capture]]" >&2
  exit 2
}

# The allowlist must be readable before anything else runs — an unreadable
# allowlist must abort, never read as an empty list.
[ -r "$PATHS_FILE" ] || { echo "checkpoint-capture: allowlist not readable: $PATHS_FILE" >&2; exit 1; }

IDX=$(mktemp) || exit 1
rm -f "$IDX"

fail() { rm -f "$IDX"; exit 1; }

# Encode % before / so the mapping is reversible and injective:
# feature/foo -> feature%2Ffoo ; feature%2Ffoo -> feature%252Ffoo.
ref=$(printf %s "$BRANCH" | sed 's/%/%25/g; s|/|%2F|g') || fail

# Seed from the worker's head FIRST: a scratch index starts empty, and adding
# a path list into an empty index records every other file as a deletion.
GIT_INDEX_FILE=$IDX git -C "$WORKTREE" read-tree "$WORKER_HEAD" || fail

# Overlay only the issue-owned paths — every add runs under the scratch index
# and never touches the worker's own. A path that fails to add (stale, gone)
# aborts before anything is pushed.
# `|| [ -n "$p" ]` keeps a final line with no trailing newline: read returns
# non-zero at EOF even when it filled $p, and dropping that entry would stage
# nothing for a single-path file — a no-op checkpoint pushed successfully,
# licensing an archive that destroys the only copy of the work.
while IFS= read -r p || [ -n "$p" ]; do
  [ -n "$p" ] || continue
  GIT_INDEX_FILE=$IDX git -C "$WORKTREE" --literal-pathspecs add -- "$p" || fail
done < "$PATHS_FILE"

tree=$(GIT_INDEX_FILE=$IDX git -C "$WORKTREE" write-tree) || fail
[ -n "$tree" ] || fail
# commit-tree reads the author/committer identity from the environment and
# config, and fails without one. A container with git unconfigured would
# therefore lose the capture at exactly the moment work needs rescuing, so
# supply a fallback rather than failing — never overriding an identity that is
# already set, since a real one is more useful on the ref than a synthetic one.
# Fill in only the components git cannot resolve. `git var` fails when the
# identity is incomplete, so a config with user.name but no user.email would
# otherwise have its real name replaced along with the missing address.
fill_ident() { # $1 = AUTHOR|COMMITTER
  eval "have_name=\${GIT_${1}_NAME:-}"
  eval "have_email=\${GIT_${1}_EMAIL:-}"
  if [ -z "$have_name" ]; then
    have_name=$(git -C "$WORKTREE" config --get user.name 2>/dev/null) || have_name=
    [ -n "$have_name" ] || have_name=backlog-orchestrator
  fi
  if [ -z "$have_email" ]; then
    have_email=$(git -C "$WORKTREE" config --get user.email 2>/dev/null) || have_email=
    [ -n "$have_email" ] || have_email=backlog-orchestrator@invalid
  fi
  eval "GIT_${1}_NAME=\$have_name; export GIT_${1}_NAME"
  eval "GIT_${1}_EMAIL=\$have_email; export GIT_${1}_EMAIL"
}
git -C "$WORKTREE" var GIT_COMMITTER_IDENT >/dev/null 2>&1 || fill_ident COMMITTER
git -C "$WORKTREE" var GIT_AUTHOR_IDENT >/dev/null 2>&1 || fill_ident AUTHOR

commit=$(git -C "$WORKTREE" commit-tree "$tree" -p "$WORKER_HEAD" \
    -m "wip: parent checkpoint capture") || fail
[ -n "$commit" ] || fail

# Validate BEFORE pushing, and fail closed.
# diff-tree runs alone, never piped: in a pipeline only the last command's
# status survives, and a failed diff-tree would read as an empty match.
# -z (NUL-terminated) emits raw pathnames: the default line mode C-quotes
# non-ASCII/backslash names ("caf\303\251.txt"), which would never match the
# literal allowlist and abort every capture containing such a file. The
# output goes to a file, not a pipe, so diff-tree's own status still gates
# the push; tr then converts NUL to newline in a separate, status-checked step
# (a pathname containing a newline is unrepresentable in the line-based
# allowlist anyway, and the unexpected-path check fails closed on it).
git -C "$WORKTREE" diff-tree -r -z --name-only --no-commit-id \
    "$WORKER_HEAD" "$commit" > "$IDX.paths" || { rm -f "$IDX.paths"; fail; }
changed=$(tr '\0' '\n' < "$IDX.paths") || { rm -f "$IDX.paths"; fail; }
rm -f "$IDX.paths"

# grep: 1 = no unexpected paths (the pass case); 2 = grep itself failed,
# which must abort rather than read as empty.
unexpected=$(printf %s "$changed" | grep -vxF -f "$PATHS_FILE")
rc=$?
[ "$rc" -le 1 ] || fail
[ -z "$unexpected" ] || { echo "checkpoint-capture: capture touches unlisted paths:" >&2; printf '%s\n' "$unexpected" >&2; fail; }

# A capture that changed nothing must not read as a successful checkpoint:
# an empty allowlist, or listed paths with no staged difference, would push a
# no-op commit and exit 0 — and a caller reading that as "work secured" may
# archive the worker while its dirty files remain only in the destroyed
# worktree. Exit 3 (distinct from validation failure) so the caller re-checks
# what it thought needed capturing instead of proceeding.
[ -n "$changed" ] || {
  echo "checkpoint-capture: no changes captured (empty allowlist, or no staged difference on the listed paths); nothing pushed" >&2
  rm -f "$IDX"; exit 3
}

# Read which recovery ref the branch already has BEFORE any forced write.
# ls-remote runs alone, into a file, so its own status gates the push; a
# remote that cannot be read is a failed capture, never an empty listing.
hidden="refs/checkpoints/$ref"
fallback="refs/heads/checkpoints/$ref"
read_remote() { # sets hidden_at and fallback_at ("" = absent)
  git -C "$WORKTREE" ls-remote "$REMOTE" "$hidden" "$fallback" > "$IDX.remote" \
    || { rm -f "$IDX.remote"; echo "checkpoint-capture: cannot read $REMOTE; nothing pushed" >&2; return 1; }
  # ls-remote patterns match a ref's tail, so take exact names only.
  hidden_at=$(awk -v r="$hidden" '$2 == r { print $1 }' "$IDX.remote") \
    && fallback_at=$(awk -v r="$fallback" '$2 == r { print $1 }' "$IDX.remote") \
    || { rm -f "$IDX.remote"; return 1; }
  rm -f "$IDX.remote"
}
read_remote || fail

# Each push is leased on the value just read (empty = must not exist), so a
# ref that moved or appeared since is never overwritten.
push_to() { # $1 = target, $2 = value seen there ("" = absent)
  git -C "$WORKTREE" push --force-with-lease="$1:$2" "$REMOTE" "$commit:$1"
}
pushed() { rm -f "$IDX"; echo "pushed $1 $commit"; exit 0; }

if [ -n "$hidden_at" ] && [ -n "$fallback_at" ]; then
  # Two recovery refs for one branch: neither is replaced, since either may
  # hold the only copy of something the other lacks.
  echo "checkpoint-capture: both $hidden and $fallback exist; nothing pushed" >&2
  fail
elif [ -n "$hidden_at" ]; then
  # The branch's ref is the hidden one: never add a fallback beside it.
  push_to "$hidden" "$hidden_at" && pushed "$hidden"
  echo "checkpoint-capture: push to $hidden failed" >&2
  fail
elif [ -n "$fallback_at" ]; then
  # The branch's ref is the fallback: never add a hidden ref beside it. The
  # name is in the ordinary branch namespace, so it is replaced only when its
  # head is the capture the caller recorded writing there — known by that
  # id, never by its shape or content.
  [ -n "$RECORDED" ] && [ "$fallback_at" = "$RECORDED" ] || {
    echo "checkpoint-capture: $fallback exists at $fallback_at, not a capture this caller recorded; nothing pushed" >&2
    fail
  }
  push_to "$fallback" "$fallback_at" && pushed "$fallback"
  echo "checkpoint-capture: push to $fallback failed" >&2
  fail
fi

# Neither exists: the hidden ref, and where the remote refuses it, the
# fallback branch. The capture is already validated, so either target
# receives the same commit.
push_to "$hidden" "" && pushed "$hidden"
echo "checkpoint-capture: push to $hidden failed" >&2
# A push can fail after the remote accepted it (a dropped connection), so
# read the hidden name again before writing the other: present with this
# capture, it landed; present with anything else, write nothing more.
read_remote || fail
[ "$hidden_at" = "$commit" ] && pushed "$hidden"
[ -z "$hidden_at" ] && [ -z "$fallback_at" ] || {
  echo "checkpoint-capture: a recovery ref for $BRANCH appeared during the capture; nothing more pushed" >&2
  fail
}
push_to "$fallback" "" && pushed "$fallback"
echo "checkpoint-capture: push to $fallback failed" >&2
fail
