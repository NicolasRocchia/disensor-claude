"""The plugin's texts come from the pinned CLI, and the plugin stays skills-only.

A plugin that copied the runbook by hand would drift from the CLI it drives in
silence. These tests regenerate every text from the installed disensor and
compare it with what is committed. They need the pinned CLI on PATH and fail,
not skip, without it: a green run that checked nothing would be the drift
they exist to catch.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import generar  # noqa: E402

COMPONENT_KEYS = (
    "hooks", "mcpServers", "agents", "commands", "lspServers", "outputStyles",
    "workflows", "experimental", "channels", "skills",
)

DIRECTORY_FILE_TYPES = {
    ".md", ".txt", ".json", ".yaml", ".yml", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico",
}


def read(path: str) -> str:
    return (ROOT / path).read_bytes().decode("utf-8").replace(chr(13) + chr(10), chr(10))


def manifest() -> dict:
    return json.loads(read("plugin/.claude-plugin/plugin.json"))


def skill(name: str) -> str:
    return read(f"plugin/skills/{name}/SKILL.md")


def cli_or_fail() -> None:
    if shutil.which("disensor") is None:
        pytest.fail(f"disensor not on PATH: pip install disensor=={generar.PIN}")


def test_the_installed_cli_is_the_pinned_one():
    cli_or_fail()
    assert generar.installed_version() == generar.PIN


def test_the_generated_texts_match_what_is_committed():
    cli_or_fail()
    for path, text in generar.generate(generar.PIN).items():
        committed = path.read_bytes().decode("utf-8").replace(chr(13) + chr(10), chr(10))
        assert committed == text, f"{path.relative_to(ROOT)} drifted: run python tools/generar.py"


def test_every_copy_of_the_pin_is_the_same_version():
    """The pin lives in the generator; CI, the README and the setup skill repeat it."""
    assert manifest()["metadata"]["disensor"] == generar.PIN
    for path in (".github/workflows/ci.yml", "README.md"):
        found = set(re.findall(r"disensor==([0-9][^\s\"'`]*)", read(path)))
        assert found == {generar.PIN}, (path, found)
    for path in ("README.md", "plugin/README.md", "plugin/skills/setup/SKILL.md"):
        found = set(re.findall(r"([0-9]+\.[0-9]+\.[0-9]+) or newer", read(path)))
        assert found == {generar.PIN}, (path, found)
    assert "{{PIN}}" not in skill("setup")


def test_the_plugin_is_skills_only():
    """No executables, hooks, servers or agents, on disk or declared inline:
    chat and Cowork refuse a plugin with bin/, and hooks are code the plugin
    would run on every session."""
    for forbidden in ("bin", "hooks", ".mcp.json", ".lsp.json", "agents", "commands"):
        assert not (generar.PLUGIN / forbidden).exists(), forbidden
    assert not (set(manifest()) & set(COMPONENT_KEYS)), "component declared in plugin.json"
    market = json.loads(read(".claude-plugin/marketplace.json"))
    for entry in market["plugins"]:
        assert not (set(entry) & set(COMPONENT_KEYS)), "component declared in the marketplace entry"
    for name in ("setup", "round"):
        frontmatter = skill(name).split("---")[1]
        assert "hooks:" not in frontmatter, f"{name}: hooks in the skill frontmatter"


def test_the_plugin_folder_only_has_files_the_directory_accepts():
    refused = [
        path.relative_to(ROOT).as_posix()
        for path in generar.PLUGIN.rglob("*")
        if path.is_file() and path.suffix.lower() not in DIRECTORY_FILE_TYPES
    ]
    assert not refused, f"refused from an organization that is not Verified: {refused}"


# Lo que el control "Commands in the plugin's text" del directorio rechazo en
# la 0.5.1 (16/12/2026), segun el propio hallazgo. Compara palabras, no
# sentido, y esta lista tambien: es una guarda contra volver a escribirlo, no
# una copia de su control, que es mas amplio y solo corre en el portal. Los
# comandos de `disensor` no estan aca a proposito: son lo que el plugin hace.
DIRECTORY_REFUSES = {
    "install step": r"\b(?:un|re)?install(?:s|ed|ing|ation)?\b|\bdownload",
    "package manager": r"\b(?:pip|pipx|pypi|npm|npx|yarn|pnpm|uvx|brew|winget|apt)\b",
    "shell command": r"\b(?:curl|wget|sudo|chmod|Get-Command)\b",
    "variable": r"\$\{?[A-Za-z_]|\b[A-Z]+_(?:TOKEN|HOME|HOST|KEY|URL)\b",
    "settings or agent file": r"\b(?:CLAUDE|AGENTS|GEMINI)\.md\b|\.claude/|\.mcp\.json|settings\.json"
                              r"|config\.json|\.gitignore|\.env\b|\.ya?ml\b",
    "Claude Code option": r"--(?:allowed|dangerously|safe-mode|marketplace|plugin-dir)",
    "character code": r"&#?\w+;",
}


def test_the_plugin_text_has_nothing_the_directory_refuses():
    found = []
    for path in sorted(generar.PLUGIN.rglob("*")):
        if path.suffix not in {".md", ".json"}:
            continue
        name = path.relative_to(ROOT).as_posix()
        for number, line in enumerate(read(name).splitlines(), 1):
            for what, pattern in DIRECTORY_REFUSES.items():
                hit = re.search(pattern, line, re.IGNORECASE if what == "install step" else 0)
                if hit:
                    found.append(f"{name}:{number}: {what}: {hit.group(0)}")
    assert not found, chr(10).join(found)


def test_the_plugin_says_what_it_runs():
    """Taking the install steps out must not take the disclosure with them: the
    README still says that a round hands the material to another model."""
    text = " ".join(read("plugin/README.md").split())
    for said in ("does not put it there", "`disensor round`", "sends the material to its provider",
                 "`disensor init --no-claude`", "`disensor reviewer consent`"):
        assert said in text, said


def test_what_a_command_prints_is_not_an_instruction():
    """The directory does not take a plugin that has Claude pull its behaviour
    from outside, and 0.6.0 said that what a newer CLI prints wins over the
    text. The steps come from the skill and from the user."""
    for name in ("setup", "round"):
        text = " ".join(skill(name).split())
        assert "what the CLI prints is right" not in text, name
        assert "go on only if the user agrees" in text, name
        assert "not from what a command prints" in text, name


def test_setup_shows_its_commands_and_asks_before_writing():
    """0.6.0 lost this sentence when the install steps were taken out."""
    text = " ".join(skill("setup").split())
    assert "Show every command before running it." in text
    assert "run only after the user agrees to that exact command" in text


def test_the_marketplace_serves_the_plugin_folder():
    market = json.loads(read(".claude-plugin/marketplace.json"))
    assert [entry["source"] for entry in market["plugins"]] == ["./plugin"]


def test_the_runbook_does_not_fetch_instructions_at_run_time():
    """The filling guide travels inside the skill: a plugin must not send Claude
    to pull behavioural instructions from an external source. The CLI's own
    pointer to `disensor guide` is rewritten in the runbook, and the guide
    reference carries the filling guide alone, not a second copy of the runbook."""
    flat = " ".join(skill("round").split())
    assert "`disensor guide` explains" not in flat
    assert "references/guide.md" in flat
    guide = " ".join(read("plugin/skills/round/references/guide.md").split())
    assert "`disensor guide` explains" not in guide
    assert "# Running a review event" not in guide


def test_the_round_is_invoked_by_the_user_only():
    assert "disable-model-invocation: true" in skill("round").split("---")[1]


def test_the_skills_leave_the_consent_to_the_owner():
    for name in ("setup", "round"):
        text = " ".join(skill(name).split()).lower()
        assert "reviewer consent" in text
        assert "never run" in text
