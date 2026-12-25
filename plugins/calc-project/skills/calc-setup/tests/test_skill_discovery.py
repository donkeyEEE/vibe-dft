import json
from pathlib import Path

import pytest


@pytest.fixture
def installer(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts"))
    import install_skills
    return install_skills


def test_existing_project_preserves_filters_and_is_idempotent(tmp_path, installer):
    agents = tmp_path / ".agents"
    bundle = agents / "skills/vibe-dft"
    for name in ("calc-project", "paper-project"):
        (bundle / name / "skills").mkdir(parents=True)
    (bundle / "versions.json").write_text("{}")
    path = agents / "skills.json"
    entry = {"path": "./.agents/skills/vibe-dft/calc-project/skills", "exclude": ["calc-ao"]}
    path.write_text(json.dumps({"entries": [entry], "inherits": [{"path": "custom.json"}]}))
    for _ in range(2):
        installer.install(tmp_path, agents, False)
    assert json.loads(path.read_text()) == {
        "entries": [entry, {"path": ".agents/skills/vibe-dft/paper-project/skills"}],
        "inherits": [{"path": "custom.json"}],
    }


def test_setup_only(tmp_path, installer):
    installer.register_bundle(tmp_path / ".agents", True)
    assert json.loads((tmp_path / ".gemini/config/skills.json").read_text()) == {
        "entries": [{"path": "~/.agents/skills/vibe-dft-setup/calc-project/skills"}]}
    assert not (tmp_path / ".agents/skills.json").exists()


@pytest.mark.parametrize("text", ["invalid", "[]", '{"entries":true}'])
def test_bad_manifest_untouched(tmp_path, installer, text):
    path = tmp_path / "skills.json"
    path.write_text(text)
    with pytest.raises(ValueError):
        installer.register_skills(path, ["extra"])
    assert path.read_text() == text


def test_anderson_preview_install_update_and_local_edits(tmp_path, installer):
    import shutil
    import tomllib
    plugins = tmp_path / "plugins"
    project = tmp_path / "project"
    project.mkdir()
    assert installer.deploy_anderson(plugins, project, apply=True) is None
    source = plugins / "paper-project/agents"
    shutil.copytree(Path(__file__).resolve().parents[4] / "paper-project/agents", source)
    target = project / ".codex/agents"
    def run(apply=True):
        return installer.deploy_anderson(plugins, project, apply=apply)["action"]
    assert run(False) == "install"
    assert not target.exists()
    assert run() == "install"
    assert run() == "reuse"
    role = tomllib.loads((target / "anderson.toml").read_text(encoding="utf-8"))
    assert role["name"] == "anderson"
    assert role["developer_instructions"] and role["description"]
    for folder in ("park-2026", "xing-2023"):
        for part in ("style", "paragraphs", "vocabulary"):
            path = f".codex/agents/anderson/{folder}/{part}.md"
            assert path in role["developer_instructions"] and (project / path).is_file()
    card = Path("anderson/park-2026/style.md")
    original = (source / card).read_bytes()
    (source / card).write_bytes(b"new")
    assert run() == "update"
    assert (target / card).read_bytes() == b"new"
    (source / card).write_bytes(original)
    assert run() == "update"
    (target / card).write_bytes(b"manual")
    assert run() == "conflict"
    assert (target / card).read_bytes() == b"manual"


@pytest.mark.parametrize("filename", ["anderson.toml", "custom.toml"])
def test_preserve_existing_anderson(tmp_path, installer, filename):
    target = tmp_path / ".codex/agents"
    target.mkdir(parents=True)
    existing = target / filename
    existing.write_text('name = "anderson"')
    plugins = Path(__file__).resolve().parents[4]
    assert installer.deploy_anderson(plugins, tmp_path, apply=True)["action"] == "conflict"
    assert list(target.iterdir()) == [existing]
    assert existing.read_text() == 'name = "anderson"'
