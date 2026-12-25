"""Dependency selection and failure isolation without touching a real environment."""
import importlib.util
from pathlib import Path

import pytest


@pytest.fixture
def launcher(monkeypatch, tmp_path):
    scripts = Path(__file__).resolve().parents[1] / "skills/calc-ao/scripts"
    monkeypatch.syspath_prepend(str(scripts))
    spec = importlib.util.spec_from_file_location('ao_launcher', scripts / 'launch.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    from ao_lite import runtime
    monkeypatch.setattr(mod, 'HOME', tmp_path)
    monkeypatch.setattr(runtime, 'HOME', tmp_path)
    return mod


def test_reuses_explicit_environment_on_failed_change(launcher, monkeypatch, tmp_path):
    binary = tmp_path / "existing python"
    binary.touch()
    def verify(python, requirements):
        assert 'PyYAML' in ''.join(requirements)
        if python != binary:
            raise ValueError('invalid interpreter')
        return binary
    monkeypatch.setattr(launcher, 'verify', verify)
    assert launcher.provision(binary) == binary
    with pytest.raises(ValueError):
        launcher.provision(tmp_path / 'unusable')
    assert launcher.provision() == binary


@pytest.mark.parametrize('conda', ['conda', None])
def test_dependency_failure_does_not_publish_pointer(launcher, monkeypatch, tmp_path, conda):
    commands = []
    monkeypatch.setattr(launcher.shutil, 'which', lambda name: conda)
    def run(cmd, **options):
        commands.append(cmd)
        if 'pip' in cmd and 'install' in cmd:
            raise launcher.subprocess.CalledProcessError(1,cmd)
    monkeypatch.setattr(launcher.subprocess, 'run', run)
    with pytest.raises(launcher.subprocess.CalledProcessError):
        launcher.provision()
    assert ('create' if conda else 'venv') in commands[0]
    assert not list(tmp_path.glob('python-*.txt'))
    assert not list(tmp_path.glob('env-*'))


@pytest.mark.parametrize("action", ["start", "open"])
def test_access_returns_complete_url_without_opening_browser(launcher, monkeypatch, tmp_path, action):
    import webbrowser
    from ao_lite import cli

    monkeypatch.setattr(webbrowser, "open", lambda *args: pytest.fail("unexpected browser launch"))
    monkeypatch.setattr(cli.runtime, "connect", lambda command: {"running": True})
    expected = {"running": True, "url": "http://127.0.0.1:1234/#context"}
    monkeypatch.setattr(cli.runtime, "request", lambda state, command, payload: expected.copy())
    args = cli.parser().parse_args(["--project", str(tmp_path), action])
    assert cli.run(args) == expected
