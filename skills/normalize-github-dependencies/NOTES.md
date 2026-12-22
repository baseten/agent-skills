# normalize-github-dependencies — design notes

Companion to `SKILL.md`. That file is the contract; this one holds the reasoning, keyed by section. Read a section's note before changing its rules or when applying them to a case the contract doesn't obviously cover. Nothing here overrides the contract.

## Why an absent dependency read does not degrade gracefully

Run without a real dependency read, this skill normalizes against a view that cannot see half the graph, and writes the result into the metadata every later readiness check trusts. Concretely:

- with no read at all, `ALREADY_PRESENT` and `CONFLICT` cannot be determined, so normalizing would re-add edges that already exist and could contradict ones it cannot see;
- with the degraded `curl` read, a cross-repo edge reads as absent and gets written again — and an edge written into native metadata is the authoritative answer every later readiness check trusts, which is the most expensive place in the system to be confidently wrong.

That asymmetry — this skill *writes* what others only read — is why the probe-before-anything rule is stated more forcefully here than in `validate-backlog`, which can carry an absent read as an honest classification.

## Inputs and scope

**Why a truncated candidate set defeats its own validation:** a credential that hides children in one repository yields a truncated candidate set, and a scope derived from a possibly-partial read cannot bound its own validation — the hidden repository never appears, so no control ever tests it, and every edge written afterwards rests on a view known to be incomplete. Hence the independent cross-check, and hence a differing count *stopping writes* here where in a read-only skill it merely warns. A matching count is not the converse because two enumerations sharing a blind spot agree exactly about what neither can see.

## Precondition: trustworthy absence

**Why absence needs proof:** a relayed, proxied, scoped, or short-lived credential can return a partial relationship set with no error and no warning — a credential scoped to one repository returns one repository's worth of a graph spanning several, and the response looks complete. The edge you are about to add may already be live and simply invisible. This skill decides what to write from what it believes is missing, so an under-reporting read converts directly into duplicate writes.

**Why the proof is required at every transport tier:** a first-class tool or a CLI running on a directly scoped credential under-reports exactly as quietly as a relayed one — the hazard is the credential's scope, not the transport's shape. A higher tier lowers the odds without removing the need to check.

**Why a successful read of the target's blocked-by list is the same-repository proof (the owner's ruling on #273, 2026-12-16):** the precondition existed because a read that under-reported existing edges turned straight into a write on the strength of a blind spot, and a known-true case was the only proof. The owner's ruling is that an authenticated REST read of an issue's `dependencies/blocked_by`, to its last page, is that issue's blocker set. For a candidate inside one repository that read is therefore the proof this skill needs, and requiring a second, known-true edge beside it only stopped every plan from setting the native edges the ruling wants every writer to set. The cost asymmetry above is unchanged and still decides the other cases: a failed read, or a candidate crossing a repository boundary the run has not shown the read returns, is unproven and writes nothing.

**Why a second read never proves:** a read behind the same credential reproduces the same blind spot and reads as confirmation — and a second read through a different transport authenticating the same way is the usual case, not the exotic one. Different credentials can still share insufficient scopes, a repository boundary, or a relationship transport, so their agreement clears nothing either. Only a known-true case proves, because its answer does not depend on any transport being trustworthy.

**Why the asymmetric-cost rule resolves doubt toward not writing:** not writing a needed edge leaves a report the user can act on; writing a duplicate of a live edge mutates the graph on the strength of a blind spot. `UNVERIFIED` with nothing written is the recoverable failure.

## Confirmation and mutation policy

**Why descriptions stay intact by default:** the prose may contain useful context, and removing it is a separate editorial mutation from adding native edges — bundling the two turns an additive, reversible normalization into a lossy rewrite nobody asked for.

**Why the opt-in cleanup carries the write-form rule as a constraint and not a signature** (added in the shared-rule extraction round): a description rewrite is the only authored prose this skill ever produces. Every other operation it performs is a native dependency edge, which has no body for a write rule to govern, and that asymmetry is what made this write easy to overlook when the rule was stated for PR bodies and review replies. It is also the write least likely to be read before it goes out — the cleanup is asked for across a wave and seen afterwards — so it is precisely the case the footer's approval test exists for. Stating it at the decision point rather than leaving it implied means a future editor removing it has to decide to.

The footer is the part that does **not** follow, and a review round caught the first version requiring it. The write is subtractive: the description is a person's, the edit removes boilerplate and retains their explanatory text, so a footer would mark their own prose as generated. `merge-stack` had already settled this for a descendant PR's body — *signing someone else's text is the attribution dishonesty the footer exists to prevent* — and an edit that only deletes is the same case. What the rule contributes here is the ceiling on what may be removed, not a signature.