import importlib.util
import sys
from pathlib import Path

import pytest


def pytest_addoption(parser):
    parser.addoption("--calc-plugin-root", default=None)


@pytest.fixture
def plugin_root(request):
    value = request.config.getoption("--calc-plugin-root")
    return Path(value).resolve() if value else Path(__file__).resolve().parent


@pytest.fixture
def load_script(plugin_root):
    def load(relative):
        path = plugin_root / relative
        spec = importlib.util.spec_from_file_location("calc_fixture_module", path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        return module

    return load


@pytest.fixture
def project_assets(plugin_root, tmp_path):
    """Initialize real project assets through the installed setup CLI, never aliases."""
    import subprocess
    project = tmp_path / 'asset-project'
    seed = plugin_root / 'skills/calc-setup/assets/initial-library'
    files = sorted(p.name for p in (seed / 'knowledge').iterdir() if p.is_file() and p.name != 'README.md')
    command = [sys.executable, str(plugin_root / 'skills/calc-setup/scripts/research_library.py'),
               'init', '--project-root', str(project), '--profile', 'writing', '--apply']
    for name in files:
        command += ['--file', 'knowledge/' + name]
    subprocess.run(command, check=True, capture_output=True)
    return project / '.research/knowledge'
