# disensor for Claude

The Claude plugin for [disensor](https://github.com/NicolasRocchia/disensor):
it runs a cross-model adversarial review round and declares its residue, the
versioned record of what the review could not establish.

## Install

The plugin drives the disensor CLI and does not install it. Install the CLI
first, 0.19.0 or newer (Python 3.10 or newer):

```
pipx install disensor
```

Then the plugin. In Claude Code, from any session:

```
claude plugin install disensor --marketplace https://github.com/NicolasRocchia/disensor-claude.git
```

or, on versions before 2.1.292, in two steps:

```
/plugin marketplace add https://github.com/NicolasRocchia/disensor-claude.git
/plugin install disensor@disensor
```

The HTTPS URL works without a GitHub SSH key. The shorter
`NicolasRocchia/disensor-claude` form may clone over SSH and fail on a
machine that has none, unless `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1` is set.

In claude.ai or the Claude desktop app, open **Customize > Plugins > Add >
Add marketplace** and enter `NicolasRocchia/disensor-claude`. A plugin added
there also reaches Cowork and Claude Code on the same account.

What it does, what it runs on your machine and what it sends is in
[plugin/README.md](plugin/README.md). That file and the skills carry no
install steps: Claude's plugin directory refuses a plugin whose text has them.

## Layout

- `plugin/`: the plugin, and the only folder that reaches whoever installs it.
- `.claude-plugin/marketplace.json`: the marketplace that points at it.
- `tools/generar.py`: writes the skills from the pinned disensor CLI, so that
  they are never copied by hand.
- `tests/`: regenerates them and fails on any drift.

## Development

```
pip install disensor==0.19.0 pytest
python tools/generar.py      # regenerate the skills from the pinned CLI
pytest -q                    # the contract: generated texts, pin, skills-only
claude plugin validate --strict ./plugin
claude --plugin-dir ./plugin # try it in a session
```

To move to a new disensor release: change `PIN` in `tools/generar.py`,
install that version and regenerate. The tests name every other place that
carries the version (`plugin.json`, the CI workflow, both READMEs, the setup
skill) until they all agree. Then raise the plugin `version`.

## Support and license

Issues: [github.com/NicolasRocchia/disensor-claude/issues](https://github.com/NicolasRocchia/disensor-claude/issues).
MIT, same as disensor.
