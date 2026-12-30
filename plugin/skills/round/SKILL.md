---
name: round
description: Run the adversarial review round with the disensor CLI and declare its residue, when the user invokes it to close a plan, a diff or an architecture decision, or to fill the declaration a round produced.
disable-model-invocation: true
---

This skill drives the `disensor` CLI, which the user has on this machine and
which `/disensor:setup` prepares for the repository. It runs only when the
user invokes it: the round sends the material under review to the reviewer
the owner registered and consented to, and that is the owner's call every
time.

Four rules that sit above the runbook below:

- Start with `disensor --version`. This plugin was written for 0.19.0. If the
  shell resolves an older version, or none, say so and stop. If it resolves a
  newer one, say so and go on only if the user agrees. If a command then does
  not behave as this text says, stop and tell the user: the steps come from
  this text and from the user, not from what a command prints.
- If the tree carries the user's uncommitted work, say so and let them
  commit it; do not stash or discard anything. The one commit this runbook
  makes is the declaration's, in step 5.
- Give every round its own `--result` and `--report` paths and keep the
  earlier ones: the runner overwrites a reused result file. When more than
  one round got a reviewer's answer, pass all of those results to `new`,
  oldest first (`--round first.json --round second.json`, since 0.18.0): it
  anchors the declaration to the last one and prefills the reviewer of that
  one alone. The
  declaration still lists the findings and the reviewer of every round, not
  only the last report. A clean last report does not erase what the earlier
  ones found.
- On exit code `4`, read what the round printed and the attempts in the
  result before proposing anything. `not_authenticated` means the
  reviewer's isolated home is not signed in: the owner signs it in from
  their terminal with `disensor reviewer login <id>`, never you. An entry
  the round calls stale, because its recipe changed since it was registered
  (`codex` moved into an isolated home in 0.14.0; `claude` and `gemini` pass
  `--model` since 0.15.0), is removed and added again as `/disensor:setup`
  describes, with the owner's `consent` after it, and for `codex` the
  owner's `login`. `inline_limit_unset` means the reviewer gets the material
  inside its package and nobody said how much fits: the owner gives the
  number, the entry is registered again with `--max-inline-bytes`, and you
  never pick it. An `ollama` entry that ran without a consent before ends in
  `no_consent` since 0.16.0, because its recipe asks for one now: the owner
  gives it, as for any cloud reviewer, never you.

# Running a review event

`disensor` does the mechanical half: it decides whether a round is required,
builds the package, runs the reviewer, captures the report and anchors the
result. You do the half that needs judgement: checking findings against the
code, deciding what to incorporate, and telling the story in the pull request.

Never paste material between models by hand. If something cannot be automated,
say so instead of doing it manually and calling it a round.

## 1. Before the round

The tree has to be clean: a diff round reviews commits that already exist.
Commit your work first. The runner will not stash for you.

## 2. Run it

Note the clock before you run it. `metrics.extra_time_sec` in the declaration
is the stopwatch of the whole cycle from this point: the reviewer's runs, your
verification of each finding, the rewriting and the refutations, up to the
validated declaration. It excludes the implementation and the waits for the
owner's answers. Count it from timestamps you actually have (this moment, the
runner's `started_at` and `finished_at`, your commits); do not estimate it, and
leave it out if you did not time it. An absent number is honest; a guessed one
is not.

```
disensor round --gate diff --generator-family <your family> \
  --generator-model <your exact model name> \
  --base <target branch> --head HEAD \
  --result <path outside the repository>
```

`--generator-model` is your exact model name, the full one and not an alias.
It is the only thing that tells your own model reviewing you
(`same_model_fresh_context`) from another model of your family: without it, a
reviewer of your family is recorded as your own model, the least independence
the round can claim, and the round warns.

Read the exit code, do not guess from the text:

- `0`: the round ran. Its report and result are where you asked for them.
- `3`: no review required. The policy of this repository says these paths do
  not demand one. Go to the pull request; the gate will agree.
- `4`: no reviewer answered. Run `disensor reviewer suggest`. The catalogue is
  a shortcut, not the list of what is allowed: ANY assistant with a command
  line can review, whatever the vendor. Look at what this machine actually has
  without running it: reading a program's `--help` is already running it, and
  a candidate runs only after the OWNER approved it. Its name and its path are
  enough to propose it with `disensor reviewer add`, which prints the entry in
  full and stops; an entry outside the catalogue needs the OWNER to approve it
  with `--yes`, so ask; do not approve it yourself. If the round says the
  material of this repository was not authorised, stop there too: the consent
  to send it out of this machine is the OWNER's, given with
  `disensor reviewer consent <id>`. Never run that command yourself, not even
  after the owner approved the round in the chat: ask them to run it.
- `5`: the tree changed during the round. Do NOT declare. Tell the user what
  appeared: a reviewer that writes is not a reviewer that only reads.
- `6`: could not decide whether a round was needed. Stop and report. This is
  never a green light.

For a plan or an architecture decision, pass `--gate plan --material <file>` or
`--gate architecture --material <file>`: that material does not live in the git
range, and the scope cannot trigger it. Deciding that a plan crosses the impact
bar is your judgement.

## 3. Read the report and verify

Check EVERY finding against the actual code before accepting it. The reviewer
is decorrelated, not right, and an unverified finding is not a finding. Fix
what is real, refute what is not, with evidence.

## 4. If you changed anything, run the round again

The rule is the freshness of the material, not the verdict of the report. If
you incorporated even a minor finding, the material moved and the previous
round no longer covers what is going to be merged. In a diff round HEAD moved,
and `disensor new --round` will refuse the stale result, which is the mechanism
working, not an error to route around. In a plan or an architecture round the
document changes and HEAD does not, so the CLI cannot tell: there, repeating
the round is on you.

## 5. Declare

```
disensor new --gate <plan|diff|architecture> --level <A|B|C> --round <result>
```

The gate is the one the round ran: a result from a plan round declared as
`diff` is refused, because the artifact identifies the review that happened.
It arrives prefilled with what the runner observed: reviewer, anchors, hashes,
the reviewer's wall time as `reviewer_seconds` in the extension space, and the
residue items that a degraded round owes. `metrics.extra_time_sec` is the
whole cycle, not the reviewer: the stopwatch of step 2, counted from
timestamps, or left out. Fill in the findings with
their terminal states and the residue with what stayed open. The filling guide in `references/guide.md`, next to this file, explains every field. Do not invent findings or states: the artifact declares
what happened, not what should have happened.

Then `disensor validate` until it says VALID. The declaration goes in its own
commit, never mixed with code, and the gate reads it from that commit, not from
the working tree: commit it first, then run
`disensor gate --no-comment --base <target branch> --head HEAD` (outside
GitHub Actions the range has to be given) and get it green before the pull
request.

## 6. The pull request

Its body tells the whole event: what changed, which reviewer attacked it, every
finding and what was done with it, and what stayed open. That is what the human
arbiter reads.

Every round prints how the consent it used was given: when, with which
disensor, and whether standard input and output were a terminal. When it says
without an interactive terminal, or that the provenance was not recorded, the
body says so: the owner may not be the one who gave it.

## When to stop and ask

- A risk that somebody has to accept (`owner_decision`).
- A finding escalated without resolution (`escalated_open`).
- No reviewer available, or an entry that needs approval.
- The consent to send the material to a reviewer is missing: the owner gives
  it, never you.
- The tree changed during a round.

<!-- disensor:block v0.15 -->
