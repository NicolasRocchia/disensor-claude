---
name: setup
description: Set up disensor in the current repository with the disensor CLI pinned to {{PIN}}. Use when the user asks to install, set up or configure disensor.
---

# Setting up disensor

Everything here runs on the user's machine through the `disensor` CLI, a
Python package on PyPI. This plugin installs nothing by itself: show every
command before running it, and run the ones that install software only after
the user agrees to that exact command.

## 1. Check which CLI the shell resolves

Run `disensor --version`.

- It prints `disensor {{PIN}}`: go to step 2.
- It prints another version, or nothing: this plugin was written for {{PIN}}.
  Propose `pipx install --force disensor=={{PIN}}` (`pipx install
  disensor=={{PIN}}` when it is not installed at all) and run it only after
  the user agrees. pipx installs from the index pip is configured to use,
  PyPI unless this machine overrides it: if `pip config list` or the
  environment (`PIP_INDEX_URL`, `PIP_EXTRA_INDEX_URL`) names another index,
  say so and let the user decide before installing. Never install another
  version or another package.
- After installing, run `disensor --version` again. If the shell still
  resolves another copy, an older `disensor` comes first on PATH: show where
  each one is (`which -a disensor`; on Windows `where.exe disensor`, or
  `Get-Command disensor -All` in PowerShell, where `where` alone is an alias
  of `Where-Object`) and stop until the user sorts it out. Every later
  command uses whatever the shell resolves, so this check is the one that
  matters.

The CLI needs Python 3.10 or newer and `pipx`. If `pipx` is missing, say so
and propose the install pipx documents for the platform, run from the user's
home directory and not from the repository: `brew install pipx` on macOS,
`py -m pip install --user pipx` on Windows, the distribution package or
`python3 -m pip install --user pipx` on Linux; then `pipx ensurepath`. The
home directory matters because `python -m` looks in the current directory
first, so a repository can carry a `pip.py` or `pipx.py` that would run
instead. `ensurepath` changes PATH for new shells only: the user opens a new
terminal, starts Claude Code there, and comes back to step 1 so the CLI gets
installed and checked. If the machine has no Python 3.10 or newer, stop and
say what is missing; do not install Python.

## 2. Scaffold the repository

From the repository root, run `disensor init --no-claude`. It writes
`disensor.config.json` (the criticality level, versioned with the code), the
CI gate workflow pinned to the commit of the release tag, and a `.gitignore`
line for the report the gate writes. `--no-claude` is deliberate: this plugin
carries the runbook, so the CLI does not write its own CLAUDE.md section or
repository skill.

What `init` keeps, it does not update. If the repository already has a
`## disensor` section in `CLAUDE.md` or a `.claude/skills/disensor/` directory
from an earlier `disensor init`, say so: that section may tell Claude to run
rounds on its own, which this plugin does not do, and that skill duplicates
this runbook. Let the user decide whether to remove them; do not remove them
yourself. If `.github/workflows/disensor.yml` already exists, run
`disensor init --upgrade --no-claude` to bring the gate to {{PIN}}. With
network it resolves tag `v{{PIN}}` and pins the `uses:` line to that commit,
also when the line was left on the tag; without network it leaves the
workflow as it is and prints a WARNING that sends to `disensor pin`. Then
read the `uses:` line of that workflow: it has to end in a 40-character
commit SHA, because a tag can be moved. If it still says `@v{{PIN}}`, or a
WARNING of `--upgrade` sends to `disensor pin`, run it when there is network.

Since 0.18.0 the CLI and the gate's pin move together, in the same pull
request. `disensor new` of 0.18.0 writes residue/v0.5, which a gate older
than 0.18.0 does not know, and a 0.18.0 gate rejects by G9 a residue/v0.4
declaration that a pull request adds. The v0.4 declarations already merged
keep validating under their own rules. So the change `init --upgrade` makes
to the workflow goes in the pull request that carries the first declaration
written with 0.18.0 or later, not in a later one: say so when you propose it.

Three changes of 0.15.0 reach a CI that already ran the gate:

- `disensor gate` exits with 6 when it could not decide (no range, a commit
  it cannot find, a shallow clone without the merge base, a target policy it
  cannot read, or a crash) and keeps 1 for a red verdict. The workflow
  that `init` writes fails the check on any exit other than 0; a step of the
  repository's own that compares the exit code with 1 lets an undecided gate
  through.
- The Action installs disensor in an environment of its own, outside the
  job's Python: a later step that calls `disensor` or imports `jsonschema`
  counting on it no longer finds them.
- The Action installs from wheels only, so CPython 3.13 free-threaded,
  CPython 3.10 on Windows ARM and PyPy 3.10 cannot run it. The workflow
  that `init` writes runs on `ubuntu-latest` with the Action's default Python;
  in an existing one, read its `python-version` input and its runner.

Three more come with 0.16.0 and 0.17.0:

- On a `pull_request` event without an explicit `--base`, the gate reads the
  pull request and the current tip of its target branch from the GitHub API
  instead of taking the base from the event, so it needs `GITHUB_TOKEN` with
  `pull-requests: read` and `contents: read`. The Action passes its
  `github-token` input, `github.token` by default, and the workflow that
  `init` writes grants both (`contents: read`, `pull-requests: write`).
  Without a token, or when the API refuses or does not answer, the gate
  exits with 6: in an existing workflow, read its `permissions:` and whether
  it hands the Action a `github-token` of its own.
- A `merge_group` event exits with 6, also when the workflow passes `--base`
  and `--head`: the merge queue is not supported, and a required check that
  waits for the gate on the queue gets no verdict.
- The workflow that `init` writes runs on `edited` as well, so the gate runs
  again when the base of a pull request changes, carries `concurrency`, and
  pins `actions/checkout` to a commit. `init` does not rewrite a workflow
  that exists: one written before 0.16.0 keeps `actions/checkout@v4`, and one
  written before 0.17.0 gains neither `edited` nor `concurrency`. `init` and
  `init --upgrade` print a WARNING when that workflow does not run on all of
  `opened`, `synchronize`, `reopened` and `edited`, or when the job that runs
  the gate has `if:`, `needs:` or `continue-on-error:`. Relay each WARNING as
  printed and propose the edit; make it only after the user agrees.

Three more come with 0.18.0, besides the pin that moves with the CLI:

- The Action runs the gate with `--no-report`, so it no longer writes the
  report (`informe-residuo.html`) on the runner: a step of the repository's
  own that uploads or reads that file finds nothing. `disensor gate` run by
  hand still writes it.
- R15: an `execution_gap` whose `gap_reason` is `other` has to say which gap
  it is, with a description of at least 10 characters besides whitespace in
  the full profile, or its `description_hash` in the minimized one. A
  template or script of the repository's own that writes such items has to
  follow.
- G10 checks the follow-up of the plans a pull request declares. A pull
  request that declares no plan has no commitments: `new --round` writes no
  follow-up rows for it, and G10 asks nothing of it beyond rejecting a row
  that names a commitment the pull request does not have. Reviewing a plan
  stays optional, and nothing has to be set up for it.

Say which of these the repository has. One more reaches every pull request
that still changes a path the scope policy demands a review for: some
declaration has to have seen the tree being merged. The gate compares the
reviewed commit of each declaration with the head, not each commit in
between, and leaves out the declarations the pull request adds. A path the
policy demands a review for that differs between the two takes that
declaration away as a witness, also when the path went back to its state at
the base (since 0.17.0); paths the policy exempts do not count (since
0.16.0). With no witness left, it costs another round.

Two changes reach what earlier rounds left behind. The round result is
`disensor/round-result/v7` since 0.18.0: `new --round` still reads v4 to v6,
and a `new --round` older than 0.18.0 does not read v7. The `prompt_hash` of
the three packaged briefs changed in 0.16.0 and in neither 0.17.0 nor 0.18.0.
The `pack_hash` of a diff round over the same range changed in 0.17.0, and in
0.18.0 only when the commitments of a plan the pull request declares travel
in the package; a declaration already emitted keeps the hashes of its round.
A script of the repository's own that checks the version of a result or
compares those hashes with fixed values has to follow. So does one that reads
what `disensor` prints on Windows: since 0.18.0 every subcommand writes UTF-8
when its output is redirected, instead of the local code page.

To try disensor without touching CI, `disensor init --no-claude --no-workflow`
does the same without the workflow. The workflow runs the gate on every pull
request; making it a required check is a branch protection setting on the
hosting side, which disensor's README describes under deployment
requirements.

## 3. Find a reviewer

Run `disensor reviewer suggest`. It is offline: it reports which catalogued
reviewer CLIs this machine has, with the notes of each recipe it found: what
the catalogue knows about how that reviewer is confined and what is still
unverified. Relay those notes as printed. `verified` for `codex` holds only
on the platform and codex-cli version pairs its hostile test ran on (with
{{PIN}}, 0.153.4 and 0.162.1 on Windows); with any other, the round records
the version and the declaration carries `unverified` and its item. That is
the round's to find out, not yours to test. The reviewer has to come from a
model family other than the one writing the code; that is the point of the
round.

Register one from the catalogue with `disensor reviewer add <id> --model
<the model the account runs>`: every catalogued recipe puts the model in its
command, so `add` refuses an entry without it. Use the full model name, not
an alias, because the round compares it literally with the generator's. For a
reviewer that sends material out of the machine, `add` prints the entry and
exits with 2 asking for `--yes`: show the user what it printed, and either
they re-run it with `--yes` or you add `--yes` only after they say so for
that exact entry. Then `disensor reviewer list` shows what was registered.

Every reviewer gets a plan or an architecture decision inside its package,
and one that cannot run git gets the diff of a diff round there too:
`claude`, `gemini`, `ollama`, and an entry outside the catalogue unless it
was registered with `--material agentic`. `ollama`, and every entry outside
the catalogue, takes no package with material inside until it is registered
with `--max-inline-bytes N`, N being the bytes that fit in the model's
effective context window with room for the answer; without it the round
skips that reviewer (`inline_limit_unset`). The one exception, since 0.18.0:
when the pull request declares a plan, the commitments it left travel inside
the package of the diff round even when the diff goes by reference, so an
entry registered with `--material agentic` and without `--max-inline-bytes`
gets them anyway, and where the limit was set they count against it. How
much fits is the owner's to say: ask them for the number, do not pick one.

Since 0.17.0, when git shows a text file of a diff round's range as binary
(a `-diff` attribute in the repository, for example), the diff travels inside
the package for every reviewer, `codex` and entries registered with
`--material agentic` included, built without the repository's attributes; an
entry outside the catalogue still takes it only with `--max-inline-bytes`.
That needs git 2.41 or newer on the machine that runs the round: with an
older one the round refuses and names the files. Run `git --version` and, if
it is older, say so; updating git is the user's call.

On Windows, check what `claude` or `gemini` resolves to before registering
it (`Get-Command <id> -All` in PowerShell). The round never hands the
package to a `.cmd` or `.bat` launcher (npm installs a `.cmd`), because
`cmd.exe` cuts it at its first line break. And both get the package as an
argument: the whole command line, package and quoting included, holds at
most 32,767 UTF-16 code units, which leaves room for a diff of about 20 KB.
When the launcher is a script or the package does not fit, the round skips
that reviewer before sending anything: say so before registering one there.

The `codex` recipe runs from an isolated `CODEX_HOME`
(`~/.disensor/reviewers/codex/home`, policy `codex_home/1`) with nothing of
the user's own codex configuration in it, so that home needs its own
credentials: `disensor reviewer login codex`, once per machine. The owner
runs it from their terminal, because it signs the home in with their account
(the browser flow, or `--device-auth`; `--with-api-key` reads a key from
standard input). Never run it yourself: show the command and say why it is
theirs. disensor never reads, copies or stores those credentials. To know
whether the home is signed in, `disensor reviewer login codex --status`
only asks the CLI, and that one you can run. A `codex` entry whose home was
never signed in ends its attempt in `not_authenticated`, and the round moves
on to the next reviewer or exits with 4 when there is none.

A catalogue entry keeps the command and the isolation policy of the day it
was registered: when a later disensor changes that recipe, as `claude` did
when it gained `--safe-mode`, `codex` when it moved into the isolated home in
0.14.0, and `claude` and `gemini` when they started passing `--model` in
0.15.0, the round leaves the entry out of its chain. It says to remove it and
add it again only when no other reviewer is left, and `list` does not flag
it: a `claude` or `gemini` entry whose `command` in `list` has no `{model}`
is one of them. Propose that like any other `add`: `disensor reviewer remove
<id>`, then `disensor reviewer add <id> --model <model> --yes` once the user
approved that entry, then, for `codex`, the owner's `login`, and the owner's
`disensor reviewer consent <id>` again in every repository that runs rounds,
because the consent covers the recipe that changed.

An entry outside the catalogue is an executable that will later receive the
material under review. Do not run a candidate to inspect it, not even with
`--help`: propose it, show exactly what `reviewer add` prints, and let the
owner approve it; never pass `--yes` for them.

A downloaded model served by an Ollama server on this machine keeps
everything on it, but Ollama also serves cloud models (names ending in
`:cloud`), whose prompts go to Ollama's servers, and `OLLAMA_HOST` can point
the client at a server elsewhere. The CLI cannot tell them apart, so since
0.16.0 the catalogue marks `ollama` with unknown egress: `add` asks for
`--yes` as it does for a cloud reviewer, and the round skips an `ollama`
entry as `no_consent` until the owner gives the consent of step 4 in that
repository, also when the entry was registered before 0.16.0. Before
registering `ollama`, check the model name and whether `OLLAMA_HOST` is set;
if either sends the material out, say so and let the user choose.

## 4. Stop at the consent

Sending the repository's material to a cloud reviewer, or to `ollama`, needs
`disensor reviewer consent <id>`, run by the owner of the repository, once per
repository, recipe and executable. Never run it yourself, not even after the
user approved the round in the chat: tell them the command and why it is
theirs to run. A consent covers the recipe and the model it was given for:
an entry registered again because its recipe changed needs it again. Since
0.15.0 `consent` also records how it was given (when, with which disensor,
and whether standard input and output were a terminal), and every round
prints that line. A consent given before 0.15.0 still works and shows as
`provenance not recorded`; giving it again from the owner's terminal records
it. `disensor reviewer login codex` is the owner's too: it signs the
isolated home in with their account.

## 5. Report

Say what was installed and which `disensor` the shell resolves, what `init`
wrote or kept, which reviewer is registered and, when it has an isolated
home, whether it is signed in, and what is still the owner's to do: the
`login`, the `consent`, the number for `--max-inline-bytes`, or several of
them. The round is `/disensor:round`, and the user invokes it.
