#!/usr/bin/env bash
# SessionStart hook of the agent-skills plugin, matcher `compact`: after a
# compaction, tells the session to read its running skills again. Claude Code
# brings back only the first 5,000 tokens of each invoked skill, and can drop an
# older one whole, so the reminder cannot rest on a skill's own text.
#
# It prints whether or not the user's CLAUDE.md carries the general rules, since
# those do not say this. It always exits 0.
printf '%s\n' "This session's context was just compacted. Before anything else, read again in full, from disk, the SKILL.md of every skill whose process this session is still running: a compaction brings back only the first part of each, and may drop an older one. Then carry on as that skill says to after a compaction."
exit 0
