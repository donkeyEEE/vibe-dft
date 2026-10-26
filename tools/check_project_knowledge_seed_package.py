"""Pack/extract the seed and run installed setup plus real project asset consumers."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins/calc-project'


def main():
    spec = importlib.util.spec_from_file_location('calc_builder', PLUGIN / 'tests/build_acceptance_package.py')
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    with tempfile.TemporaryDirectory(prefix='knowledge-seed-package-') as directory:
        temporary = Path(directory)
        archive = builder.build_package(PLUGIN, temporary / 'calc.tar')
        extracted = builder.safe_extract(archive, temporary / 'installed/calc-project')
        seed = extracted / 'skills/calc-setup/assets/initial-library'
        assert (seed / 'knowledge/vasp-scf-run.pbs.template').is_file()
        assert (seed / 'LICENSE-AICC.txt').is_file()
        tests = [
            'skills/calc-setup/tests/test_initial_library.py',
            'skills/calc-setup/tests/test_research_library.py',
            'skills/calc-execute/tests/test_vasp_assets.py',
            'skills/calc-execute/tests/test_project_assets.py',
            'skills/calc-execute/tests/test_run_inputs.py',
            'skills/calc-rsi/tests/test_local_revision.py',
            'skills/calc-execute/tests/test_backend_bundles.py',
            'skills/calc-execute/tests/test_magnetic_assets.py',
        ]
        result = subprocess.run([
            sys.executable, '-m', 'pytest', *[str(PLUGIN / path) for path in tests],
            '-q', '--calc-plugin-root', str(extracted),
        ], cwd=ROOT)
        if result.returncode:
            return result.returncode
        print('Package round trip and distributed seed synthetic backend checks passed; no reference clone used by tests')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
