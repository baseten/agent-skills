# Read less

For reading code and running commands. Edit `rules/read-less.md`, never a generated copy.

- **Search first, then read the lines you need.** Read a whole file only when it is short or the change needs all of it.
- **Send long output to a file** (test logs, diffs, builds, API responses). Then read the exit status, and the failures and the lines around them.
- **Leave a broad survey of code to a subagent** that returns conclusions, if you can start one.
- **Ask an API for only the fields you need**, and page it.
- **Still read whole what a rule says to read whole**: a skill, a ledger, the issue being implemented, a diff under review.
- **Cut output never hides a failure.** A check whose own exit status or failing part you have not read is unread, not passed; a pipe returns its last command's status.
