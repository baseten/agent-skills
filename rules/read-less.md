# Read less

Source: `rules/read-less.md`.

- **Search first, then read the lines you need.** Read a whole file only when it's short or the change needs it all.
- **Send long output to a uniquely named file outside the checkout** (logs, diffs, API responses). Then read what matters.
- **Leave a broad survey of code to a subagent** that returns conclusions and messages no session.
- **Ask an API for only the fields you need**, to the last page.
- **Still read whole** a skill, a rule, repository instructions, a ledger, the issue or review thread you act on, a diff you review or check, and whatever a rule or skill says to read whole.
- **Cutting output never hides a failure.** Always read the exit status (a pipe returns the last command's) and the failing part. A check whose output was cut before its result was seen is unread, not passed.
