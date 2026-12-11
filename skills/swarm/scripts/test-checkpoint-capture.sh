#!/bin/sh
# test-checkpoint-capture.sh — executes checkpoint-capture.sh against scratch
# repositories. Run after ANY edit to checkpoint-capture.sh; reading it and
# agreeing is not verification (every defect the sequence has had was found by
# executing it). Exits 0 with "ALL PASS" only when every case passes.

set -u

# The harness passes an identity per command for its own commits, but
# checkpoint-capture.sh builds its commit with `git commit-tree`, which reads
# the ambient identity and fails without one. Export it here so the suite is
# hermetic: without this it passes on any developer machine with a configured
# git and fails 6 of 9 on a clean one — which is how CI found this.
GIT_AUTHOR_NAME=checkpoint-test
GIT_AUTHOR_EMAIL=checkpoint-test@invalid
GIT_COMMITTER_NAME=checkpoint-test
GIT_COMMITTER_EMAIL=checkpoint-test@invalid
export GIT_AUTHOR_NAME GIT_AUTHOR_EMAIL GIT_COMMITTER_NAME GIT_COMMITTER_EMAIL

SCRIPT=$(cd "$(dirname "$0")" && pwd)/checkpoint-capture.sh
TMP=$(mktemp -d) || exit 1
trap 'rm -rf "$TMP"' EXIT
PASS=0; FAILED=0

report() { # $1 name, $2 ok(0/1)
  if [ "$2" -eq 0 ]; then PASS=$((PASS+1)); echo "PASS: $1"
  else FAILED=$((FAILED+1)); echo "FAIL: $1"; fi
}

# Build a scratch remote + worker clone with one committed file and dirty edits.
# Sets globals: d (case dir) and HEAD_SHA (worker head).
# $1 = case dir name, $2 = branch name
setup() {
  d=$TMP/$1
  git init -q --bare "$d/remote.git"
  git init -q "$d/wt"
  git -C "$d/wt" -c user.email=t@t -c user.name=t commit -q --allow-empty -m base
  echo one > "$d/wt/owned.txt"
  git -C "$d/wt" add owned.txt
  git -C "$d/wt" -c user.email=t@t -c user.name=t commit -q -m owned
  git -C "$d/wt" branch -M "$2"
  git -C "$d/wt" remote add origin "$d/remote.git"
  git -C "$d/wt" push -q origin "$2"
  HEAD_SHA=$(git -C "$d/wt" rev-parse HEAD)
  # dirty state: an owned edit and an unrelated (non-allowlisted) edit
  echo two >> "$d/wt/owned.txt"
  echo stray > "$d/wt/stray.txt"
  printf 'owned.txt\n' > "$d/paths"
}

enc() { printf %s "$1" | sed 's/%/%25/g; s|/|%2F|g'; }

# --- case 1: clean capture ---------------------------------------------------
setup case1 feat/one; ok=1
if "$SCRIPT" "$d/wt" feat/one "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  ref="refs/checkpoints/$(enc feat/one)"
  cap=$(git -C "$d/remote.git" rev-parse "$ref" 2>/dev/null)
  headnow=$(git -C "$d/wt" rev-parse HEAD)
  dirty=$(git -C "$d/wt" status --porcelain)
  files=$(git -C "$d/wt" diff-tree -r --name-only --no-commit-id "$HEAD_SHA" "$cap")
  # ref written; HEAD unmoved; worktree still dirty; capture touches only owned.txt
  [ -n "$cap" ] && [ "$headnow" = "$HEAD_SHA" ] && [ -n "$dirty" ] && [ "$files" = "owned.txt" ] && ok=0
fi
report "clean capture: ref written, HEAD unmoved, worktree dirty, only owned paths" $ok

# --- case 2: unreadable/missing allowlist aborts before push ------------------
setup case2 feat/two; ok=1
if ! "$SCRIPT" "$d/wt" feat/two "$HEAD_SHA" "$d/absent-paths" >/dev/null 2>&1; then
  git -C "$d/remote.git" rev-parse "refs/checkpoints/$(enc feat/two)" >/dev/null 2>&1 || ok=0
fi
report "missing allowlist: non-zero exit, no ref pushed" $ok

# --- case 3: stale path in allowlist aborts before push -----------------------
setup case3 feat/three; ok=1
printf 'owned.txt\nno-such-file.txt\n' > "$d/paths"
if ! "$SCRIPT" "$d/wt" feat/three "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  git -C "$d/remote.git" rev-parse "refs/checkpoints/$(enc feat/three)" >/dev/null 2>&1 || ok=0
fi
report "stale allowlisted path: git add fails, no ref pushed" $ok

# --- case 4: recapture replaces the single per-branch ref ---------------------
setup case4 feat/four; ok=1
if "$SCRIPT" "$d/wt" feat/four "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  ref="refs/checkpoints/$(enc feat/four)"
  first=$(git -C "$d/remote.git" rev-parse "$ref")
  echo three >> "$d/wt/owned.txt"
  if "$SCRIPT" "$d/wt" feat/four "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
    second=$(git -C "$d/remote.git" rev-parse "$ref")
    count=$(git -C "$d/remote.git" for-each-ref 'refs/checkpoints/**' | wc -l)
    [ "$first" != "$second" ] && [ "$count" -eq 1 ] && ok=0
  fi
fi
report "recapture: one ref per branch, force-replaced" $ok

# --- case 5: ref encoding is injective (feature/foo vs feature%2Ffoo) ----------
a=$(enc 'feature/foo'); b=$(enc 'feature%2Ffoo'); ok=1
[ "$a" = 'feature%2Ffoo' ] && [ "$b" = 'feature%252Ffoo' ] && [ "$a" != "$b" ] && ok=0
report "encoding: % escaped before /, mapping injective" $ok

# --- case 6: prefix-related branches cannot collide (no nested ref paths) -----
setup case6 feature/foo; ok=1
if "$SCRIPT" "$d/wt" feature/foo "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  # a capture for prefix-related branch feature/foo/bar against the same remote
  # (the branch need not exist locally — only the ref name is derived from it;
  # note refs/heads/feature/foo would itself block refs/heads/feature/foo/bar,
  # which is exactly the collision the encoding removes for checkpoint refs)
  echo more >> "$d/wt/owned.txt"
  if "$SCRIPT" "$d/wt" feature/foo/bar "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
    n=$(git -C "$d/remote.git" for-each-ref 'refs/checkpoints/**' | wc -l)
    [ "$n" -eq 2 ] && ok=0
  fi
fi
report "prefix-related branches: both refs coexist (no directory collision)" $ok

# --- case 9: no-op capture refused (empty allowlist / no staged difference) ---
setup case9 feat/nine; ok=1
: > "$d/paths"   # empty allowlist
"$SCRIPT" "$d/wt" feat/nine "$HEAD_SHA" "$d/paths" >/dev/null 2>&1
rc=$?
noref=1; git -C "$d/remote.git" rev-parse "refs/checkpoints/$(enc feat/nine)" >/dev/null 2>&1 && noref=0
if [ "$rc" -eq 3 ] && [ "$noref" -eq 1 ]; then
  # also: a listed path with no staged difference must refuse the same way
  printf 'owned.txt\n' > "$d/paths"
  git -C "$d/wt" checkout -q -- owned.txt   # discard the dirty edit
  "$SCRIPT" "$d/wt" feat/nine "$HEAD_SHA" "$d/paths" >/dev/null 2>&1
  rc2=$?
  noref2=1; git -C "$d/remote.git" rev-parse "refs/checkpoints/$(enc feat/nine)" >/dev/null 2>&1 && noref2=0
  [ "$rc2" -eq 3 ] && [ "$noref2" -eq 1 ] && ok=0
fi
report "no-op capture refused: exit 3, nothing pushed (empty allowlist and no-diff path)" $ok

# --- case 7b (runs first): allowlist without trailing newline still stages ----
setup case7b feat/noeol; ok=1
printf 'owned.txt' > "$d/paths"   # deliberately no trailing newline
if "$SCRIPT" "$d/wt" feat/noeol "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  cap=$(git -C "$d/remote.git" rev-parse "refs/checkpoints/$(enc feat/noeol)" 2>/dev/null)
  files=$(git -C "$d/wt" diff-tree -r --name-only --no-commit-id "$HEAD_SHA" "$cap" 2>/dev/null)
  # the capture must actually contain the edit, not be a no-op commit
  [ -n "$cap" ] && [ "$files" = "owned.txt" ] && ok=0
fi
report "unterminated final allowlist line: entry staged, capture not a no-op" $ok

# --- case 7: non-ASCII pathname captures (raw vs C-quoted comparison) ---------
setup case7 feat/seven; ok=1
printf 'body\n' > "$d/wt/café.txt"
git -C "$d/wt" add café.txt
git -C "$d/wt" -c user.email=t@t -c user.name=t commit -q -m utf8
git -C "$d/wt" push -q origin feat/seven
HEAD_SHA=$(git -C "$d/wt" rev-parse HEAD)
printf 'more\n' >> "$d/wt/café.txt"
printf 'café.txt\n' > "$d/paths"
if "$SCRIPT" "$d/wt" feat/seven "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  cap=$(git -C "$d/remote.git" rev-parse "refs/checkpoints/$(enc feat/seven)" 2>/dev/null)
  [ -n "$cap" ] && ok=0
fi
report "non-ASCII pathname: capture succeeds (raw comparison, not C-quoted)" $ok

# --- case 8: no ambient git identity (the container-with-unconfigured-git case)
# The exports at the top of this file are stripped for this one invocation, and
# HOME is pointed at an empty directory so no global config is found either.
setup case8 feat/eight; ok=1
mkdir -p "$d/nohome"
if env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL \
       -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL \
       HOME="$d/nohome" XDG_CONFIG_HOME="$d/nohome" \
       "$SCRIPT" "$d/wt" feat/eight "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  cap=$(git -C "$d/remote.git" rev-parse "refs/checkpoints/$(enc feat/eight)" 2>/dev/null)
  files=$(git -C "$d/wt" diff-tree -r --name-only --no-commit-id "$HEAD_SHA" "$cap")
  # capture still lands, and still only the owned path
  [ -n "$cap" ] && [ "$files" = "owned.txt" ] && ok=0
fi
report "no ambient git identity: capture still lands (fallback committer)" $ok

# --- case 10: partial identity — a configured name, no email ------------------
# The real name must survive; only the missing address is synthesised.
setup case_ident feat/ident; ok=1
mkdir -p "$d/nohome_ident"
git -C "$d/wt" config user.name "Real Name"
git -C "$d/wt" config --unset user.email 2>/dev/null || :
# Without this git may invent user@hostname and succeed, so whether the
# fallback fires at all would depend on whether the host's name resolves —
# which is why this case passed locally and failed on a CI runner.
# useConfigOnly forbids the guess, making the missing-email condition the same
# everywhere.
git -C "$d/wt" config user.useConfigOnly true
if env -u GIT_AUTHOR_NAME -u GIT_AUTHOR_EMAIL \
       -u GIT_COMMITTER_NAME -u GIT_COMMITTER_EMAIL \
       HOME="$d/nohome_ident" XDG_CONFIG_HOME="$d/nohome_ident" \
       "$SCRIPT" "$d/wt" feat/ident "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  cap=$(git -C "$d/remote.git" rev-parse "refs/checkpoints/$(enc feat/ident)" 2>/dev/null)
  who=$(git -C "$d/remote.git" show -s --format='%cn|%ce' "$cap" 2>/dev/null)
  # capture lands, configured name kept, only the address falls back
  [ -n "$cap" ] && [ "$who" = "Real Name|backlog-orchestrator@invalid" ] && ok=0
fi
report "partial identity: configured name kept, missing email filled" $ok

# A remote that refuses some refs, the way a session proxy governing git pushes
# does: a pre-receive hook rejecting every ref matching the prefix in $2.
# $1 = bare remote path, $2 = refused ref prefix ('refs/' refuses everything)
refuse() {
  cat > "$1/hooks/pre-receive" <<HOOK
#!/bin/sh
while read -r old new ref; do
  case "\$ref" in "$2"*) echo "refused: \$ref" >&2; exit 1 ;; esac
done
exit 0
HOOK
  chmod +x "$1/hooks/pre-receive"
}

# --- case 11: hidden ref refused → capture lands on the fallback branch ------
setup case11 feat/eleven; ok=1
refuse "$d/remote.git" refs/checkpoints/
out=$("$SCRIPT" "$d/wt" feat/eleven "$HEAD_SHA" "$d/paths" 2>/dev/null); rc=$?
fb="refs/heads/checkpoints/$(enc feat/eleven)"
if [ "$rc" -eq 0 ]; then
  cap=$(git -C "$d/remote.git" rev-parse "$fb" 2>/dev/null)
  hidden=$(git -C "$d/remote.git" for-each-ref 'refs/checkpoints/**' | wc -l)
  files=$(git -C "$d/wt" diff-tree -r --name-only --no-commit-id "$HEAD_SHA" "$cap" 2>/dev/null)
  headnow=$(git -C "$d/wt" rev-parse HEAD)
  # fallback written with only the owned path, hidden ref absent, HEAD unmoved,
  # and the ref written is named on stdout
  [ -n "$cap" ] && [ "$hidden" -eq 0 ] && [ "$files" = "owned.txt" ] \
    && [ "$headnow" = "$HEAD_SHA" ] && [ "$out" = "pushed $fb $cap" ] && ok=0
fi
report "hidden ref refused: capture lands on checkpoints/<encoded> branch, ref and commit on stdout" $ok

# --- case 12: recapture under refusal replaces the one fallback branch -------
ok=1
first=$(git -C "$d/remote.git" rev-parse "$fb" 2>/dev/null)
echo three >> "$d/wt/owned.txt"
if "$SCRIPT" "$d/wt" feat/eleven "$HEAD_SHA" "$d/paths" origin "$first" >/dev/null 2>&1; then
  second=$(git -C "$d/remote.git" rev-parse "$fb")
  n=$(git -C "$d/remote.git" for-each-ref 'refs/heads/checkpoints/**' | wc -l)
  [ -n "$first" ] && [ "$first" != "$second" ] && [ "$n" -eq 1 ] && ok=0
fi
report "recapture under refusal, recorded commit given: one fallback branch, replaced" $ok

# --- case 13: both refused → non-zero exit, nothing written ------------------
setup case13 feat/thirteen; ok=1
refuse "$d/remote.git" refs/
if ! "$SCRIPT" "$d/wt" feat/thirteen "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  n=$(git -C "$d/remote.git" for-each-ref 'refs/checkpoints/**' 'refs/heads/checkpoints/**' | wc -l)
  [ "$n" -eq 0 ] && ok=0
fi
report "every push refused: non-zero exit, no ref written" $ok

# --- case 14: hidden ref accepted → no fallback branch is created ------------
setup case14 feat/fourteen; ok=1
out=$("$SCRIPT" "$d/wt" feat/fourteen "$HEAD_SHA" "$d/paths" 2>/dev/null)
n=$(git -C "$d/remote.git" for-each-ref 'refs/heads/checkpoints/**' | wc -l)
hid="refs/checkpoints/$(enc feat/fourteen)"
[ "$out" = "pushed $hid $(git -C "$d/remote.git" rev-parse "$hid" 2>/dev/null)" ] && [ "$n" -eq 0 ] && ok=0
report "hidden ref accepted: no fallback branch created" $ok

# --- case 15: fallback name held by an unrelated branch → refused, untouched --
# The remote refuses hidden refs, and an ordinary branch already sits at the
# fallback name with history of its own. A forced write would orphan its
# commit; the script must push nothing and leave it where it was.
setup case15 feat/fifteen; ok=1
refuse "$d/remote.git" refs/checkpoints/
fb="refs/heads/checkpoints/$(enc feat/fifteen)"
git init -q "$d/other"
git -C "$d/other" -c user.email=t@t -c user.name=t commit -q --allow-empty -m other-root
git -C "$d/other" -c user.email=t@t -c user.name=t commit -q --allow-empty -m other-work
git -C "$d/other" push -q "$d/remote.git" "HEAD:$fb"
before=$(git -C "$d/remote.git" rev-parse "$fb")
if ! "$SCRIPT" "$d/wt" feat/fifteen "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  after=$(git -C "$d/remote.git" rev-parse "$fb")
  hidden=$(git -C "$d/remote.git" for-each-ref 'refs/checkpoints/**' | wc -l)
  [ "$before" = "$after" ] && [ "$hidden" -eq 0 ] && ok=0
fi
report "fallback name held by an unrelated branch: non-zero exit, branch untouched" $ok

# --- case 16: one commit off the issue branch, no recorded id → refused -----
# A person's branch can have exactly a capture's shape; only the recorded
# commit makes it the caller's to replace.
setup case16 feat/sixteen; ok=1
refuse "$d/remote.git" refs/checkpoints/
fb="refs/heads/checkpoints/$(enc feat/sixteen)"
c1=$(git -C "$d/wt" -c user.email=t@t -c user.name=t commit-tree -p "$HEAD_SHA" -m x "$HEAD_SHA^{tree}")
git -C "$d/wt" push -q origin "$c1:$fb"
if ! "$SCRIPT" "$d/wt" feat/sixteen "$HEAD_SHA" "$d/paths" >/dev/null 2>&1 \
   && ! "$SCRIPT" "$d/wt" feat/sixteen "$HEAD_SHA" "$d/paths" origin "$HEAD_SHA" >/dev/null 2>&1; then
  [ "$(git -C "$d/remote.git" rev-parse "$fb")" = "$c1" ] && ok=0
fi
report "capture-shaped fallback with no or a wrong recorded commit: refused, untouched" $ok

# --- case 17: hidden push fails once, transiently → still one ref per branch --
# A remote that accepts hidden refs but fails the first hidden push. The first
# capture lands on the fallback branch; the second must keep to it rather than
# adding the hidden ref beside it.
setup case17 feat/seventeen; ok=1
cat > "$d/remote.git/hooks/pre-receive" <<HOOK
#!/bin/sh
while read -r old new ref; do
  case "\$ref" in refs/checkpoints/*)
    if [ ! -e "$d/failed-once" ]; then : > "$d/failed-once"; echo "transient" >&2; exit 1; fi ;;
  esac
done
exit 0
HOOK
chmod +x "$d/remote.git/hooks/pre-receive"
fb="refs/heads/checkpoints/$(enc feat/seventeen)"
out1=$("$SCRIPT" "$d/wt" feat/seventeen "$HEAD_SHA" "$d/paths" 2>/dev/null)
first=$(git -C "$d/remote.git" rev-parse "$fb" 2>/dev/null)
echo three >> "$d/wt/owned.txt"
out2=$("$SCRIPT" "$d/wt" feat/seventeen "$HEAD_SHA" "$d/paths" origin "$first" 2>/dev/null); rc=$?
second=$(git -C "$d/remote.git" rev-parse "$fb" 2>/dev/null)
hidden=$(git -C "$d/remote.git" for-each-ref 'refs/checkpoints/**' | wc -l)
[ "$out1" = "pushed $fb $first" ] && [ "$rc" -eq 0 ] && [ "$out2" = "pushed $fb $second" ] \
  && [ -n "$first" ] && [ "$first" != "$second" ] && [ "$hidden" -eq 0 ] && ok=0
report "transient hidden-push failure: later captures keep to the fallback, no second ref" $ok

# --- case 18: hidden ref exists, then refused → no fallback added beside it ---
setup case18 feat/eighteen; ok=1
"$SCRIPT" "$d/wt" feat/eighteen "$HEAD_SHA" "$d/paths" >/dev/null 2>&1
hid="refs/checkpoints/$(enc feat/eighteen)"
first=$(git -C "$d/remote.git" rev-parse "$hid" 2>/dev/null)
refuse "$d/remote.git" refs/checkpoints/
echo three >> "$d/wt/owned.txt"
if [ -n "$first" ] && ! "$SCRIPT" "$d/wt" feat/eighteen "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  n=$(git -C "$d/remote.git" for-each-ref 'refs/heads/checkpoints/**' | wc -l)
  [ "$n" -eq 0 ] && [ "$(git -C "$d/remote.git" rev-parse "$hid")" = "$first" ] && ok=0
fi
report "hidden ref present but now refused: non-zero exit, no fallback beside it" $ok

# --- case 19: both names already present → nothing pushed, both untouched ---
setup case19 feat/nineteen; ok=1
"$SCRIPT" "$d/wt" feat/nineteen "$HEAD_SHA" "$d/paths" >/dev/null 2>&1
hid="refs/checkpoints/$(enc feat/nineteen)"; fb="refs/heads/checkpoints/$(enc feat/nineteen)"
h1=$(git -C "$d/remote.git" rev-parse "$hid" 2>/dev/null)
git -C "$d/wt" push -q origin "$h1:$fb"
echo three >> "$d/wt/owned.txt"
if [ -n "$h1" ] && ! "$SCRIPT" "$d/wt" feat/nineteen "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  [ "$(git -C "$d/remote.git" rev-parse "$hid")" = "$h1" ] \
    && [ "$(git -C "$d/remote.git" rev-parse "$fb")" = "$h1" ] && ok=0
fi
report "both recovery refs present: non-zero exit, neither replaced" $ok

# --- case 20: unreadable remote → non-zero exit before any push --------------
setup case20 feat/twenty; ok=1
if ! "$SCRIPT" "$d/wt" feat/twenty "$HEAD_SHA" "$d/paths" "$d/no-such-remote.git" >/dev/null 2>&1; then
  n=$(git -C "$d/remote.git" for-each-ref 'refs/checkpoints/**' 'refs/heads/checkpoints/**' | wc -l)
  [ "$n" -eq 0 ] && ok=0
fi
report "unreadable remote: non-zero exit, nothing written" $ok

# --- case 21: the capture moves no ref the worker holds ----------------------
# No FETCH_HEAD, and no ref changes but the remote-tracking ref git itself
# records for a pushed branch (refs/remotes/origin/checkpoints/*), which the
# worker does not hold.
setup case21 feat/twentyone; ok=1
refuse "$d/remote.git" refs/checkpoints/
"$SCRIPT" "$d/wt" feat/twentyone "$HEAD_SHA" "$d/paths" >/dev/null 2>&1
held() { git -C "$d/wt" for-each-ref | grep -v 'refs/remotes/origin/checkpoints/'; git -C "$d/wt" symbolic-ref HEAD; }
refs_before=$(held)
echo three >> "$d/wt/owned.txt"
rec=$(git -C "$d/remote.git" rev-parse "refs/heads/checkpoints/$(enc feat/twentyone)" 2>/dev/null)
if "$SCRIPT" "$d/wt" feat/twentyone "$HEAD_SHA" "$d/paths" origin "$rec" >/dev/null 2>&1; then
  [ "$(held)" = "$refs_before" ] && [ ! -e "$d/wt/.git/FETCH_HEAD" ] && ok=0
fi
report "recapture onto an existing fallback: no held ref or FETCH_HEAD written" $ok

# --- case 22: issue branch rebased since the capture → recorded id still replaces
# The earlier capture's parent is no longer on the rewritten branch; the
# recorded commit, not ancestry, is what lets the next capture replace it.
setup case22 feat/twentytwo; ok=1
refuse "$d/remote.git" refs/checkpoints/
fb="refs/heads/checkpoints/$(enc feat/twentytwo)"
"$SCRIPT" "$d/wt" feat/twentytwo "$HEAD_SHA" "$d/paths" >/dev/null 2>&1
rec=$(git -C "$d/remote.git" rev-parse "$fb" 2>/dev/null)
git -C "$d/wt" -c user.email=t@t -c user.name=t commit -q --amend -m owned-rewritten
git -C "$d/wt" push -q -f origin feat/twentytwo
NEW_HEAD=$(git -C "$d/wt" rev-parse HEAD)
if [ -n "$rec" ] && "$SCRIPT" "$d/wt" feat/twentytwo "$NEW_HEAD" "$d/paths" origin "$rec" >/dev/null 2>&1; then
  now=$(git -C "$d/remote.git" rev-parse "$fb")
  [ "$now" != "$rec" ] && [ "$(git -C "$d/remote.git" rev-parse "$now^")" = "$NEW_HEAD" ] && ok=0
fi
report "rebased issue branch: the recorded commit lets the capture replace its fallback" $ok

# --- case 23: hidden push fails but its ref lands → no fallback beside it ----
# A dropped connection after the remote accepted the push, modelled by a hook
# that writes the hidden ref and then fails the push. The script re-reads the
# hidden name before writing the fallback; finding a ref there that is not this
# capture, it writes nothing more.
setup case23 feat/twentythree; ok=1
cat > "$d/remote.git/hooks/pre-receive" <<HOOK
#!/bin/sh
while read -r old new ref; do
  case "\$ref" in refs/checkpoints/*)
    ( unset GIT_QUARANTINE_PATH GIT_OBJECT_DIRECTORY GIT_ALTERNATE_OBJECT_DIRECTORIES
      git --git-dir="$d/remote.git" update-ref "\$ref" "$HEAD_SHA" ) >/dev/null 2>&1
    exit 1 ;;
  esac
done
exit 0
HOOK
chmod +x "$d/remote.git/hooks/pre-receive"
if ! "$SCRIPT" "$d/wt" feat/twentythree "$HEAD_SHA" "$d/paths" >/dev/null 2>&1; then
  n=$(git -C "$d/remote.git" for-each-ref 'refs/heads/checkpoints/**' | wc -l)
  h=$(git -C "$d/remote.git" for-each-ref 'refs/checkpoints/**' | wc -l)
  [ "$n" -eq 0 ] && [ "$h" -eq 1 ] && ok=0
fi
report "hidden push fails after its ref landed: re-read, no fallback written" $ok

# --- case 24: the ender's leased delete (SKILL.md, The recovery ref's -------
# lifecycle) removes a fallback branch only at the commit the run recorded.
# This exercises the command the contract states, not the script: the delete
# is the one write to the fallback name the script does not make.
setup case24 feat/twentyfour; ok=1
refuse "$d/remote.git" refs/checkpoints/
fb="refs/heads/checkpoints/$(enc feat/twentyfour)"
out=$("$SCRIPT" "$d/wt" feat/twentyfour "$HEAD_SHA" "$d/paths" 2>/dev/null); rc=$?
recorded=${out##* }
if [ "$rc" -eq 0 ] && [ -n "$recorded" ]; then
  # someone else moves the branch: a delete leased on the recorded commit is
  # rejected and the branch stays where they put it
  git -C "$d/wt" push -q --force origin "$HEAD_SHA:$fb" 2>/dev/null
  git -C "$d/wt" push --force-with-lease="$fb:$recorded" origin ":$fb" >/dev/null 2>&1
  moved_rc=$?
  kept=$(git -C "$d/remote.git" rev-parse "$fb" 2>/dev/null)
  # back at the recorded commit, the same command deletes it
  git -C "$d/wt" push -q --force origin "$recorded:$fb" 2>/dev/null
  git -C "$d/wt" push --force-with-lease="$fb:$recorded" origin ":$fb" >/dev/null 2>&1
  own_rc=$?
  gone=1; git -C "$d/remote.git" rev-parse "$fb" >/dev/null 2>&1 && gone=0
  [ "$moved_rc" -ne 0 ] && [ "$kept" = "$HEAD_SHA" ] && [ "$own_rc" -eq 0 ] \
    && [ "$gone" -eq 1 ] && ok=0
fi
report "leased delete of a fallback branch: refused at any commit but the recorded one, deletes at it" $ok

echo
if [ "$FAILED" -eq 0 ]; then echo "ALL PASS ($PASS cases)"; exit 0
else echo "$FAILED FAILED, $PASS passed"; exit 1; fi
