import importlib.util
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


def load_initializer(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPTS))
    spec = importlib.util.spec_from_file_location("initialize_project", SCRIPTS / "initialize_project.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_enabled_matching_plugins_only(tmp_path, monkeypatch):
    module = load_initializer(monkeypatch)
    plugins = tmp_path / "plugins"
    for name in ("calc-project", "paper-project", "dev-engineering"):
        manifest = plugins / name / ".codex-plugin/plugin.json"
        manifest.parent.mkdir(parents=True)
        manifest.write_text("{}")
    config = tmp_path / "config.toml"
    original = '''[plugins."calc-project@old"]
enabled = true
[plugins."paper-project@old"]
enabled = false
[plugins."dev-engineering@dev-project"]
enabled = false
[plugins."dev-productivity@dev-project"]
enabled = true
[plugins."unrelated@other"]
enabled = true
'''
    config.write_text(original)
    assert module.global_plugin_conflicts(config, plugins) == {
        "config": str(config), "status": "checked",
        "enabled": ["calc-project@old", "dev-productivity@dev-project"],
    }
    assert config.read_text() == original


def test_missing_or_malformed_config_is_nonblocking(tmp_path, monkeypatch):
    module = load_initializer(monkeypatch)
    config = tmp_path / "config.toml"
    assert module.global_plugin_conflicts(config, tmp_path)["status"] == "no_config"
    config.write_text("invalid [")
    assert module.global_plugin_conflicts(config, tmp_path)["status"] == "unavailable"
