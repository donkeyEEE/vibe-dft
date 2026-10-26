"""Verify the user's two unchanged-skill exclusions against the start snapshot."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / 'docs/implementation/project-knowledge/protected-skills.json'


def main() -> int:
    expected = json.loads(SNAPSHOT.read_text())
    errors = []
    for directory, files in expected.items():
        paths = subprocess.check_output(
            ['rg', '--files', '--hidden', directory], cwd=ROOT, text=True,
        ).splitlines()
        actual = {
            path: {
                'sha256': hashlib.sha256((ROOT / path).read_bytes()).hexdigest(),
                'mode': oct((ROOT / path).stat().st_mode & 0o777),
            }
            for path in paths
            if not any(part in {'.git', '__pycache__', '.pytest_cache'} for part in Path(path).parts)
        }
        for path in sorted(files.keys() | actual.keys()):
            if files.get(path) != actual.get(path):
                errors.append(path)
    if errors:
        print('Changed, added or missing protected files:\n' + '\n'.join(errors))
        return 1
    print(f'Protected skills unchanged: {len(expected)} skills, {sum(map(len, expected.values()))} files')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
