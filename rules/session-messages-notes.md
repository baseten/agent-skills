# Notes — session-messages

Reasoning for `rules/session-messages.md`. Deliberately *not* bundled into
each skill: the audience is a person editing the rule, who has this checkout.

**Why this rule exists (#394, the owner's brief of 2026-12-25):** three conductors measured their own sessions. In one, messages from other sessions were the largest single use; about three quarters of queued wake-ups came within five minutes of the one before, and about a third needed nothing beyond reading them. In another, 76 wakes took three requests or fewer and wrote almost nothing. The message costs its sender little and its receiver a full read of a much larger context, so the sender is the one who has to hold back.

**Why it is a rule of its own and not part of *conductor exchange*:** it binds workers too, and a worker's skills carry no copy of that rule. The four kinds are stated here, and each party's own events once, where that party reads them.

**Why "everything else" names no place to write it:** the brief says it goes on the pull request or issue. The PR's commits, state and body, and the issues a run files, are already there. Read as leave to comment, it would have every run posting progress on its PR, which the *authored write form* shared rule forbids, and each comment would wake whoever is subscribed.

**Why a worker's dispatch prompt carries the rule:** a worker may load neither `conductor` nor `backlog-orchestrator`, nor `swarm`. The countermand template's send clause (`swarm`, *Countermanding the worker's ambient supervision posture*) is the text it is sure to hold.

**What the fresh read corrected (2026-12-25, #394):** read alone, the four kinds dropped messages the lists owe: a watching worker's repair slot, its opened PR and a base it moved. So the lists govern. "One message a turn" also merged the notice a parent sends before it writes on a worker's PR with the write's id after it, and that notice is what stops the worker reading the parent's write as the owner's answer (protected rule 2), so it is excepted.
