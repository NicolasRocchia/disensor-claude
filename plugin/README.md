# disensor for Claude

A Claude plugin that runs a cross-model adversarial review round with the
[disensor](https://github.com/NicolasRocchia/disensor) CLI and declares its
residue: the versioned record of what the review could not establish,
validated locally and enforced by a CI gate.

The plugin is two skills. `/disensor:setup` checks the CLI and scaffolds the
repository. `/disensor:round` runs the round against a reviewer from another
model family, has Claude verify every finding against the code, and fills the
declaration that goes into the pull request. Only you can start a round: the
skill is marked so that Claude does not load it on its own.

## What it needs

The `disensor` CLI, 0.19.0 or newer, already on your machine: the plugin does
not put it there. It is open source, under the MIT licence, by the author of
this plugin. [disensor.dev](https://disensor.dev/tool/reference/) says how to
get it. If it is missing or older, `/disensor:setup` says so and stops.

A round also needs a reviewer from another model family, reached through its
own command line, such as `codex` or `gemini`.

## Examples

In Claude Code, inside a git repository:

1. Set it up:

   ```
   Set up disensor in this repository
   ```

   Claude checks the version of the CLI, scaffolds the repository and proposes
   a reviewer. It ends with what is left for you to run: the consent and, for
   `codex`, the login.

2. Review a branch before its pull request, with your work already committed:

   ```
   /disensor:round review this branch against main
   ```

   The reviewer attacks the diff and Claude checks each finding against the
   code, fixes what is real and refutes the rest with evidence. If something
   changed, the round runs again. The branch ends with its declaration in
   `.residue/` and the gate green.

3. Review a plan before writing the code:

   ```
   /disensor:round review the plan in docs/plan.md
   ```

   The same cycle over the document instead of a diff, when being wrong is
   still cheap.

If a round stops, it prints why and what to run next. A missing consent or
login is yours to give, and Claude asks you for it.

## What it does on your machine

Everything happens through the `disensor` CLI. The plugin itself carries only
text: no program, no server, nothing that runs on its own. It adds no software
to the machine and sends nothing anywhere.

- `/disensor:setup` checks the version of the CLI and stops if it is missing
  or older than 0.19.0. Then it runs `disensor init --no-claude` at the
  repository root, which writes disensor's configuration file, the CI gate
  workflow and an ignore line, and `disensor reviewer suggest`, which reports
  offline which reviewer CLIs the machine has, with the notes of each recipe
  it found. The `codex` reviewer runs from an isolated home of its own that
  you sign in once with `disensor reviewer login codex`; the skills never run
  that command for you.
- `/disensor:round` runs `disensor round`, which packages the diff or the plan
  with the adversarial brief and hands it to the reviewer you registered. A
  diff round also carries the commitments of a plan declared in the same pull
  request, if there is one. That
  reviewer's own CLI sends the material to its provider. For a reviewer the
  CLI does not classify as local, that happens only after the repository
  owner ran `disensor reviewer consent` for that repository, that recipe and
  that executable; the skills never run that command for you. A reviewer that
  runs the model on your machine sends nothing. Ollama can be one, but it can
  also serve cloud models (`:cloud`) or talk to a server elsewhere, and the
  CLI cannot tell them apart, so it asks for the consent for `ollama` too, and
  the setup skill checks both before registering it.
- Claude shows each setup command before running it, and runs the ones that
  write something only after you agree. What they leave behind is in two
  places. In your repository: the files above. In the `.disensor` folder of
  your home: the reviewers you registered, the consents you gave and, for
  `codex`, its isolated home with your sign-in. `disensor reviewer remove`
  takes a reviewer out, `disensor reviewer consent` with `--revoke` withdraws
  a consent, and deleting that folder removes everything kept there.
- The declaration lands in `.residue/` of your repository, in its own commit,
  and the gate validates it on the pull request. Making that check required
  for merging is a branch protection setting on your side; disensor's README
  lists it under deployment requirements.

The runbook in `skills/round/SKILL.md` and the filling guide in
`skills/round/references/guide.md` are generated from the pinned CLI, not
copied by hand: the
[repository](https://github.com/NicolasRocchia/disensor-claude) regenerates
them on every change and fails on any drift.

## Where it works

The round needs a terminal with the CLI, so it runs in Claude Code. In
claude.ai chat and Cowork the skills load and can explain the method and the
declaration, but there is no `disensor` to run there.

## Privacy

disensor collects nothing. The only data that leaves your machine goes where
you send it: to the reviewer you registered and consented to, and to GitHub
when you scaffold. The full statement is at
[disensor.dev/privacy](https://disensor.dev/privacy/).

## Support and license

Issues: [github.com/NicolasRocchia/disensor-claude/issues](https://github.com/NicolasRocchia/disensor-claude/issues).
MIT, same as disensor.
