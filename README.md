# disensor for Claude

The Claude plugin for [disensor](https://github.com/NicolasRocchia/disensor):
it runs a cross-model adversarial review round and declares its residue, the
versioned record of what the review could not establish.

```
claude plugin install disensor --marketplace https://github.com/NicolasRocchia/disensor-claude.git
```

What it does, what it runs on your machine and what it sends is in
[plugin/README.md](plugin/README.md), with the other ways to install it.

## Layout

- `plugin/`: the plugin, and the only folder that reaches whoever installs it.
- `.claude-plugin/marketplace.json`: the marketplace that points at it.
- `tools/generar.py`: writes the skills from the pinned disensor CLI, so that
  they are never copied by hand.
- `tests/`: regenerates them and fails on any drift.

## Development

```
pip install disensor==0.18.0 pytest
python tools/generar.py      # regenerate the skills from the pinned CLI
pytest -q                    # the contract: generated texts, pin, skills-only
claude plugin validate --strict ./plugin
claude --plugin-dir ./plugin # try it in a session
```

To move to a new disensor release: change `PIN` in `tools/generar.py`,
install that version and regenerate. The tests name every other place that
carries the version (`plugin.json`, the CI workflow, both READMEs) until they
all agree. Then raise the plugin `version`.

## Support and license

Issues: [github.com/NicolasRocchia/disensor-claude/issues](https://github.com/NicolasRocchia/disensor-claude/issues).
MIT, same as disensor.
